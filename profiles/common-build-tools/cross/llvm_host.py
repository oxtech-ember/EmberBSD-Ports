# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Policy shared by the native LLVM/Clang generator commands."""
import hashlib
import os
import platform
from pathlib import Path
import shlex
import sys
import tarfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '../../pkgsrc/lang/llvm/files'))
from sdk_source import load_sdk

SOURCE = 'llvm-project-23.1.7.src'
SOURCE_SHA = 'dad1251bcc0b96000c6dc68097b571b7de9794cb77c30c0adbd35d297de6923c'


def checked_paths(values):
    from emberbsd_sdk.paths import canonical_new
    from emberbsd_sdk.errors import SDKError
    for path in values:
        if not os.path.isabs(path):
            raise SDKError('Absolute paths required')
        canonical_new(path)


def query(argv, *, env=None):
    from emberbsd_sdk.process import capture
    return capture(argv, env=env).stdout.decode().strip()


def log_run(path, argv, cwd=None, env=None):
    from emberbsd_sdk.process import run_logged
    run_logged(argv, str(path), cwd=cwd, env=env)


def extract_source(archive, destination, components=None):
    # The caller authenticates the upstream release before this operation.
    # Walk the xz stream once. getmembers() would decompress it before extraction.
    roots = tuple(SOURCE + '/' + name for name in (components or ()))
    prefixes = tuple(name + '/' for name in roots)
    found = False

    def selected(source):
        nonlocal found
        for member in source:
            if components is None or member.name in roots or member.name.startswith(prefixes):
                found = True
                yield member

    with tarfile.open(archive, 'r:*') as source:
        source.extractall(destination, members=selected(source), filter='data')
    if not found:
        raise ValueError('Empty selected upstream source')
    # The release archive has llvm/cmake/config.guess and config.sub without
    # the execute bit (lang/llvm replaces them in post-extract). CMake runs
    # config.guess directly to find the host triple.
    for name in ('config.guess', 'config.sub'):
        script = Path(destination, SOURCE, 'llvm/cmake', name)
        if script.is_file() and not script.is_symlink():
            script.chmod(script.stat().st_mode | 0o111)


