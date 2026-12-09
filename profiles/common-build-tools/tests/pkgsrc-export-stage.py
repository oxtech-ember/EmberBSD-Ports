#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Check the Git-fingerprinted pkgsrc export stage.
"""Usage: pkgsrc-export-stage.py NEW_WORK GIT PATCH

A fixture Ports repository holds the real stage script and a small exporter
that counts its runs. The stage must be reused for unrelated commits and
rebuilt for a change of any export input or of the pinned pkgsrc gitlink.
Two runs that prepare a new fingerprint at once export it once.
Prune keeps the current stage and every stage a reader holds, and removes
the other stages and the partial exports of ended processes.
"""
import fcntl
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from unittest.mock import patch as mock_patch

if len(sys.argv) != 4:
    raise SystemExit(__doc__)
work, git, patch = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
assert work.is_absolute() and not os.path.lexists(work)
root = Path(__file__).resolve().parents[3]
fixture = work / 'ports'
(fixture / 'scripts').mkdir(parents=True)
(fixture / 'pkgsrc/cross/demo').mkdir(parents=True)
(fixture / 'profiles/demo/recipe').mkdir(parents=True)
shutil.copy2(root / 'scripts/pkgsrc-export-stage.py', fixture / 'scripts/pkgsrc-export-stage.py')
runs = work / 'runs'
(fixture / 'scripts/prepare-pkgsrc.py').write_text(f'''
import os, subprocess, sys, time
from pathlib import Path

def configuration(root, *, include_manifests=False):
    root = Path(root)
    return [('cross/demo', root / 'profiles/demo/recipe')], [], [], [], []

def configuration_input_paths(root):
    root = Path(root)
    return [root / 'profiles/demo/recipe']

def export_metadata(path):
    return False

if __name__ == '__main__':
    destination, git = Path(sys.argv[1]), sys.argv[sys.argv.index('--git') + 1]
    root = Path(__file__).resolve().parents[1]
    pin = subprocess.run([git, '-C', str(root), 'ls-files', '--stage', 'upstream/pkgsrc'],
                         check=True, capture_output=True, text=True).stdout.split()[1]
    destination.mkdir()
    if os.path.exists({str(work / 'slow')!r}):
        time.sleep(3)
    (destination / 'EMBERBSD-PKGSRC-REVISION').write_text(pin + '\\n')
    with open({str(runs)!r}, 'a') as stream:
        stream.write('run\\n')
''')
identity = fixture / 'scripts/pkgsrc-source-identity.py'
shutil.copy2(root / 'scripts/pkgsrc-source-identity.py', identity)
with identity.open('a') as stream:
    stream.write(r"""

def create_shared_export(directory, root, git, sdk_source, patch):
    directory = Path(directory)
    directory.mkdir()
    subprocess.run([sys.executable, '-B', str(Path(root) / 'scripts/prepare-pkgsrc.py'),
                    str(directory / 'pkgsrc'), '--git', git, '--patch', patch], check=True)
    pin = subprocess.check_output([git, '-C', str(root), 'ls-files', '--stage', 'upstream/pkgsrc']).decode().split()[1]
    (directory / 'pkgsrc-export.json').write_text(json.dumps({'format':'canonical', 'version':4, 'upstream':pin}))

def verify_shared_export(directory, root, git, sdk_source, patch):
    directory = Path(directory)
    record = json.loads((directory / 'pkgsrc-export.json').read_text())
    pin = subprocess.check_output([git, '-C', str(root), 'ls-files', '--stage', 'upstream/pkgsrc']).decode().split()[1]
    if record != {'format':'canonical', 'version':4, 'upstream':pin}:
        raise ValueError('receipt differs')
    return directory / 'pkgsrc'
""")
(fixture / 'pkgsrc/export.conf').write_text('recipe\tprofiles/demo/recipe\tcross/demo\n')
(fixture / 'pkgsrc/cross/demo/Makefile').write_text('# demo\n')
(fixture / 'profiles/demo/recipe/Makefile').write_text('# recipe\n')
(fixture / 'README').write_text('fixture\n')


