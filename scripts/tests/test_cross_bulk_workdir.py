#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Exercise retry classification and the actual shell workdir transition."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

script = Path(__file__).resolve().parents[1] / 'cross-bulk.sh'
classifier = script.parent / 'cross-bulk-workdir.py'
text = script.read_text()
fn = text[text.index('prepare_wrkdir()\n'):text.index('\n# Retire successful', text.index('prepare_wrkdir()\n'))]
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    work = root / 'work'
    work.mkdir()
    obj = work / 'kept.o'
    obj.write_bytes(b'object')
    cookie = work / '.extract_done'
    rundir = root / 'run'
    rundir.mkdir()
    # Stands in for pkgsrc: lists (.depends) and resolves (.rdepends) the
    # dependencies into the files named on the command line.
    bmk = ('bmk() {\n'
           '    printf "%s\\n" "$*" > "$run/bmk-args"\n'
           '    [ "$FIXTURE_RESOLVE" = ok ] || { echo "fixture: dependency resolve failed" >&2; return 1; }\n'
           '    for a; do case $a in _DEPENDS_FILE=*) d=${a#*=};; _RDEPENDS_FILE=*) r=${a#*=};; esac; done\n'
           '    printf "%s\\n" "$FIXTURE_DEPENDS" > "$d"\n'
           '    eval "last=\\${$#}"\n'
           '    [ "$last" != "$r" ] || printf "%s\\n" "$FIXTURE_RDEPENDS" > "$r"\n'
           '}\n')
    resolved = dict(FIXTURE_RESOLVE='ok', FIXTURE_DEPENDS='full\texpat>=2.10.0\t../../textproc/expat',
                    FIXTURE_RDEPENDS='full\texpat>=2.10.0\texpat-2.10.0')
    current_inputs = '3' * 64
    def run(identity, current, version, directory=work):
        if identity is None:
            cookie.unlink(missing_ok=True)
        else:
            cookie.write_text(identity + '\n')
        shell = root / 'case.sh'
        shell.write_text('#!/bin/sh\nhost_python="$1"; base=fixture; version="$2"; name="$3"\n'
                         'inputs_digest="$6"; run="$5"; PKGSRCDIR=/ports\n'
                         'retire() { mv "$1" "$1.retired"; }\n'
                         'cmp() { if [ "$FIXTURE_CMP" = error ]; then echo "cmp: simulated comparison error" >&2; return 2; fi; command cmp "$@"; }\n' + bmk + fn +
                         '\nprepare_wrkdir "$4" job t/fixture USE_CROSS_COMPILE=no || exit $?\n'
                         'printf "clean=%s inputs_record=%s\\n" "$clean" "$inputs_record"\n')
        return subprocess.run(['/bin/sh', str(shell), sys.executable, version, current, str(directory),
                               str(rundir), current_inputs], cwd=script.parent, capture_output=True, text=True,
                              env=dict(os.environ, **resolved))
    # The function resolves the classifier alongside $0.
    (root / 'cross-bulk-workdir.py').write_bytes(classifier.read_bytes())
    def classify(current, *, directory=work, package='fixture', upstream='1.0'):
        return subprocess.run([sys.executable, str(root / 'cross-bulk-workdir.py'),
                               str(directory), package, upstream, current],
                              capture_output=True, text=True)
    # pkgsrc and cross-bulk create these records and empty directories while
    # resolving dependencies, before extract writes its identity cookie.
    pre_extract = root / 'pre-extract'
    pre_extract.mkdir()
    for leaf, contents in {
            '.barrier_cookie': 'fixture-1.0nb1\n',
            '.cross-bulk-providers': 'providers-v1\n',
            '.cross-bulk-start-inputs': 'cross-bulk-inputs-v1 ' + current_inputs + '\n',
            '.depends': 'tool\ttool-1\t../../tools/tool\n',
            '.depends_done': '',
            '.rdepends': 'tool\ttool-1\n',
            '.rrdepends': 'tool\ttool-1\t../../tools/tool\n',
    }.items():
        (pre_extract / leaf).write_text(contents)
    for leaf in ('.error', '.error-done', '.home', '.warning', '.warning-done'):
        (pre_extract / leaf).mkdir()
    safe_pre_extract = classify('fixture-1.0nb1', directory=pre_extract)
    assert safe_pre_extract.returncode == 0 and safe_pre_extract.stdout.strip() == 'pre-extract', \
        safe_pre_extract.stderr
    safe_retry = run(None, 'fixture-1.0nb1', '1.0', directory=pre_extract)
    assert safe_retry.returncode == 0 and safe_retry.stdout.strip() == 'clean=clean inputs_record=write', \
        safe_retry.stderr
    unexpected = pre_extract / 'partial-source.c'
    unexpected.write_text('source bytes')
    refused_source = classify('fixture-1.0nb1', directory=pre_extract)
    assert refused_source.returncode != 0 and 'missing extract identity' in refused_source.stderr
    unexpected.unlink()
    (pre_extract / '.home').rmdir()
    outside_home = root / 'outside-home'
    outside_home.mkdir()
    (pre_extract / '.home').symlink_to(outside_home, target_is_directory=True)
    refused_home = classify('fixture-1.0nb1', directory=pre_extract)
    assert refused_home.returncode != 0 and 'missing extract identity' in refused_home.stderr
    (pre_extract / '.home').unlink()
    (pre_extract / '.home').mkdir()
    link_target = root / 'metadata-target'
    link_target.write_text('not a work directory record')
    (pre_extract / '.home' / 'unknown').write_text('unexpected content')
    refused_nested = classify('fixture-1.0nb1', directory=pre_extract)
    assert refused_nested.returncode != 0 and 'missing extract identity' in refused_nested.stderr
    (pre_extract / '.home' / 'unknown').unlink()
    (pre_extract / '.home' / 'unsafe-link').symlink_to(link_target)
    refused_nested_link = classify('fixture-1.0nb1', directory=pre_extract)
    assert refused_nested_link.returncode != 0 and 'missing extract identity' in refused_nested_link.stderr
    (pre_extract / '.home' / 'unsafe-link').unlink()
    (pre_extract / '.home').rmdir()
    (pre_extract / '.home').mkdir()
    symlink_only = root / 'symlink-only'
    symlink_only.mkdir()
    (symlink_only / '.cross-bulk-start-inputs').symlink_to(link_target)
    refused_symlink = classify('fixture-1.0nb1', directory=symlink_only)
    assert refused_symlink.returncode != 0 and 'missing extract identity' in refused_symlink.stderr
    extract_symlink = root / 'extract-symlink'
    extract_symlink.mkdir()
    (extract_symlink / '.extract_done').symlink_to(link_target)
    refused_extract_symlink = classify('fixture-1.0nb1', directory=extract_symlink)
    assert refused_extract_symlink.returncode != 0 and 'missing extract identity' in refused_extract_symlink.stderr
    extract_fifo = root / 'extract-fifo'
    extract_fifo.mkdir()
    os.mkfifo(extract_fifo / '.extract_done')
    refused_extract_fifo = classify('fixture-1.0nb1', directory=extract_fifo)
    assert refused_extract_fifo.returncode != 0 and 'missing extract identity' in refused_extract_fifo.stderr
    obj.unlink()
    assert run(None, 'fixture-1.0nb2', '1.0').returncode == 0
    obj.write_bytes(b'object')
    before = (obj.stat().st_ino, obj.stat().st_mtime_ns)
    (work / '.cross-bulk-start-inputs').write_text('cross-bulk-inputs-v1 ' + current_inputs + '\n')
    assert run('fixture-1.0nb1', 'fixture-1.0nb1', '1.0').returncode == 0
    assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    # patch-cookie records applied paths, or is empty when no patches apply.
    # A configure failure leaves this cookie without .configure_done.
    patch_cookie = work / '.patch_done'
    for applied in ('', '/ports/cat/fixture/patches/patch-source\n'):
        patch_cookie.write_text(applied)
        assert run('fixture-1.0nb1', 'fixture-1.0nb1', '1.0').returncode == 0
        assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
        # A revision change alone cannot establish object incompatibility.
        refused = classify('fixture-1.0nb2')
        assert refused.returncode != 0 and 'revision changed' in refused.stderr, refused.stderr
        assert refused.stdout.strip() == ''
        assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    refused = classify('fixture-1.0nb2')
    assert refused.returncode != 0 and (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    # Exercise the real controller path, not just the classifier. Selecting
    # this package for a build must not silently turn an nbN bump into a clean.
    refused = run('fixture-1.0nb1', 'fixture-1.0nb2', '1.0')
    assert refused.returncode != 0 and 'revision changed' in refused.stderr, refused.stderr
    assert work.is_dir() and obj.read_bytes() == b'object'
    assert not (root / 'work.retired').exists()
    assert not (rundir / 'bmk-args').exists()
    assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    (work / '.build_done').write_text('fixture-1.0nb2\n')
    assert run('fixture-1.0nb1', 'fixture-1.0nb2', '1.0').returncode == 0
    assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    assert run(None, 'fixture-1.0nb2', '1.0').returncode != 0 and obj.exists()
    assert run('other-9.9', 'fixture-1.0nb2', '1.0').returncode != 0 and obj.exists()
    assert not (root / 'work.retired').exists()
    (work / '.package_done').write_text('not-an-identity\n')
    ambiguous = run('fixture-1.0nb1', 'fixture-1.0nb2', '1.0')
    assert ambiguous.returncode != 0 and work.exists() and 'unknown phase identity' in ambiguous.stderr, ambiguous.stderr
    assert not (root / 'work.retired').exists()
    (work / '.package_done').unlink()
    css = root / 'cssparser'
    css.mkdir()
    (css / '.extract_done').write_text('cxx-rust-cssparser-0.1.0nb4\n')
    (css / '.package_done').write_text('cxx-rust-cssparser-0.1.0nb4\n')
    css_object = css / 'kept.o'
    css_object.write_bytes(b'compiled object')
    css_saved = {p: (p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns)
                 for p in css.iterdir()}
    reused = classify('cxx-rust-cssparser-0.1.0nb4', directory=css,
                      package='cxx-rust-cssparser', upstream='0.1.0')
    assert reused.returncode != 0 and 'no matching build-input evidence' in reused.stderr
    outside = classify('cxx-rust-cssparser-0.1.0nb5', directory=css,
                       package='cxx-rust-cssparser', upstream='0.1.0')
    assert outside.returncode != 0 and 'revision changed' in outside.stderr
    assert {p: (p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns)
            for p in css.iterdir()} == css_saved
    (css / '.extract_done').write_text('not a package identity\n')
    unknown = classify('cxx-rust-cssparser-0.1.0nb5', directory=css,
                       package='cxx-rust-cssparser', upstream='0.1.0')
    assert unknown.returncode != 0 and 'unknown package identity' in unknown.stderr
    assert not (rundir / 'bmk-args').exists()
    # A kept WRKDIR whose dependencies pkgsrc listed and resolved is kept
    # only while the same bmake arguments still list and resolve them alike.
    (work / '.depends').write_text(resolved['FIXTURE_DEPENDS'] + '\n')
    assert run('fixture-1.0nb2', 'fixture-1.0nb2', '1.0').returncode == 0
    assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    args = (rundir / 'bmk-args').read_text().split()
    assert args[:3] == ['-C', '/ports/t/fixture', 'USE_CROSS_COMPILE=no'] and args[-1].endswith('.depends')
    (work / '.rdepends').write_text(resolved['FIXTURE_RDEPENDS'] + '\n')
    assert run('fixture-1.0nb2', 'fixture-1.0nb2', '1.0').returncode == 0
    assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    assert (rundir / 'bmk-args').read_text().split()[-1].endswith('.rdepends')
    assert sorted(p.name for p in rundir.iterdir()) == ['bmk-args']
    def stopped_by(**change):
        saved = {p: (p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns)
                 for p in (obj, patch_cookie, work / '.build_done',
                           work / '.depends', work / '.rdepends')}
        resolved.update(change)
        result = run('fixture-1.0nb2', 'fixture-1.0nb2', '1.0')
        assert result.returncode != 0 and work.is_dir(), result.stderr
        assert 'dependency metadata changed; WRKDIR preserved' in result.stderr
        assert 'scoped' in result.stderr
        assert not (root / 'work.retired').exists()
        assert {p: (p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns)
                for p in saved} == saved
        assert sorted(p.name for p in rundir.iterdir()) == ['bmk-args']
        resolved.update(FIXTURE_RESOLVE='ok', FIXTURE_DEPENDS=(work / '.depends').read_text().rstrip('\n'),
                        FIXTURE_RDEPENDS=(work / '.rdepends').read_text().rstrip('\n'))
        return result
    # The dependency was replaced by a newer revision since the resolution.
    stopped_by(FIXTURE_RDEPENDS='full\texpat>=2.10.0\texpat-2.10.0nb1')
    # The recipe lists another dependency now.
    stopped_by(FIXTURE_DEPENDS='full\texpat>=2.10.0nb1\t../../textproc/expat')
    # A docs tool revision is not evidence that compiled objects are incompatible.
    old_tool = 'tool\tpy315-gi-docgen-[0-9]*\t../../devel/py-gi-docgen'
    old_resolved_tool = 'tool\tpy315-gi-docgen-[0-9]*\tpy315-gi-docgen-2026.1'
    for leaf, row in (('.depends', old_tool), ('.rdepends', old_resolved_tool)):
        with (work / leaf).open('a') as stream:
            stream.write(row + '\n')
    resolved.update(FIXTURE_DEPENDS=(work / '.depends').read_text().rstrip('\n'),
                    FIXTURE_RDEPENDS=(work / '.rdepends').read_text().rstrip('\n'))
    result = stopped_by(FIXTURE_DEPENDS=resolved['FIXTURE_DEPENDS'].replace(
                   'py315-gi-docgen-[0-9]*', 'py315-gi-docgen>=2026.1nb1'),
               FIXTURE_RDEPENDS=resolved['FIXTURE_RDEPENDS'].replace(
                   'py315-gi-docgen-[0-9]*', 'py315-gi-docgen>=2026.1nb1').replace(
                   '\tpy315-gi-docgen-2026.1', '\tpy315-gi-docgen-2026.1nb1'))
    assert '-' + old_tool in result.stderr
    assert '+' + old_tool.replace('py315-gi-docgen-[0-9]*', 'py315-gi-docgen>=2026.1nb1') in result.stderr
    assert '-' + old_resolved_tool in result.stderr
    assert ('+tool\tpy315-gi-docgen>=2026.1nb1\tpy315-gi-docgen-2026.1nb1') in result.stderr
    # Resolver error: keep WRKDIR, surface the cause, and stop (do not rebuild).
    resolved.update(FIXTURE_RESOLVE='no')
    result = run('fixture-1.0nb2', 'fixture-1.0nb2', '1.0')
    assert result.returncode != 0 and work.exists(), result.stderr
    assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    assert 'kept WRKDIR dependency check failed' in result.stderr
    assert 'fixture: dependency resolve failed' in result.stderr
    assert 'dependency metadata changed' not in result.stderr
    assert not (root / 'work.retired').exists()
    resolved.update(FIXTURE_RESOLVE='ok')
    # cmp status 2 is a comparison error: keep WRKDIR and stop (do not treat as change).
    resolved['FIXTURE_CMP'] = 'error'
    result = run('fixture-1.0nb2', 'fixture-1.0nb2', '1.0')
    assert result.returncode != 0 and work.exists(), result.stderr
    assert (obj.stat().st_ino, obj.stat().st_mtime_ns) == before
    assert 'kept WRKDIR dependency check failed: cmp status 2' in result.stderr
    assert 'dependency metadata changed' not in result.stderr
    assert not (root / 'work.retired').exists()
    resolved.pop('FIXTURE_CMP', None)
    assert run('fixture-1.0nb2', 'fixture-2.0', '2.0').returncode == 0
    assert not work.exists() and (root / 'work.retired/kept.o').read_bytes() == b'object'
    # A recorded build-input digest equal to the current one turns a
    # revision-only change into metadata repackaging; nothing else does.
    meta = root / 'meta'
    meta.mkdir()
    for leaf in ('.extract_done', '.configure_done', '.build_done', '.package_done'):
        (meta / leaf).write_text('meta-1.0nb1\n')
    (meta / 'kept.o').write_bytes(b'compiled object')
    saved = {p: (p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns) for p in meta.iterdir()}
    digest, other = 'a' * 64, 'b' * 64
    def meta_classify(current, inputs=None, upstream='1.0'):
        argv = [sys.executable, str(root / 'cross-bulk-workdir.py'), str(meta), 'meta', upstream, current]
        return subprocess.run(argv + ([inputs] if inputs is not None else []),
                              capture_output=True, text=True)
    record = meta / '.cross-bulk-inputs'
    no_record = meta_classify('meta-1.0nb2', digest)
    assert no_record.returncode != 0 and 'no recorded build inputs' in no_record.stderr
    assert 'revision changed' in no_record.stderr
    record.write_text('cross-bulk-inputs-v1 ' + digest + '\n')
    saved[record] = (record.read_bytes(), record.stat().st_ino, record.stat().st_mtime_ns)
    same_inputs = meta_classify('meta-1.0nb2', digest)
    assert same_inputs.returncode == 0 and same_inputs.stdout.strip() == 'metadata', same_inputs.stderr
    assert meta_classify('meta-1.0', digest).stdout.strip() == 'metadata'
    changed_inputs = meta_classify('meta-1.0nb2', other)
    assert changed_inputs.returncode != 0 and 'build inputs changed' in changed_inputs.stderr
    without = meta_classify('meta-1.0nb2')
    assert without.returncode != 0 and 'revision changed' in without.stderr
    assert 'current build inputs unavailable' in without.stderr, without.stderr
    assert meta_classify('meta-1.0nb1', digest).stdout.strip() == 'same'
    assert meta_classify('meta-2.0', digest, upstream='2.0').stdout.strip() == 'incompatible'
    assert meta_classify('meta-1.0nb2', 'not-a-digest').returncode != 0
    for bad in ('cross-bulk-inputs-v0 ' + digest, digest, 'cross-bulk-inputs-v1 ' + digest + ' extra'):
        record.write_text(bad + '\n')
        refused = meta_classify('meta-1.0nb2', digest)
        assert refused.returncode != 0 and 'no recorded build inputs' in refused.stderr, bad
    record.unlink()
    record.symlink_to(root / 'elsewhere')
    (root / 'elsewhere').write_text('cross-bulk-inputs-v1 ' + digest + '\n')
    assert meta_classify('meta-1.0nb2', digest).returncode != 0
    record.unlink()
    record.write_text('cross-bulk-inputs-v1 ' + digest + '\n')
    os.utime(record, ns=(saved[record][2], saved[record][2]))
    record_ino = record.stat().st_ino
    saved[record] = (record.read_bytes(), record_ino, saved[record][2])
    assert {p: (p.read_bytes(), p.stat().st_ino, p.stat().st_mtime_ns) for p in meta.iterdir()} == saved
    # A directory with only a record has no objects and must be cleaned before retry.
    empty = root / 'empty'
    empty.mkdir()
    (empty / '.cross-bulk-inputs').write_text('cross-bulk-inputs-v1 ' + digest + '\n')
    fresh = subprocess.run([sys.executable, str(root / 'cross-bulk-workdir.py'), str(empty), 'meta',
                            '1.0', 'meta-1.0nb2', digest], capture_output=True, text=True)
    assert fresh.returncode == 0 and fresh.stdout.strip() == 'pre-extract', fresh.stderr
    # finish_build_inputs records the inputs after a successful build;
    # record_build_inputs keeps an equal record before a build and drops one
    # that no longer describes the kept objects. Neither creates WRKDIR.
    def function(fname):
        start = text.index(fname + '()\n')
        return text[start:text.index('\n}\n', start) + 3]
    functions = function('record_build_inputs') + function('finish_build_inputs')
    store = root / 'store'
    def record_as(mode, value, call='record_build_inputs'):
        shell = root / 'record.sh'
        shell.write_text('#!/bin/sh\n' + functions + 'inputs_record="$2"; inputs_digest="$3"\n'
                         + call + ' "$1"\n')
        return subprocess.run(['/bin/sh', str(shell), str(store), mode, value],
                              capture_output=True, text=True)
    def finish_as(mode, value):
        return record_as(mode, value, 'finish_build_inputs')
    stored = store / '.cross-bulk-inputs'
    assert finish_as('write', digest).returncode == 0 and not store.exists()
    assert record_as('write', digest).returncode == 0 and not stored.exists()
    started = store / '.cross-bulk-start-inputs'
    assert started.read_text() == 'cross-bulk-inputs-v1 ' + digest + '\n'
    assert finish_as('same', digest).returncode == 0 and stored.exists() and not started.exists()
    stored.unlink()
    assert finish_as('same', digest).returncode == 0 and not stored.exists()
    assert finish_as('write', digest).returncode == 0
    assert stored.read_text() == 'cross-bulk-inputs-v1 ' + digest + '\n'
    assert record_as('same', digest).returncode == 0 and stored.exists()
    assert record_as('keep', other).returncode == 0 and stored.exists()
    assert record_as('same', other).returncode == 0 and not stored.exists()
    assert finish_as('write', digest).returncode == 0 and stored.exists()
    assert record_as('same', '').returncode == 0 and not stored.exists()
    assert finish_as('write', '').returncode == 0 and not stored.exists()
    assert finish_as('write', digest).returncode == 0 and stored.exists()
    assert record_as('write', digest).returncode == 0 and not stored.exists()
    assert finish_as('write', digest).returncode == 0 and stored.exists()
    assert record_as('', digest).returncode == 0 and not stored.exists()
print('PASS: retry preserves objects, revision-only changes with recorded equal inputs repackage, other revision and unknown changes preserve and stop, dependency changes preserve and stop, incompatible upstream version retires')
