#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check which recipe and shared makefile changes keep the cross-bulk recipe digest."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile

script = Path(__file__).resolve().parents[1] / 'cross-bulk-inputs.py'
NAMES = ('PKGPATH MAKECONF WRKOBJDIR DISTDIR PACKAGES PKG_DBDIR LOCALBASE PREFIX '
         'EMBERBSD_BUILD_ROOT EMBERBSD_HOST_PREFIX EMBERBSD_CROSS_HOST_PREFIX EMBERBSD_CROSS_SYSROOT '
         'EMBERBSD_CROSS_TOOLS EMBERBSD_SDK_SOURCE EMBERBSD_CACHE_ROOT TMPDIR TMP TEMP SYSROOT '
         'MAKE_JOBS MAKE_JOBS_SAFE MAKE_FLAGS _EMBER_TARGET_COMPILER_ID PKGVERSION_NOREV PATCHDIR FILESDIR '
         'DISTINFO_FILE LOCALPATCHES EMBERBSD_RECIPE_INPUTS EMBERBSD_CARGO_PATCH_INPUTS CFLAGS CONFIGURE_ARGS CC LD PATH PBULK_CACHE_DIRECTORY '
         '_EMBER_PROVIDER_OPTIONS .MAKE.MAKEFILES PKGNAME .CURDIR')


def fixture(root):
    (root / 'mk').mkdir(parents=True)
    (root / 'mk/bsd.pkg.mk').write_text('# infrastructure\nPKGNAME?= ${DISTNAME}\n'
                                       'do-build:\n\t# build step\n\tcd ${WRKSRC} && ${MAKE}\n')
    recipe = root / 'cat/demo'
    (recipe / 'patches').mkdir(parents=True)
    (recipe / 'files').mkdir()
    (recipe / 'Makefile').write_text(
        'DISTNAME=\tdemo-1.0\n'
        'PKGREVISION=\t${DEMO_REVISION}\n'
        '.include "common.mk"\n'
        '.include "../../mk/bsd.pkg.mk"\n')
    (recipe / 'common.mk').write_text('# Shared by the demo packages.\nDEMO_REVISION=\t4\n')
    (recipe / 'distinfo').write_text('SHA1 (demo-1.0.tar.gz) = 00\n')
    (recipe / 'patches/patch-a').write_text('--- a\n+++ b\n')
    (recipe / 'files/demo.sh').write_text('#!/bin/sh\n')


def digest(root, conf, wrkdir, revision='4', process_path=None, **override):
    recipe = root / 'cat/demo'
    base = root.parent
    host = base / 'sdk/host'
    cross = base / 'sdk/cross'
    sysroot = base / 'sdk/sysroot'
    build = base / 'build'
    values = {
        'MAKECONF': str(conf), 'WRKOBJDIR': str(base / 'objects'),
        'DISTDIR': str(base / 'distfiles'), 'PACKAGES': str(base / 'packages'),
        'PKG_DBDIR': str(base / 'pkgdb'), 'LOCALBASE': '/usr/pkg', 'PREFIX': '/usr/pkg',
        'EMBERBSD_BUILD_ROOT': str(build), 'EMBERBSD_HOST_PREFIX': str(host),
        'EMBERBSD_CROSS_HOST_PREFIX': str(host), 'EMBERBSD_CROSS_SYSROOT': str(sysroot),
        'EMBERBSD_CROSS_TOOLS': str(cross), 'EMBERBSD_SDK_SOURCE': str(base / 'sdk/source'),
        'EMBERBSD_CACHE_ROOT': str(base / 'cache'), 'TMPDIR': str(base / 'tmp'),
        'TMP': str(base / 'tmp'), 'TEMP': str(base / 'tmp'), 'SYSROOT': str(sysroot),
        'MAKE_JOBS': '4', 'MAKE_JOBS_SAFE': 'yes', '_EMBER_TARGET_COMPILER_ID': '',
        'PKGVERSION_NOREV': '1.0', 'MAKE_FLAGS': '',
        'PKGPATH': 'cat/demo', 'PATCHDIR': str(recipe / 'patches'),
        'FILESDIR': str(recipe / 'files'), 'DISTINFO_FILE': str(recipe / 'distinfo'),
        'LOCALPATCHES': '', 'EMBERBSD_RECIPE_INPUTS': '', 'EMBERBSD_CARGO_PATCH_INPUTS': '',
        'CFLAGS': '-O2 -I' + str(root / 'cat/demo/files'),
        'CONFIGURE_ARGS': '--prefix=/usr/pkg --sysroot=' + str(sysroot),
        'CC': 'democc -O2 --sysroot=' + str(sysroot), 'LD': '',
        'PATH': str(wrkdir / '.cwrapper/bin') + ':' + str(host / 'bin') + ':/usr/bin',
        'PBULK_CACHE_DIRECTORY': '', '_EMBER_PROVIDER_OPTIONS': '',
        '.MAKE.MAKEFILES': 'Makefile common.mk ../../mk/bsd.pkg.mk ' + str(conf),
        'PKGNAME': 'demo-1.0nb' + revision, '.CURDIR': str(recipe)}
    values.update(override)
    stdin = '\n'.join(values[name] for name in NAMES.split()) + '\n'
    env = dict(os.environ)
    if process_path is not None:
        env['PATH'] = process_path
    result = subprocess.run([sys.executable, '-B', '-E', '-S', str(script), '--pkgsrc', str(root),
                             '--wrkdir', str(wrkdir), '--names', NAMES],
                            input=stdin, capture_output=True, text=True, env=env)
    if override.get('expect_error'):
        return result
    assert result.returncode == 0, result.stderr
    value = result.stdout.strip()
    assert len(value) == 64 and all(c in '0123456789abcdef' for c in value), value
    return value