def native(kind, arguments):
    from emberbsd_sdk import jobserver, workspace
    from emberbsd_sdk.cpu_capacity import resolve_jobs
    from emberbsd_sdk.inventory import sha256_file
    from emberbsd_sdk.jsonio import write_json
    from emberbsd_sdk.errors import SDKError
    from emberbsd_sdk.native_toolset import load_host_prefix
    prefix = os.environ.get('EMBERBSD_HOST_PREFIX')
    if not prefix:
        raise SDKError('Set EMBERBSD_HOST_PREFIX to the native Ports prefix')
    roles = ('cc', 'cxx', 'cpp', 'as', 'ld', 'ar', 'ranlib', 'nm', 'strip',
             'cmake', 'ninja', 'python', 'pkg-config', 'sh')
    if kind == 'clang':
        roles += ('llvm-config', 'llvm-tblgen')
    # CMake rewrites Darwin install names and needs the selected tool.
    if platform.system() == 'Darwin':
        roles += ('install_name_tool',)
    family = os.environ.get('EMBERBSD_HOST_COMPILER_FAMILY', 'clang')
    toolset = load_host_prefix(prefix, required_roles=roles, compiler_family=family)
    if Path(sys.executable).resolve(strict=True) != Path(toolset.tool('python')).resolve(strict=True):
        raise SDKError('The controller interpreter differs from the selected SDK Python')
    expected = 4 if kind == 'llvm' else 5
    if len(arguments) != expected:
        raise SDKError('Use LLVM_ARCHIVE [LLVM_NATIVE] NEW_WORK CMAKE NINJA')
    if kind == 'llvm':
        archive, work, cmake, ninja = arguments
        llvm = None
    else:
        archive, llvm, work, cmake, ninja = arguments
    checked_paths(arguments)
    jobs = resolve_jobs(os.environ.get('JOBS'), option='JOBS')
    host_python = toolset.tool('python')
    for variable, role in (('HOST_CC', 'cc'), ('HOST_CXX', 'cxx'),
                           ('HOST_PYTHON', 'python')):
        if variable in os.environ and os.environ[variable] != toolset.tool(role):
            raise SDKError(variable + ' differs from the selected SDK tool')
    if cmake != toolset.tool('cmake') or ninja != toolset.tool('ninja'):
        raise SDKError('CMake and Ninja must match the selected SDK toolset')
    if llvm and any(llvm + '/bin/' + role != toolset.tool(role)
                    for role in ('llvm-config', 'llvm-tblgen')):
        raise SDKError('Native LLVM generators must match the selected SDK toolset')
    tools = [cmake, ninja, host_python, toolset.tool('cc'), toolset.tool('cxx')]
    if not all(os.access(p, os.X_OK) for p in tools):
        raise SDKError('Executable native tools required')
    if sha256_file(archive) != SOURCE_SHA:
        raise SDKError('Pinned LLVM source archive SHA256 differs')
    from emberbsd_sdk.process import sanitized_environment
    env = sanitized_environment()
    for key in ('CC', 'CXX', 'CPP', 'AS', 'LD', 'AR', 'RANLIB', 'NM', 'STRIP',
                'CFLAGS', 'CXXFLAGS', 'CPPFLAGS', 'LDFLAGS', 'CPATH',
                'C_INCLUDE_PATH', 'CPLUS_INCLUDE_PATH', 'LIBRARY_PATH', 'SDKROOT',
                'PKG_CONFIG_PATH', 'PKG_CONFIG_LIBDIR', 'PKG_CONFIG_SYSROOT_DIR'):
        env.pop(key, None)
    env['PATH'] = toolset.path
    env['SHELL'] = toolset.tool('sh')
    env['PKG_CONFIG'] = toolset.tool('pkg-config')
    if llvm and (not Path(llvm, 'lib/cmake/llvm/LLVMConfig.cmake').is_file() or query([llvm + '/bin/llvm-config', '--version'], env=env) != '23.1.7'):
        raise SDKError('Matching native LLVM build required')
    from emberbsd_sdk.build_profile import host_sysroot_flags
    sysroot = os.environ.get('EMBER_HOST_SYSROOT')
    host_sysroot_flags(sysroot)  # Validate the selected host SDK before extraction.
    os.mkdir(work)
    # CMake's GetHostTriple runs "sh config.guess" through PATH, and on Darwin
    # config.guess needs CC_FOR_BUILD to tell arm64 from 32-bit arm. The SDK
    # PATH has no "sh", so name the selected shell and compiler.
    os.makedirs(work + '/tools/bin')
    os.symlink(toolset.tool('sh'), work + '/tools/bin/sh')
    env['PATH'] = work + '/tools/bin' + os.pathsep + toolset.path
    env['CC_FOR_BUILD'] = toolset.tool('cc')
    from emberbsd_sdk.profile_build import prepare_shared_source
    components = ['llvm', 'cmake', 'third-party', 'libc'] if kind == 'llvm' else ['clang', 'cmake']
    # Bump the format only if extraction changes the source contents.
    identity = '\n'.join(['llvm-host-v1', SOURCE_SHA, *components])
    key = hashlib.sha256(identity.encode()).hexdigest()

    def extract(tree):
        extract_source(archive, tree, components)
        write_json(tree / 'llvm-source.json', dict(sha256=SOURCE_SHA, components=components))

    tree = prepare_shared_source(prefix, 'EMBER_LLVM_HOST_SOURCE', key, extract)
    command = [cmake, '-S', str(tree / SOURCE / kind), '-B', work + '/native', '-G', 'Ninja',
        '-DCMAKE_C_COMPILER=' + tools[3], '-DCMAKE_CXX_COMPILER=' + tools[4], '-DCMAKE_BUILD_TYPE=Release',
        '-DCMAKE_MAKE_PROGRAM=' + ninja, '-DPython3_EXECUTABLE=' + host_python]
    if sysroot:
        setting = 'CMAKE_OSX_SYSROOT' if platform.system() == 'Darwin' else 'CMAKE_SYSROOT'
        command.append('-D' + setting + '=' + sysroot)
    if family == 'clang' and not any(key in os.environ for key in ('CC_PRINT_HEADERS', 'CC_PRINT_HEADERS_FILE')):
        cache = workspace.compile_cache(toolset, work, 'llvm-host-' + toolset.compiler['triplet'] +
                                        '-' + toolset.compiler['version'])
        if cache:
            launcher, settings = cache
            env.update(settings)
            command += ['-DCMAKE_' + lang + '_COMPILER_LAUNCHER=' + launcher for lang in ('C', 'CXX')]
    command += ['-DCMAKE_' + name + '=' + toolset.tool(role) for name, role in
                (('ASM_COMPILER', 'as'), ('LINKER', 'ld'), ('AR', 'ar'),
                 ('RANLIB', 'ranlib'), ('NM', 'nm'), ('STRIP', 'strip'))]
    command += ['-DCMAKE_ASM_FLAGS=' + shlex.join(toolset.command('as')[1:])]
    flags = toolset.abi_flags
    command += ['-DCMAKE_C_FLAGS=' + shlex.join(flags['cppflags'] + flags['cflags']),
                '-DCMAKE_CXX_FLAGS=' + shlex.join(flags['cppflags'] + flags['cxxflags'])]
    command += ['-DCMAKE_' + kind + '_LINKER_FLAGS=' + shlex.join(flags['ldflags'])
                for kind in ('EXE', 'SHARED', 'MODULE')]
    command += ['-DPKG_CONFIG_EXECUTABLE=' + toolset.tool('pkg-config')]
    if 'install_name_tool' in roles:
        command += ['-DCMAKE_INSTALL_NAME_TOOL=' + toolset.tool('install_name_tool')]
    if kind == 'llvm':
        command += ['-DLLVM_TARGETS_TO_BUILD=Native'] + ['-DLLVM_' + option + '=OFF' for option in ('INCLUDE_TESTS', 'INCLUDE_BENCHMARKS', 'INCLUDE_EXAMPLES', 'ENABLE_ZLIB', 'ENABLE_ZSTD', 'ENABLE_LIBXML2', 'ENABLE_TERMINFO', 'ENABLE_LIBEDIT')]
        outputs = ['llvm-tblgen', 'llvm-min-tblgen', 'llvm-config']
    else:
        command += ['-DLLVM_DIR=' + llvm + '/lib/cmake/llvm', '-DLLVM_CMAKE_DIR=' + llvm + '/lib/cmake/llvm', '-DLLVM_CONFIG=' + llvm + '/bin/llvm-config', '-DLLVM_TABLEGEN=' + llvm + '/bin/llvm-tblgen', '-DLLVM_INCLUDE_TESTS=OFF', '-DCLANG_INCLUDE_TESTS=OFF']
        outputs = ['clang-tblgen']
    with jobserver.host_budget(Path(work) / '.jobserver', jobs, os.environ.get('MAKEFLAGS')) as flags:
        env['MAKEFLAGS'] = flags
        log_run(work + '/configure.log', command, env=env)
        log_run(work + '/build.log', [ninja, '-C', work + '/native', *outputs], env=env)
    result = {}
    for tool in outputs:
        path = work + '/native/bin/' + tool
        version = query([path, '--version'], env=env)
        if '23.1.7' not in version:
            raise SDKError('Unexpected native generator version: ' + tool)
        result[tool] = dict(path=path, version=version)
    write_json(work + '/outputs.json', result)
    print('Build-host generators: ' + work + '/native/bin')