def run(*args, check=True):
    return subprocess.run(list(args), cwd=fixture, capture_output=True, text=True, check=check,
                          env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@example.org',
                                   GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@example.org'))


def commit(message):
    # The gitlink has no checkout here; keep its index entry as staged.
    run(git, 'add', '-A', '--', '.', ':(exclude)upstream')
    run(git, 'commit', '-q', '-m', message)


def pin(value):
    run(git, 'update-index', '--add', '--cacheinfo', '160000,' + value * 40 + ',upstream/pkgsrc')


run(git, 'init', '-q')
pin('a')
commit('fixture')
stages = work / 'stages'
stage = [sys.executable, '-B', str(fixture / 'scripts/pkgsrc-export-stage.py')]


def prepare():
    result = run(*stage, 'prepare', str(stages), '--sdk-source', str(work), '--git', git, '--patch', patch, check=False)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def count():
    return len(runs.read_text().splitlines()) if runs.exists() else 0


first = prepare()
assert not first['reused'] and count() == 1, first
assert Path(first['directory']) == stages / first['fingerprint']
assert (Path(first['directory']) / 'pkgsrc/EMBERBSD-PKGSRC-REVISION').read_text() == 'a' * 40 + '\n'
assert [p.name for p in stages.iterdir() if not p.name.startswith('.lock-')] == [first['fingerprint']], \
    'no partial stage is left'
again = prepare()
assert again == dict(first, reused=True) and count() == 1, again

# A Ports commit outside the export inputs keeps the fingerprint.
(fixture / 'README').write_text('changed\n')
commit('unrelated')
assert prepare() == dict(first, reused=True) and count() == 1

# Every export input changes it: the overlay tree, a recipe outside it,
# the exporter itself and the pinned gitlink.
seen = {first['fingerprint']}
for label, change in [('overlay', lambda: (fixture / 'pkgsrc/cross/demo/Makefile').write_text('# two\n')),
                      ('recipe', lambda: (fixture / 'profiles/demo/recipe/new.mk').write_text('X=1\n')),
                      ('exporter', lambda: (fixture / 'scripts/prepare-pkgsrc.py').write_text(
                          (fixture / 'scripts/prepare-pkgsrc.py').read_text() + '# changed\n')),
                      ('gitlink', lambda: pin('b'))]:
    before = count()
    change()
    commit(label)
    result = prepare()
    assert not result['reused'] and result['fingerprint'] not in seen and count() == before + 1, (label, result)
    seen.add(result['fingerprint'])
assert (stages / result['fingerprint'] / 'pkgsrc/EMBERBSD-PKGSRC-REVISION').read_text() == 'b' * 40 + '\n'

# Uncommitted inputs have no Git fingerprint and are refused.
(fixture / 'profiles/demo/recipe/Makefile').write_text('# dirty\n')
refused = run(*stage, 'prepare', str(stages), '--sdk-source', str(work), '--git', git, '--patch', patch, check=False)
assert refused.returncode == 1 and 'uncommitted pkgsrc export inputs' in refused.stderr, refused.stderr
run(git, 'checkout', '--', 'profiles/demo/recipe/Makefile')
(fixture / '.gitignore').write_text('work/\n')
commit('ignore work')
(fixture / 'pkgsrc/cross/demo/work').mkdir()
refused = run(*stage, 'prepare', str(stages), '--sdk-source', str(work), '--git', git, '--patch', patch, check=False)
assert refused.returncode == 1 and 'cross/demo/work' in refused.stderr, refused.stderr
(fixture / 'pkgsrc/cross/demo/work').rmdir()

# A stage whose receipt or tree differs from its name is refused.
receipt = stages / result['fingerprint'] / 'pkgsrc-export.json'
saved = receipt.read_text()
receipt.write_text(saved.replace('b' * 40, 'c' * 40))
refused = run(*stage, 'prepare', str(stages), '--sdk-source', str(work), '--git', git, '--patch', patch, check=False)
assert refused.returncode == 1 and 'receipt differs' in refused.stderr, refused.stderr
receipt.write_text(saved)
assert prepare()['reused']
# Two runs that prepare the same new fingerprint at once export it once:
# the second waits for the first and reuses its stage.
(fixture / 'pkgsrc/cross/demo/Makefile').write_text('# concurrent\n')
commit('concurrent')
(work / 'slow').write_text('')
before = count()
command = [*stage, 'prepare', str(stages), '--sdk-source', str(work), '--git', git, '--patch', patch]
environment = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull)
runs_at_once = [subprocess.Popen(command, cwd=fixture, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True, env=environment) for _ in range(2)]
results = []
for process in runs_at_once:
    out, err = process.communicate(timeout=120)
    assert process.returncode == 0, err
    results.append(json.loads(out))