def edit(path, old, new):
    text = path.read_text()
    assert old in text, (path, old)
    path.write_text(text.replace(old, new))


with tempfile.TemporaryDirectory() as temp:
    temp = Path(temp)
    root = temp / 'export-a/pkgsrc'
    fixture(root)
    conf = temp / 'makeconf-a/mk.conf'
    conf.parent.mkdir()
    conf.write_text('MAKE_JOBS?=\t4\n')
    (root.parent / 'sdk/host/bin').mkdir(parents=True)
    (root.parent / 'sdk/host/bin/democc').write_text('#!/bin/sh\necho "demo clang 1.0 at ' +
                                                     str(root.parent / 'sdk/sysroot') + '"\n')
    (root.parent / 'sdk/host/bin/democc').chmod(0o755)
    work = temp / 'obj/cat/demo/work'
    work.mkdir(parents=True)
    base = digest(root, conf, work)
    recipe = root / 'cat/demo'

    # The default and an explicit object directory have the same inputs.
    original = conf.read_text()
    objects = str(root.parent / 'objects')
    for operator in ('=', ':=', '?='):
        conf.write_text(original + f'WRKOBJDIR {operator} {objects} # local storage\n')
        assert digest(root, conf, work) == base, operator
    for value in ('+= ' + objects, '!= echo ' + objects, '= /other/objects',
                  '= ' + objects + '/other', '= ${OTHER_DIR}'):
        conf.write_text(original + 'WRKOBJDIR ' + value + '\n')
        assert digest(root, conf, work) != base, value
    conf.write_text(original)

    makefiles = 'Makefile common.mk ../../mk/bsd.pkg.mk ' + str(conf)
    policy = root / 'EMBERBSD-VERSIONS.MK'
    selected = {'.MAKE.MAKEFILES': makefiles + ' ' + str(policy)}
    policy.write_text('EMBERBSD_VERSION_FAMILIES+= lang/python[0-9]*=lang/python315\n'
                      'EMBERBSD_VERSION_DEPENDENTS+= misc/reader\n')
    kept = digest(root, conf, work, **selected)
    policy.write_text('EMBERBSD_VERSION_FAMILIES+= lang/python[0-9]*=lang/python316\n')
    assert digest(root, conf, work, **selected) == kept, 'unrelated export selection'
    assert digest(root, conf, work, **selected, CFLAGS='-O0') != kept
    for code in ('CFLAGS+= -DCHANGED', 'EMBERBSD_VERSION_DEPENDENTS+= misc/${FLAVOR}'):
        policy.write_text(code + '\n')
        assert digest(root, conf, work, **selected) != kept, code
    policy.unlink()

    observed = []
    for label in ('first-run', 'next-run'):
        cache = temp / label
        cache.mkdir()
        option_file = cache / 'build-options.sqlite3'
        values = {'PBULK_CACHE_DIRECTORY': str(cache),
                  '_EMBER_PROVIDER_OPTIONS': 'PKG_BUILD_OPTIONS.sqlite3='}
        cold = digest(root, conf, work, **values)
        assert cold == base
        option_file.write_text('PKG_BUILD_OPTIONS.sqlite3=\n')
        values['.MAKE.MAKEFILES'] = makefiles + ' ' + str(option_file)
        assert digest(root, conf, work, **values) == cold
        option_file.write_text('PKG_BUILD_OPTIONS.sqlite3=fts json\n')
        values['_EMBER_PROVIDER_OPTIONS'] = 'PKG_BUILD_OPTIONS.sqlite3=fts,json'
        enabled = digest(root, conf, work, **values)
        assert enabled != cold
        assert digest(root, conf, work, **{**values, '.MAKE.MAKEFILES': makefiles}) == enabled
        # The options cache file only mirrors the evaluated options.
        option_file.write_text('PKG_BUILD_OPTIONS.sqlite3=fts json\nOTHER_SETTING=yes\n')
        assert digest(root, conf, work, **values) == enabled
        observed.append((cold, enabled))
    assert observed[0] == observed[1]

    # The same inputs under another source, SDK, tools, work, MAKECONF,
    # package-store and temporary root keep the digest.
    other = temp / 'export-b/pkgsrc'
    shutil.copytree(root, other)
    other_conf = temp / 'other/mk.conf'
    other_conf.parent.mkdir(parents=True)
    other_conf.write_text('MAKE_JOBS?=\t16\n')
    other_original = other_conf.read_text()
    (other.parent / 'sdk/host/bin').mkdir(parents=True)
    (other.parent / 'sdk/host/bin/democc').write_text('#!/bin/sh\necho "demo clang 1.0 at ' +
                                                       str(other.parent / 'sdk/sysroot') + '"\n')
    (other.parent / 'sdk/host/bin/democc').chmod(0o755)
    other_work = temp / 'other/objects/cat/demo/work'
    other_work.mkdir(parents=True)
    assert digest(other, other_conf, other_work) == base

    # Inherited system PATH entries do not change keys when the selected tool
    # is resolved from a declared host prefix.
    host_bin = str(root.parent / 'sdk/host/bin')
    path_a = host_bin + ':/usr/bin:/opt/homebrew/bin'
    path_b = host_bin + ':/usr/bin:/opt/other-prefix/bin'
    assert digest(root, conf, work, process_path='/usr/bin:/opt/homebrew/bin', PATH=path_a) == \
        digest(root, conf, work, process_path='/usr/bin:/opt/other-prefix/bin', PATH=path_b)

    # Real bmake resolves MAKECONF siblings through .PARSEDIR. Their content
    # keys stay stable when both source and configuration roots move.
    bmake = os.environ.get('EMBERBSD_BMAKE') or shutil.which('bmake')
    if bmake:
        makefile_list = []
        for export, config in ((root, conf), (other, other_conf)):
            config.parent.mkdir(parents=True, exist_ok=True)
            (config.parent / 'EMBERBSD-DEFAULTS-MK.CONF').write_text('DEFAULT_SENTINEL=yes\n')
            (config.parent / 'EMBERBSD-COMMON-TOOLS-MK.CONF').write_text(
                '.include "${.PARSEDIR}/EMBERBSD-DEFAULTS-MK.CONF"\nCOMMON_SENTINEL=yes\n')
            (config.parent / 'native-tools.mk').write_text(
                '.include "${.PARSEDIR}/EMBERBSD-COMMON-TOOLS-MK.CONF"\nNATIVE_SENTINEL=yes\n')
            config.write_text('.include "${.PARSEDIR}/native-tools.mk"\n')
            query = export / 'cat/demo/query.mk'
            query.write_text('.include "${MAKECONF}"\n')
            result = subprocess.run([bmake, '-C', str(export / 'cat/demo'), '-f', 'Makefile',
                                     '-f', str(query), 'MAKECONF=' + str(config),
                                     '-V', '.MAKE.MAKEFILES'], capture_output=True, text=True, check=True)
            makefile_list.append(result.stdout.strip().split())
        assert makefile_list[0] != makefile_list[1]
        first_bmake = digest(root, conf, work, **{'.MAKE.MAKEFILES': ' '.join(makefile_list[0])})
        second_bmake = digest(other, other_conf, other_work,
                              **{'.MAKE.MAKEFILES': ' '.join(makefile_list[1])})
        assert first_bmake == second_bmake, (makefile_list, first_bmake, second_bmake)
        (conf.parent / 'EMBERBSD-DEFAULTS-MK.CONF').write_text('# Note\nDEFAULT_SENTINEL=yes\n')
        assert digest(root, conf, work, **{'.MAKE.MAKEFILES': ' '.join(makefile_list[0])}) == first_bmake
        (conf.parent / 'EMBERBSD-DEFAULTS-MK.CONF').write_text('DEFAULT_SENTINEL=no\n')
        assert digest(root, conf, work, **{'.MAKE.MAKEFILES': ' '.join(makefile_list[0])}) != first_bmake
        conf.write_text(original)
        other_conf.write_text(other_original)
        (root / 'cat/demo/query.mk').unlink()
        (other / 'cat/demo/query.mk').unlink()
    else:
        print('SKIP: set EMBERBSD_BMAKE or install bmake to check .PARSEDIR relocation')
    outside_one = temp / 'external-one/shared.mk'
    outside_two = temp / 'external-two/shared.mk'
    outside_one.parent.mkdir()
    outside_two.parent.mkdir()
    outside_one.write_text('OUTSIDE=yes\n')
    outside_two.write_text('OUTSIDE=yes\n')
    assert digest(root, conf, work, **{'.MAKE.MAKEFILES': 'Makefile common.mk ../../mk/bsd.pkg.mk ' +
                                           str(conf) + ' ' + str(outside_one)}) != digest(
        root, conf, work, **{'.MAKE.MAKEFILES': 'Makefile common.mk ../../mk/bsd.pkg.mk ' +
                                 str(conf) + ' ' + str(outside_two)})
    outside_one.write_text('OUTSIDE=no\n')
    assert digest(root, conf, work, **{'.MAKE.MAKEFILES': 'Makefile common.mk ../../mk/bsd.pkg.mk ' +
                                           str(conf) + ' ' + str(outside_one)}) != digest(
        root, conf, work, **{'.MAKE.MAKEFILES': 'Makefile common.mk ../../mk/bsd.pkg.mk ' +
                                 str(conf) + ' ' + str(outside_two)})

    # A comment or a blank line in a shared makefile (infrastructure, a
    # fragment of another recipe, MAKECONF) keeps the digest.
    (root / 'cat/lib').mkdir()
    (root / 'cat/lib/buildlink3.mk').write_text('# lib\nBUILDLINK_API_DEPENDS.lib+= lib>=1\n')
    shared_files = 'Makefile common.mk ../../mk/bsd.pkg.mk ../../cat/lib/buildlink3.mk ' + str(conf)
    shared = digest(root, conf, work, **{'.MAKE.MAKEFILES': shared_files})
    assert shared != base
    for path, old, new in ((root / 'mk/bsd.pkg.mk', '# infrastructure', '# infrastructure, reworded\n\n'),
                           (root / 'mk/bsd.pkg.mk', '\t# build step', '\t# the build step'),
                           (root / 'mk/bsd.pkg.mk', 'cd ${WRKSRC} && ${MAKE}', 'cd ${WRKSRC} && ${MAKE} # note'),
                           (root / 'cat/lib/buildlink3.mk', '# lib', '# lib, reworded')):
        edit(path, old, new)
        assert digest(root, conf, work, **{'.MAKE.MAKEFILES': shared_files}) == shared, (path, new)
        edit(path, new, old)
    # An assignment or a conditional of a shared makefile is part of it: not
    # every variable that a build reads is an evaluated input (SUBST_SED.*).
    for path, old, new in ((root / 'mk/bsd.pkg.mk', 'PKGNAME?=', 'SUBST_SED.x= -e s,a,b,\nPKGNAME?='),
                           (root / 'mk/bsd.pkg.mk', 'PKGNAME?=', '.if defined(X)\n.endif\nPKGNAME?='),
                           (root / 'cat/lib/buildlink3.mk', '>=1', '>=2'),
                           (conf, 'MAKE_JOBS?=\t4', 'MAKE_JOBS?=\t8')):
        edit(path, old, new)
        if path == conf:
            assert digest(root, conf, work, **{'.MAKE.MAKEFILES': shared_files}) == shared, (path, new)
        else:
            assert digest(root, conf, work, **{'.MAKE.MAKEFILES': shared_files}) != shared, (path, new)
        edit(path, new, old)
    # A shell command of a shared makefile is part of it.
    edit(root / 'mk/bsd.pkg.mk', '${MAKE}', '${MAKE} all')
    assert digest(root, conf, work) != base
    edit(root / 'mk/bsd.pkg.mk', '${MAKE} all', '${MAKE}')
    assert digest(root, conf, work) == base

    # The package name is part of it: a new revision is a new package.
    assert digest(root, conf, work, revision='5') != base

    # Generated makevars in the work directory do not count.
    (work / '.extract_makevars.mk').write_text('PKGNAME_CACHED=demo-1.0nb5\n')
    assert digest(root, conf, work, **{
        '.MAKE.MAKEFILES': 'Makefile common.mk ../../mk/bsd.pkg.mk ' + str(conf) + ' ' +
        str(work / '.extract_makevars.mk')}) == base

    shared = root / 'mk/shared.patch'
    shared.write_text('first')
    selected = {'EMBERBSD_RECIPE_INPUTS': '../../mk/shared.patch'}
    first = digest(root, conf, work, **selected)
    shared.write_text('second')
    assert digest(root, conf, work, **selected) != first
    assert digest(root, conf, work) == base

    registry = root / 'mk/registry'
    registry.mkdir()
    records = {'foo-1': {'patch': 'foo.patch'}, 'bar-1': {'patch': 'bar.patch'}}
    index = registry / 'registry.json'
    index.write_text(json.dumps(records))
    (registry / 'foo.patch').write_text('one')
    (registry / 'bar.patch').write_text('two')

    def cargo(selection):
        return digest(root, conf, work, EMBERBSD_CARGO_PATCH_INPUTS='../../mk/registry ' + selection)

    first = cargo('selected foo-1 foo-1')
    assert first == cargo('vendor foo-1 other-1')
    (registry / 'bar.patch').write_text('three')
    records['bar-1']['files'] = {}
    index.write_text(json.dumps(records))
    assert first == cargo('selected foo-1')
    (registry / 'foo.patch').write_text('four')
    assert first != cargo('selected foo-1')
    assert digest(root, conf, work) == base

    def changed(apply, revert, **override):
        apply()
        try:
            assert digest(root, conf, work, **override) != base
        finally:
            revert()
        assert digest(root, conf, work) == base

    # Every other input change gives another digest.
    edit(recipe / 'Makefile', '.include "common.mk"', '.include "common.mk" # recipe comment')
    assert digest(root, conf, work) == base
    edit(recipe / 'Makefile', '.include "common.mk" # recipe comment', '.include "common.mk"')
    changed(lambda: edit(recipe / 'patches/patch-a', '+++ b\n', '+++ b\n+fix\n'),
            lambda: edit(recipe / 'patches/patch-a', '+++ b\n+fix\n', '+++ b\n'))
    changed(lambda: edit(recipe / 'distinfo', '= 00', '= 01'), lambda: edit(recipe / 'distinfo', '= 01', '= 00'))
    changed(lambda: edit(recipe / 'files/demo.sh', '#!/bin/sh', '#!/bin/ksh'),
            lambda: edit(recipe / 'files/demo.sh', '#!/bin/ksh', '#!/bin/sh'))
    (recipe / 'PLIST').write_text('bin/demo\n')
    assert digest(root, conf, work) != base
    (recipe / 'PLIST').unlink()
    assert digest(root, conf, work) == base
    assert digest(root, conf, work, CFLAGS='-O3') != base
    # The work directory is a token in evaluated values.
    assert digest(root, conf, work, CONFIGURE_ARGS='--prefix=/usr/pkg --with-objdir=' + str(work.resolve())) == \
        digest(root, conf, temp / 'obj2', CONFIGURE_ARGS='--prefix=/usr/pkg --with-objdir=' + str(temp / 'obj2'))

    # The toolchain identity includes the resolved program, its bytes and
    # version output, while known SDK/work paths can move independently.
    compiler = root.parent / 'sdk/host/bin/democc'
    changed(lambda: edit(compiler, 'echo', 'echo  '), lambda: edit(compiler, 'echo  ', 'echo'))
    changed(lambda: edit(compiler, 'clang 1.0', 'clang 1.1'), lambda: edit(compiler, 'clang 1.1', 'clang 1.0'))
    assert digest(root, conf, work, EMBERBSD_CROSS_TOOLS='/tools/context-2') == base

    # Absolute wrapper paths, its contents and --version output normalize
    # known SDK roots. The version probe receives only --version, not the
    # untrusted flags in CC.
    wrapper = root.parent / 'sdk/host/bin/ccwrap'
    wrapper.write_text('#!/bin/sh\n[ "$#" = 1 ] && [ "$1" = --version ] || exit 9\n'
                       'echo "wrapper at ' + str(root.parent / 'sdk/sysroot') + '"\n')
    wrapper.chmod(0o755)
    other_wrapper = other.parent / 'sdk/host/bin/ccwrap'
    other_wrapper.write_text('#!/bin/sh\n[ "$#" = 1 ] && [ "$1" = --version ] || exit 9\n'
                            'echo "wrapper at ' + str(other.parent / 'sdk/sysroot') + '"\n')
    other_wrapper.chmod(0o755)
    base_wrapper = digest(root, conf, work, CC=str(wrapper) + ' --sysroot=' +
                          str(root.parent / 'sdk/sysroot'))
    assert digest(other, other_conf, other_work, CC=str(other_wrapper) + ' --sysroot=' +
                  str(other.parent / 'sdk/sysroot')) == base_wrapper
    edit(wrapper, 'wrapper at ', 'wrapper changed at ')
    assert digest(root, conf, work, CC=str(wrapper) + ' --sysroot=' +
                  str(root.parent / 'sdk/sysroot')) != base_wrapper
    edit(wrapper, 'wrapper changed at ', 'wrapper at ')
    (work / '.cwrapper/bin').mkdir(parents=True)
    (work / '.cwrapper/bin/democc').write_text('#!/bin/sh\necho wrapper\n')
    (work / '.cwrapper/bin/democc').chmod(0o755)
    assert digest(root, conf, work, ) == base
    assert digest(root, conf, work, CC='othercc') != base
    # Known path movement is independent; meaningful options, target PREFIX,
    # command bytes and compiler identity remain significant.
    assert digest(root, conf, work, PREFIX='/usr/pkg2') != base
    assert digest(root, conf, work, LOCALBASE='/usr/pkg2') != base
    assert digest(root, conf, work, LOCALBASE='/usr/pkg2') != digest(
        root, conf, work, LOCALBASE='/usr/pkg3')
    # Only the executable is identified by its bytes. Preserve absolute
    # input arguments even when two files share a basename.
    headers = [root.parent / name / 'options.h' for name in ('first', 'second')]
    for header in headers:
        header.parent.mkdir(exist_ok=True)
        header.write_text('#define OPTION 1\n')
    assert digest(root, conf, work, CC=f'{compiler} -include {headers[0]}') != digest(
        root, conf, work, CC=f'{compiler} -include {headers[1]}')
    assert digest(root, conf, work, MAKE_JOBS='16') == base
    assert digest(root, conf, work, MAKE_JOBS_SAFE='no') != base
    assert digest(root, conf, work, MAKE_FLAGS='-j 8 -DVALUE=1') == digest(
        root, conf, work, MAKE_FLAGS='-j 2 -DVALUE=1')
    assert digest(root, conf, work, MAKE_FLAGS='-j 2 -DVALUE=2') != digest(
        root, conf, work, MAKE_FLAGS='-j 2 -DVALUE=1')
    assert digest(root, conf, work, _EMBER_TARGET_COMPILER_ID='0' * 64) != base

    # The linker and other binutils from the cross tools context count too.
    (root.parent / 'sdk/host/bin/demold').write_text('#!/bin/sh\necho "demo ld 1.0"\n')
    (root.parent / 'sdk/host/bin/demold').chmod(0o755)
    linked = digest(root, conf, work, LD='demold')
    edit(root.parent / 'sdk/host/bin/demold', '1.0', '1.1')
    assert digest(root, conf, work, LD='demold') != linked
    # pkgsrc names the cross tools context in PATH; its compilers are in bin.
    context = temp / 'context-1'
    (context / 'bin').mkdir(parents=True)
    (context / 'bin/crosscc').write_text('#!/bin/sh\necho "cross clang 1.0"\n')
    (context / 'bin/crosscc').chmod(0o755)
    cross = digest(root, conf, work, CC='crosscc', EMBERBSD_CROSS_TOOLS=str(context))
    edit(context / 'bin/crosscc', '1.0', '1.1')
    assert digest(root, conf, work, CC='crosscc', EMBERBSD_CROSS_TOOLS=str(context)) != cross

    # Incomplete answers give no digest.
    for override in ({'.CURDIR': str(temp / 'elsewhere')},):
        result = digest(root, conf, work, expect_error=True, **override)
        assert result.returncode == 1 and result.stdout == '', result
    result = subprocess.run([sys.executable, '-B', '-E', '-S', str(script), '--pkgsrc', str(root),
                             '--names', NAMES], input='one\n', capture_output=True, text=True)
    assert result.returncode == 1 and result.stdout == '' and 'one value line' in result.stderr
    result = subprocess.run([sys.executable, '-B', '-E', '-S', str(script), '--pkgsrc', str(root),
                             '--names', 'PKGPATH'], input='cat/demo\n', capture_output=True, text=True)
    assert result.returncode == 1 and result.stdout == '' and 'missing variable' in result.stderr
