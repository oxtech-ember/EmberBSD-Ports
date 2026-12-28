#!/usr/pkg/bin/python3.15
# SPDX-License-Identifier: BSD-2-Clause
"""Create an isolated PTY pair and run the serialport exchange test."""

import os
import select
import subprocess
import sys
import tempfile
import time
import tty


def main() -> int:
    if len(sys.argv) != 5:
        print("usage: pty-exchange.py NODE CHECK_SCRIPT SERIALPORT_MODULE DELAY_MS", file=sys.stderr)
        return 2

    node, check_script, module_dir = sys.argv[1:4]
    delay_ms = int(sys.argv[4])
    try:
        import pty
    except ImportError:
        print("FAIL serial PTY exchange: Python has no pty module")
        return 1

    master_fd, slave_fd = pty.openpty()
    try:
        if not os.isatty(master_fd) or not os.isatty(slave_fd):
            raise RuntimeError("Python did not create a usable PTY pair")
        tty.setraw(slave_fd)
        slave_path = os.ttyname(slave_fd)
        env = os.environ.copy()
        env["PTY_SLAVE"] = slave_path
        env["SERIALPORT_MODULE"] = module_dir
        with tempfile.TemporaryDirectory(prefix="serial-pty-smoke-") as temp_dir:
            ready_path = os.path.join(temp_dir, "ready")
            env["PTY_READY_FILE"] = ready_path
            child = subprocess.Popen(
                [node, check_script],
                env=env,
                stdin=subprocess.DEVNULL,
                close_fds=True,
            )
            try:
                deadline = time.monotonic() + 30
                while not os.path.exists(ready_path):
                    if child.poll() is not None:
                        return child.returncode
                    if time.monotonic() >= deadline:
                        raise TimeoutError("serial binding did not open the PTY slave")
                    time.sleep(0.05)

                if delay_ms:
                    time.sleep(delay_ms / 1000.0)
                started = time.monotonic()
                os.write(master_fd, b"PTY-IN")
                received = bytearray()
                # Require a reply before the Node.js read watchdog can wake the loop.
                deadline = started + 4
                while b"PTY-OUT" not in received and time.monotonic() < deadline:
                    readable, _, _ = select.select([master_fd], [], [], 0.2)
                    if readable:
                        received.extend(os.read(master_fd, 64))
                if b"PTY-OUT" not in received:
                    raise TimeoutError("serial binding did not reply through the PTY")
                print(f"Serial reply took {(time.monotonic() - started) * 1000:.1f} ms", flush=True)
                return child.wait(timeout=20)
            finally:
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()
    finally:
        os.close(slave_fd)
        os.close(master_fd)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (TimeoutError, subprocess.TimeoutExpired) as error:
        print(f"FAIL serial PTY exchange: {error}", file=sys.stderr)
        raise SystemExit(1)