(work / 'slow').unlink()
assert count() == before + 1, f'{count() - before} exports for one fingerprint'
assert results[0]['directory'] == results[1]['directory'], results
assert sorted(result['reused'] for result in results) == [False, True], results

# Prune keeps the current stage and a held one; it removes the rest.
current = results[0]['fingerprint']
old = sorted(p.name for p in stages.iterdir() if len(p.name) == 64 and p.name != current)
assert len(old) >= 3, old
held = old[0]
dead = stages / f'.partial-{old[1]}-999999'
dead.mkdir()
(dead / 'file').write_text('x' * 5000)
holder = subprocess.Popen(['/bin/sh', '-c', 'exec 8>> "$1" && "$2" -B "$3" hold-fd 8 && echo held && read line',
                           'holder', str(stages / f'.lock-{held}'), sys.executable,
                           str(fixture / 'scripts/pkgsrc-export-stage.py')],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
assert holder.stdout.readline() == 'held\n'
queued_lock = stages / f'.lock-{old[1]}'
with queued_lock.open('rb') as waiting:
    pruned = run(*stage, 'prune', str(stages), '--sdk-source', str(work), '--git', git, '--patch', patch, check=False)
    assert pruned.returncode == 0, pruned.stderr
    # A later prepare can create a new lock with the same name.
    with queued_lock.open('xb') as replacement:
        assert not os.path.samestat(os.fstat(waiting.fileno()), os.fstat(replacement.fileno()))
        stale = subprocess.run([*stage, 'hold-fd', str(waiting.fileno())], pass_fds=(waiting.fileno(),),
                               capture_output=True, text=True, timeout=10)
        assert stale.returncode == 1 and 'lock was removed' in stale.stderr, stale
    queued_lock.unlink()
report = json.loads(pruned.stdout)
assert report['current'] == current and report['busy'] == [held], report
assert set(report['removed']) == set(old[1:]) | {dead.name} and report['freed_bytes'] > 0, report
left = sorted(p.name for p in stages.iterdir())
assert left == sorted([current, held, f'.lock-{current}', f'.lock-{held}']), left
holder.communicate('\n', timeout=60)
again = json.loads(run(*stage, 'prune', str(stages), '--sdk-source', str(work), '--git', git, '--patch', patch).stdout)
assert again['removed'] == [held] and again['busy'] == [], again
assert sorted(p.name for p in stages.iterdir()) == sorted([current, f'.lock-{current}'])
assert prepare() == dict(results[0], reused=True)

# Prune may unlink a file between a reader's open and flock. A reader that
# opens its own lock must retry on the file for the new generation.
lock_path = stages / f'.lock-{current}'
open_stage_lock = runpy.run_path(str(identity))['open_stage_lock']
real_flock = fcntl.flock
def replace_on_first_flock(descriptor, operation):
    if os.path.samestat(os.fstat(descriptor), original_lock):
        lock_path.unlink()
        lock_path.touch()
    return real_flock(descriptor, operation)

original_lock = lock_path.stat()
with mock_patch.object(fcntl, 'flock', replace_on_first_flock):
    descriptor = open_stage_lock(stages / current, fcntl.LOCK_SH)
try:
    assert os.path.samestat(os.fstat(descriptor), lock_path.stat())
    assert not os.path.samestat(os.fstat(descriptor), original_lock)
finally:
    os.close(descriptor)
print('pkgsrc export stage: reuse, invalidation and prune checked')