# A single binary may implement several driver names. Content is read once,
# while the driver name selects its own --version output.
import builtins
import importlib.util
import sys
from unittest.mock import patch
spec = importlib.util.spec_from_file_location('bulk_inputs', script)
sys.path.insert(0, str(script.parent))
bulk_inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bulk_inputs)
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    cc = root / 'cc'
    cc.write_text('#!/bin/sh\necho "${0##*/}"\n')
    cc.chmod(0o700)
    cxx = root / 'cxx'
    cxx.symlink_to(cc)
    with patch.object(builtins, 'open', wraps=builtins.open) as opens:
        ids = bulk_inputs.tool_identities({'CC': str(cc), 'CXX': str(cxx), 'CPP': str(cc)}, None, directory, {})
    assert len([call for call in opens.call_args_list if call.args[:2] == (str(cc.resolve()), 'rb')]) == 1
    assert ids['CC'][1] == ids['CXX'][1] and ids['CC'][2] != ids['CXX'][2]
    assert ids['CC'] == ids['CPP']
    # The local record saves both reading the program and executing it.
    fixture(root / 'tree')
    recipe = root / 'tree/cat/demo'
    memo = root / 'recipe.memo'
    program = root / 'driver'
    program.write_bytes(b'one')
    program.chmod(0o755)
    values = {'.CURDIR': str(recipe), 'PKGNAME': 'demo-1', 'CC': str(program),
              'FC': 'possible-compiler', 'PATH': str(root),
              'FILESDIR': str(recipe / 'files'), '.MAKE.MAKEFILES': 'Makefile ../../mk/bsd.pkg.mk'}

    def cached():
        return bulk_inputs.digest_inputs(root / 'tree', '', values, memo=memo, context='env')

    with patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, b'1.0')) as run:
        first = cached()
        with patch.object(builtins, 'open', wraps=builtins.open) as opens:
            assert cached() == first and run.call_count == 1
            assert not any(call.args[:2] == (str(program), 'rb') for call in opens.call_args_list)
        before = program.stat()
        program.write_bytes(b'two')
        os.utime(program, ns=(before.st_atime_ns, before.st_mtime_ns))
        second = cached()
        assert second != first and run.call_count == 2
        memo.write_bytes(b'damaged')
        assert cached() == second and run.call_count == 3
        (recipe / 'files/added').write_text('new data')
        assert cached() != second
        assert cached() == bulk_inputs.digest_inputs(root / 'tree', '', values)
        previous = cached()
        (root / 'possible-compiler').symlink_to(program)
        assert cached() != previous

        registry = root / 'tree/mk/registry'
        registry.mkdir()
        (registry / 'registry.json').write_text(json.dumps({'foo-1': {'patch': 'shared.patch'}}))
        shared = registry / 'shared.patch'
        shared.write_bytes(b'one')
        values['EMBERBSD_CARGO_PATCH_INPUTS'] = '../../mk/registry selected foo-1'
        selected = cached()
        count = run.call_count
        assert cached() == selected and run.call_count == count
        before = shared.stat()
        shared.write_bytes(b'two')
        os.utime(shared, ns=(before.st_atime_ns, before.st_mtime_ns))
        assert cached() != selected
        assert cached() == bulk_inputs.digest_inputs(root / 'tree', '', values)
        values.pop('EMBERBSD_CARGO_PATCH_INPUTS')

        # The SDK wrapper has the same bytes when its bound executable changes.
        bindings = root / 'cross/commands'
        modules = bindings / 'sdk/emberbsd_sdk'
        modules.mkdir(parents=True)
        bound = root / 'bound'
        bound.write_bytes(b'one')
        driver = bindings / 'ld'
        driver.write_text('#!/bin/sh\nexit 0\n')
        driver.chmod(0o755)
        record = bindings / 'commands.json'
        record.write_text(bulk_inputs.json.dumps({'commands': {'ld': [str(bound)]}}))
        values.update(EMBERBSD_CROSS_TOOLS=str(bindings.parent), LD=str(driver))
        cached()
        run.reset_mock()
        cached()
        assert run.call_count == 0
        for item in (bound, modules / 'compiler_bindings.py'):
            item.write_bytes(b'two')
            cached()
            assert run.call_count > 0
            run.reset_mock()
        record.write_text(bulk_inputs.json.dumps({'commands': {'ld': [str(program)]}}))
        cached()
        assert run.call_count > 0
        # Custom wrappers and failed probes must not seed the fast path.
        for tool, status in ((cc, 0), (program, 1)):
            values['LD'] = str(tool)
            run.return_value = subprocess.CompletedProcess([], status, b'version')
            memo.unlink(missing_ok=True)
            cached()
            assert not memo.exists()
    assert bulk_inputs.normalize_path('-I/a/pkgsrc/mk:/a/pkgsrc/bin', {'/a/pkgsrc': '@PKGSRCDIR@'}) == \
        '-I@PKGSRCDIR@/mk:@PKGSRCDIR@/bin'
    assert bulk_inputs.normalize_path('/a/pkgsrc-other:/usr/a/pkgsrc', {'/a/pkgsrc': '@PKGSRCDIR@'}) == \
        '/a/pkgsrc-other:/usr/a/pkgsrc'
    root_path = '/opt/ember/sysroot'
    assert bulk_inputs.normalize_path('-ffile-prefix-map=' + root_path + '=.',
                                      {root_path: '@SYSROOT@'}) == '-ffile-prefix-map=@SYSROOT@=.'
    assert bulk_inputs.normalize_path(root_path + '\\ ', {root_path: '@SYSROOT@'}) == '@SYSROOT@\\ '
    assert bulk_inputs.normalize_path(root_path + '\\;', {root_path: '@SYSROOT@'}) == '@SYSROOT@\\;'
    assert bulk_inputs.normalize_path('tool|' + root_path + '|clang',
                                      {root_path: '@SYSROOT@'}) == 'tool|@SYSROOT@|clang'
    assert bulk_inputs.normalize_makefile(
        'CFLAGS=-DVALUE=1 # make comment\nMAKE_JOBS?=4\n'
        '_EMBER_TARGET_JOBS:=8\n'
        'MAKE_JOBS_SAFE=no\n.MAKEFLAGS: -j 8 -k\n'
        '\tprintf \'x#foo\' > out # shell comment\n'
        '\tprintf x#foo > out\n', {}) == [
            'CFLAGS=-DVALUE=1', 'MAKE_JOBS_SAFE=no', '.MAKEFLAGS: -k',
            "\tprintf 'x#foo' > out", '\tprintf x#foo > out']
