#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Compose existing host tools without rebuilding.
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
sys.dont_write_bytecode = True
from llvm_host import checked_paths, load_sdk, query


def prepare_gcc(compiler, os_tools, output, target):
    profile = Path(__file__).resolve().parents[2] / 'development-toolchain'
    sys.path[:0] = [str(profile), str(profile / 'cross')]
    from host import BINUTILS, TARGETS, tools_message, missing_tools
    drivers = ('gcc', 'g++', 'cpp', 'gcc-ar', 'gcc-nm', 'gcc-ranlib')
    triplet = TARGETS[target][0]
    compiler_names = drivers + tuple(BINUTILS)
    install_name = os_tools + '/bin/' + triplet + '-install'
    missing = missing_tools(compiler, triplet, compiler_names)
    if not os.access(install_name, os.X_OK):
        missing.append('install')
    if missing:
        raise ValueError(tools_message(missing, list(compiler_names) + ['install']))
    gcc = compiler + '/bin/' + triplet + '-gcc'
    if query([gcc, '-dumpmachine']) != triplet or query([gcc, '-dumpfullversion']) != '16.2.0':
        raise ValueError('Matching GCC16.2.0 target compiler required')
    tools = {name: compiler + '/bin/' + triplet + '-' + name for name in compiler_names}
    tools['install'] = install_name
    Path(output, 'bin').mkdir(parents=True)
    for name, path in tools.items():
        Path(output, 'bin', triplet + '-' + name).symlink_to(path)
    print('Prepared GCC16 cross tools with the NetBSD host install utility.')


def make_value(value):
    if any(character.isspace() or character in '\\"\'`$#;:' for character in value):
        raise ValueError('Cross make paths must not contain whitespace or make/shell metacharacters')
    return value


def select_c_foundation_runtime(application_toolchain, foundation_result, sysroot,
                                target, runtime_base=None):
    """Select the original C runtime while optionally routing another sysroot."""
    if runtime_base is not None and getattr(application_toolchain, 'FOUNDATION_RUNTIME_BASE_API', 0) < 1:
        raise ValueError('The selected SDK cannot bind a separate C-foundation runtime base')
    options = {'runtime_base':runtime_base} if runtime_base is not None else {}
    foundation = application_toolchain.load_clang_c_foundation_runtime(
        foundation_result, sysroot, target=target, **options)
    return foundation, foundation.get('base', sysroot)


def ccache_binding():
    """Expand SDK policy once at preparation. bmake supplies the work directory."""
    from emberbsd_sdk.workspace import ccache_environment
    identity = '${_EMBER_TARGET_COMPILER_ID}'
    values = ccache_environment('${WRKOBJDIR:U${WRKDIR}}', identity,
                                compiler_check='string:' + identity)
    return '_EMBER_TARGET_CCACHE_ENV= ' + ' '.join(f'{k}={v}' for k, v in values.items()) + '\n'


