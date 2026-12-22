#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Exercise the transition from package installation to independent leaves."""

import argparse
from contextlib import ExitStack
from pathlib import Path
import signal
import subprocess
import tempfile
import time


def wait_for(path, process):
    deadline = time.monotonic() + 10
    while not path.exists():
        if process.poll() is not None or time.monotonic() >= deadline:
            raise AssertionError(f'{path} missing, process status {process.poll()}')
        time.sleep(.02)


def stop(process):
    if process.poll() is None:
        process.terminate()
        process.wait(timeout=10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('python', 'shell', 'sdk-source'):
        parser.add_argument('--' + option, required=True, type=Path)
    args = parser.parse_args()
    helper = Path(__file__).resolve().parents[1] / 'stage-context-supervisor.py'
    with tempfile.TemporaryDirectory(prefix='bulk-read-') as tmp, ExitStack() as cleanup:
        root = Path(tmp)
        obj, packages, database = root / 'obj', root / 'packages', root / 'db'
        database.mkdir()
        script = root / 'controller.sh'
        script.write_text("""set -eu
state=$3
touch "$state/entered"
while [ ! -f "$state/finish-installs" ]; do sleep .02; done
printf '%s\\n' "$2" > "$state/leaves"
mv "$state/leaves" "$CROSS_BULK_STAGE_MANIFEST.leaves"
while [ ! -f "$state/exit" ]; do sleep .02; done
""")

        def start(name, work, archive, mode='build'):
            state = root / name
            state.mkdir()
            rows = state / 'locks'
            rows.write_text(f'{obj}\t{obj}/lib/work\tcat/lib\t{packages}/All/lib.tgz\n'
                            f'{obj}\t{obj}/{work}/work\tcat/{name}\t{packages}/All/{archive}.tgz\n')
            proc = subprocess.Popen([
                args.python, '-IBS', helper, '--sdk-source', args.sdk_source,
                '--locks', rows, '--manifest', state / 'manifest', '--bulk',
                '--packages', packages, '--native-packages', root / 'native',
                '--prefix-database', database, '--', args.shell, script, mode, 'cat/' + name, state])
            cleanup.callback(stop, proc)
            return proc, state

        def blocked(proc, state):
            time.sleep(.35)
            assert proc.poll() is None and not (state / 'entered').exists(), state

        first, a = start('first', 'a', 'a')
        wait_for(a / 'entered', first)
        second, b = start('second', 'b', 'b')
        blocked(second, b)
        (a / 'finish-installs').touch()
        wait_for(b / 'entered', second)
        (b / 'finish-installs').touch()
        for key, work, archive in [('work', 'a', 'c'), ('archive', 'c', 'a')]:
            other, c = start(key, work, archive)
            blocked(other, c)
            stop(other)
            assert other.returncode == 128 + signal.SIGTERM
        stop(first)
        assert first.returncode == 128 + signal.SIGTERM
        next_owner, c = start('next', 'a', 'a', 'selected-build')
        wait_for(c / 'entered', next_owner)
        (c / 'finish-installs').touch()
        last, d = start('last', 'd', 'd')
        blocked(last, d)
        (b / 'exit').touch()
        (c / 'exit').touch()
        assert next_owner.wait(timeout=10) == second.wait(timeout=10) == 0
        wait_for(d / 'entered', last)
        (d / 'finish-installs').touch()
        (d / 'exit').touch()
        assert last.wait(timeout=10) == 0


if __name__ == '__main__':
    main()