# The target ABI is in the evaluated variables of every recipe digest: a
# native Darwin build against the separate libc++ (__ember1) is another ABI.
import re
names = re.search(r"^build_input_names='(.*)'$", (script.parent / 'cross-bulk.sh').read_text(), re.M).group(1).split()
for name in ('MACHINE_ARCH', 'OPSYS', 'OS_VERSION', 'EMBERBSD_CROSS_TARGET', 'EMBERBSD_NATIVE_CXX_ABI_NAMESPACE'):
    assert name in names, name
assert set(bulk_inputs.TARGET_ABI_VARIABLES) <= set(names)

# A target ABI field without a value is not serialized: a build that does not
# select it (AArch64 and the C++ runtime namespace) keeps its earlier digest.
# A selected value (the separate libc++ on native Darwin) is another key.
with tempfile.TemporaryDirectory() as temp:
    temp = Path(temp)
    root = temp / 'export/pkgsrc'
    fixture(root)
    conf = temp / 'mk.conf'
    conf.write_text('MAKE_JOBS?=\t4\n')
    (temp / 'tools/democc').parent.mkdir()
    (temp / 'tools/democc').write_text('#!/bin/sh\necho "demo clang 1.0"\n')
    (temp / 'tools/democc').chmod(0o755)
    work = temp / 'obj/cat/demo/work'
    work.mkdir(parents=True)
    without = digest(root, conf, work)
    NAMES += ' OS_VERSION EMBERBSD_NATIVE_CXX_ABI_NAMESPACE'
    empty = digest(root, conf, work, OS_VERSION='', EMBERBSD_NATIVE_CXX_ABI_NAMESPACE='')
    assert empty == without, (empty, without)
    separate = digest(root, conf, work, OS_VERSION='', EMBERBSD_NATIVE_CXX_ABI_NAMESPACE='__ember1')
    assert separate != without
    assert digest(root, conf, work, OS_VERSION='11.0', EMBERBSD_NATIVE_CXX_ABI_NAMESPACE='') != without
print('PASS: comments of shared makefiles keep the recipe digest; source, patch, file, recipe, shared '
      'statement, package name, option, variable and toolchain changes change it; an empty target ABI '
      'field keeps the digest, a selected one changes it')