def compiler_identity(compiler, binding, roots):
    """Use the SDK's verified binaries and effective commands once per binding."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
    from cross_build_paths import normalize_path
    commands = json.dumps(binding, sort_keys=True, separators=(',', ':'))
    value = dict(target=compiler['triplet'], version=compiler['version'],
                 tools={name: row['sha256'] for name, row in compiler['binaries'].items()},
                 commands=normalize_path(commands, roots))
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def prepare_clang(options):
    from emberbsd_sdk import application_toolchain, llvm_runtime, paths, process, target_toolchain
    from emberbsd_sdk.cpu_capacity import resolve_jobs
    from emberbsd_sdk.host_prefix import load_host_prefix, _member
    if application_toolchain.APPLICATION_TOOLCHAIN_API < 2:
        raise ValueError('The selected SDK must provide application toolchain API 2')
    if options.c_foundation_result and getattr(application_toolchain, 'FOUNDATION_TOOLCHAIN_API', 0) < 1:
        raise ValueError('The selected SDK must provide C-foundation toolchain API 1')
    if not options.sysroot or not options.host_prefix:
        raise ValueError('Clang applications require --sysroot and --host-prefix')
    checked_paths((options.sysroot, options.host_prefix,
        *([options.runtime_base] if options.runtime_base else []),
        *([options.c_foundation_base] if options.c_foundation_base else [])))
    native = load_host_prefix(options.host_prefix, required_roles=('python', 'sh'),
        compiler_family=options.host_compiler_family)
    if Path(sys.executable).resolve() != Path(native.tool('python')).resolve():
        raise ValueError('Run the adapter with the selected host-prefix Python')
    env = process.sanitized_environment()
    env['PATH'] = native.path
    triplet = {'aarch64':'aarch64--netbsd', 'amd64':'x86_64--netbsd',
               'earmv7hf':'armv7--netbsdelf-eabihf', 'riscv32':'riscv32--netbsd'}[options.target]
    compiler = target_toolchain.clang_compiler(options.compiler, triplet,
        host=native.host, env=env)
    # Keep the selected spelling of the sysroot. A caller-owned alias (for
    # example a link repointed to the current stage) stays in every generated
    # command, so these tools do not name the stage directory. The SDK still
    # validates the real directory it resolves to now.
    real_sysroot = paths.canonical_existing(options.sysroot)
    sysroot = os.path.normpath(options.sysroot)
    sysroot_alias = None if sysroot == real_sysroot else sysroot
    if sysroot_alias and getattr(application_toolchain, 'SYSROOT_ALIAS', 0) < 1:
        raise ValueError('The selected SDK cannot bind commands through a sysroot alias')
    c_foundation = bool(options.c_foundation_result)
    if c_foundation:
        if options.runtime_stage or options.runtime_base:
            raise ValueError('--c-foundation-result cannot be combined with a full runtime stage')
        runtime_base = paths.canonical_existing(options.c_foundation_base) if options.c_foundation_base else real_sysroot
        foundation, selected_runtime_base = select_c_foundation_runtime(
            application_toolchain, options.c_foundation_result, real_sysroot,
            options.target, runtime_base if options.c_foundation_base else None)
        runtime_root = foundation['stage']
        runtime = foundation['runtime']
        runtime_base = selected_runtime_base
        runtime_kind = 'c-only'
    elif options.runtime_stage:
        runtime_root = paths.canonical_existing(options.runtime_stage)
        runtime_base = paths.canonical_existing(options.runtime_base) if options.runtime_base else sysroot
        runtime = llvm_runtime.validate_stage(runtime_root, target=options.target,
            required_components=llvm_runtime.FULL_COMPONENTS, base=paths.canonical_existing(runtime_base))
        runtime_kind = 'stage'
    else:
        runtime_root = runtime_base = sysroot
        runtime = application_toolchain.load_clang_runtime(real_sysroot, target=options.target)
        runtime_kind = 'sysroot'
    os_tools = paths.canonical_existing(options.os_tools)
    install = str(Path(os_tools, 'bin', triplet + '-install'))
    _member(install, os_tools, native.host, search_path=native.path)
    output = Path(paths.canonical_new(options.output))
    runtime_prefix = make_value(runtime['prefix'])
    libraries = ([str(Path(runtime['artifacts']['libunwind']['static']).parent)] if c_foundation else
        sorted({str(Path(runtime['artifacts'][role]['shared']).parent)
                for role in ('libcxx', 'libcxxabi', 'libunwind')}))
    for value in (str(output), sysroot, runtime_root, runtime_base, *libraries):
        make_value(value)
    # A prepared directory is routing, not another runtime or acceptance record.
    # Refuse all input errors before creating it and remove only our new output
    # if command binding fails.
    output.mkdir()
    try:
        if c_foundation:
            bound = application_toolchain.bind_clang_c_foundation_commands(
                output/'commands', compiler, options.c_foundation_result, real_sysroot,
                target=options.target, python=native.tool('python'), include_auxiliary=True,
                **({'runtime_base':runtime_base} if options.c_foundation_base else {}))['commands']
        else:
            bound = application_toolchain.bind_clang_application_commands(
                output/'commands', compiler, real_sysroot, runtime,
                python=native.tool('python'), include_auxiliary=True, runtime_root=runtime_root,
                **({'sysroot_alias': sysroot_alias} if sysroot_alias else {}))
        binaries = output/'bin'; binaries.mkdir()
        aliases = {'clang':bound['cc'], 'clang++':bound['cxx'], 'clang-cpp':bound['cpp']}
        aliases.update({triplet+'-'+name:path for name,path in aliases.copy().items()})
        aliases.update({triplet+'-'+role:bound[role] for role in ('as','ld')})
        aliases.update({triplet+'-'+role:row['selected_path']
            for role,row in compiler['binaries'].items()
            if role not in ('cc','cxx','cpp','as','ld')})
        aliases[triplet+'-install'] = install
        for name, path in aliases.items():
            (binaries/name).symlink_to(path)
        roots = {str(Path(options.compiler).resolve()): '@COMPILER@', str(output): '@TOOLS@',
                 runtime_base: '@BASE@', runtime_root: '@RUNTIME@', real_sysroot: '@SYSROOT@', sysroot: '@SYSROOT@'}
        binding = json.loads((output / 'commands/commands.json').read_bytes())
        values = {'FAMILY':'clang', 'TARGET':options.target, 'TRIPLET':triplet,
                  'COMPILER_ID':compiler_identity(compiler, binding, roots),
                  'SYSROOT':sysroot, 'TOOLS':str(output), 'RUNTIME_PREFIX':runtime_prefix,
                  'RUNTIME_ROOT':runtime_root, 'RUNTIME_KIND':runtime_kind,
                  'RUNTIME_VERSION':runtime['llvm_version'], 'RUNTIME_BASE':runtime_base,
                  'SDK_SOURCE':str(Path(__import__('emberbsd_sdk').__file__).resolve().parents[2]),
                  'NATIVE_PYTHON':native.tool('python'),
                  'JOBS':str(resolve_jobs()),
                  'RUNTIME_LIBRARY_PATHS':';'.join(str(Path(runtime_root, name)) for name in libraries)}
        if c_foundation:
            values['C_FOUNDATION_RESULT'] = paths.canonical_existing(options.c_foundation_result)
        if options.c_foundation_base:
            values['C_FOUNDATION_BASE'] = paths.canonical_existing(options.c_foundation_base)
        text = '# Generated from the selected SDK compiler and runtime.\n'
        text += ''.join('_EMBER_TARGET_' + key + ':= ' + value + '\n'
                        for key,value in values.items())
        (output/'target.mk').write_text(text + ccache_binding())
    except BaseException:
        shutil.rmtree(output)
        raise
    print('Prepared Clang application tools from the selected SDK runtime.')


def prepare(args):
    parser = argparse.ArgumentParser(description='Compose selected SDK cross tools without rebuilding.')
    parser.add_argument('--target', choices=('aarch64','amd64','earmv7hf','riscv32'), default='aarch64')
    parser.add_argument('--compiler-family', choices=('clang','gcc'), default='clang')
    parser.add_argument('--host-compiler-family', choices=('clang','gcc'), default='clang')
    parser.add_argument('--host-prefix')
    parser.add_argument('--sysroot')
    parser.add_argument('--runtime-stage', help='explicit completed LLVM runtime stage for this sysroot')
    parser.add_argument('--runtime-base', help='foundation used to build the explicit runtime stage')
    parser.add_argument('--c-foundation-result',
        help='explicit completed C-foundation result; binds C compiler-rt without a C++ runtime')
    parser.add_argument('--c-foundation-base', help='original C-foundation base for a separately installed sysroot')
    parser.add_argument('compiler', metavar='COMPILER_PREFIX')
    parser.add_argument('os_tools', metavar='OS_TOOLDIR')
    parser.add_argument('output', metavar='NEW_TOOLDIR')
    options = parser.parse_args(args)
    if options.runtime_base and not options.runtime_stage:
        raise ValueError('--runtime-base requires --runtime-stage')
    if options.c_foundation_result and options.compiler_family != 'clang':
        raise ValueError('--c-foundation-result requires Clang')
    if options.target == 'riscv32' and options.compiler_family != 'clang':
        raise ValueError('RV32 C-only target tools require Clang')
    if options.target == 'riscv32' and not options.c_foundation_result:
        raise ValueError('RV32 requires --c-foundation-result for its C-only runtime')
    if options.c_foundation_base and not options.c_foundation_result:
        raise ValueError('--c-foundation-base requires --c-foundation-result')
    checked_paths((options.compiler, options.os_tools, options.output))
    if os.path.lexists(options.output):
        raise ValueError('Output already exists')
    if options.compiler_family == 'clang':
        prepare_clang(options)
    else:
        if options.runtime_stage:
            raise ValueError('--runtime-stage requires Clang')
        prepare_gcc(options.compiler, options.os_tools, options.output, options.target)


if __name__ == '__main__':
    from sdk_source import exit_error, install_signal_handlers
    install_signal_handlers()
    try:
        _, args = load_sdk()
        prepare(args)
    except Exception as error:
        exit_error(error)
