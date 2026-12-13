#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Real sysroot-fetch interruption with descendants.
import ast
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
sys.dont_write_bytecode = True
from llvm_fixture import FILES, load_sdk
sdk, args = load_sdk()
if len(args) != 1:
    sys.exit('Use NEW_WORK')
work = Path(args[0]).absolute()
work.mkdir()
cross = FILES.resolve().parents[3] / 'profiles/common-build-tools/cross'


def present(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def sleeper(path, pids):
    path.write_text(f'''#!{sys.executable}
import os,pathlib,signal,time
child=os.fork()
if child == 0:
    while True: time.sleep(0.05)
def stopped(sig, frame):
    os.kill(child, signal.SIGTERM)
    os.waitpid(child, 0)
    raise SystemExit(128+sig)
for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT): signal.signal(sig, stopped)
pathlib.Path({str(pids)!r}).write_text(str(os.getpid())+' '+str(child))
while True: time.sleep(0.05)
''')
    path.chmod(0o755)


for number in (signal.SIGTERM, signal.SIGHUP):
    case = work / signal.Signals(number).name
    case.mkdir()
    pids = case / 'pids'
    commands = case / 'bin'
    commands.mkdir()
    sleeper(commands / 'curl', pids)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1',
               PATH=str(commands) + ':' + os.environ['PATH'])
    command = [sys.executable, '-B', str(cross / 'fetch-sysroot.py'),
               '--sdk-source', sdk, 'a' * 40, 'b' * 64, str(case / 'output')]
    accepted = case / 'output/receipt.json'
    process = None
    owned = []
    try:
        with (case / 'cli.log').open('wb') as log:
            process = subprocess.Popen(command, env=env, stdout=log, stderr=log, start_new_session=True)
            deadline = time.monotonic() + 15
            while not pids.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.02)
            assert pids.exists(), (case / 'cli.log').read_text()
            owned = list(map(int, pids.read_text().split()))
            os.kill(process.pid, number)
            status = process.wait(timeout=15)
            assert status == 128 + number, f'fetch: expected {128 + number}, got {status}'
            deadline = time.monotonic() + 3
            while any(present(pid) for pid in owned) and time.monotonic() < deadline:
                time.sleep(0.02)
            assert not any(present(pid) for pid in owned), 'signal left a fetch process or descendant alive'
            assert not accepted.exists(), 'Interrupted fetch published a receipt'
    finally:
        # Own only the fixture child and its descendants. Baseline failures
        # must not leave a process behind.
        if owned and present(owned[0]):
            os.kill(owned[0], signal.SIGTERM)
        if process and process.poll() is None:
            process.kill(); process.wait()
        deadline = time.monotonic() + 3
        while any(present(pid) for pid in owned) and time.monotonic() < deadline:
            time.sleep(0.02)
        for pid in owned:
            if present(pid): os.kill(pid, signal.SIGKILL)
# Every mutating entrypoint must opt in. Merely importing a library does not
# install process-wide signal policy.
def installs_signal_policy(nodes):
    return any(isinstance(n, ast.Call) and
               ((isinstance(n.func, ast.Name) and n.func.id == 'install_signal_handlers') or
                (isinstance(n.func, ast.Attribute) and n.func.attr == 'install_signal_handlers'))
               for node in nodes for n in ast.walk(node))


for path in [*cross.glob('*.py'), *FILES.glob('*.py')]:
    source = ast.parse(path.read_text())
    main = [n for n in source.body if isinstance(n, ast.If) and '__name__' in ast.unparse(n.test)]
    if not main:
        continue
    if installs_signal_policy(main):
        continue
    delegated = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'main'
                    for node in main for n in ast.walk(node))
    function_main = next((n for n in source.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                          and n.name == 'main'), None)
    assert delegated and function_main is not None and installs_signal_policy([function_main]), str(path)
print('PASS: TERM/HUP drain actual sysroot-fetch CLI descendants; all mutating entrypoints opt in')
