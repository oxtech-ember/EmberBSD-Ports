# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Bound concurrent compiler jobs in large C++ builds across the host."""

from contextlib import contextmanager, ExitStack
import fcntl
import os
from pathlib import Path
import subprocess
import sys
import time

GIB = 1 << 30
# Leave space for the OS, one link and small independent packages. This
# estimates compiler pressure. It does not enforce a process address limit.
JOB_BYTES = 2 * GIB
RESERVE = 2 * GIB


def linux_memory(proc=Path('/proc'), root=Path('/sys/fs/cgroup')):
    available = next(int(s.split()[1]) * 1024 for s in
                     (proc / 'meminfo').read_text().splitlines() if s.startswith('MemAvailable:'))
    # A unified cgroup can have a lower limit at any ancestor. A container
    # can also expose only its own subtree at the root of the mount.
    try:
        entry = next(line[3:] for line in (proc / 'self/cgroup').read_text().splitlines()
                     if line.startswith('0::/'))
    except (OSError, StopIteration):
        entry = '/'
    directory = root / entry.lstrip('/')
    if '..' in directory.parts:
        directory = root
    while True:
        try:
            limit = (directory / 'memory.max').read_text().strip()
            if limit != 'max':
                used = int((directory / 'memory.current').read_text())
                available = min(available, max(0, int(limit) - used))
        except (OSError, ValueError):
            pass
        if directory == root:
            return available
        directory = directory.parent


def netbsd_memory(report):
    # SC_AVPHYS_PAGES counts free pages only. The file cache also returns
    # memory under pressure, and it holds most of RAM during a long build.
    values = {}
    for line in report.splitlines():
        number, _, name = line.strip().partition(' ')
        if number.isdigit():
            values[name] = int(number)
    return ((values['pages free'] + values['cached file pages']) *
            values['bytes per page'])


def darwin_pages():
    # HOST_VM_INFO returns free, active and inactive counts in that order.
    import ctypes as c
    lib = c.CDLL(None)
    stats = (c.c_uint * 32)()
    count = c.c_uint(len(stats))
    if lib.host_statistics(lib.mach_host_self(), 2, stats, c.byref(count)) or count.value < 3:
        raise OSError('host_statistics failed')
    return stats[0] + stats[2]


def available_memory():
    size = os.sysconf('SC_PAGE_SIZE')
    physical = os.sysconf('SC_PHYS_PAGES') * size
    try:
        if sys.platform.startswith('linux'):
            return min(physical, linux_memory())
        if sys.platform.startswith('netbsd'):
            report = subprocess.run(['/usr/bin/vmstat', '-s'], check=True,
                                    capture_output=True, text=True).stdout
            return min(physical, netbsd_memory(report))
        pages = darwin_pages() if sys.platform == 'darwin' else os.sysconf('SC_AVPHYS_PAGES')
        if pages >= 0:
            return min(physical, pages * size)
    except (OSError, ValueError, AttributeError, StopIteration, KeyError,
            subprocess.CalledProcessError):
        pass
    return physical // 2


@contextmanager
def compile_slots(root, limit):
    """Take memory slots before CPU tokens. A waiting worker holds neither."""
    with ExitStack() as held:
        while True:
            count = max(1, (available_memory() - RESERVE) // JOB_BYTES)
            taken = 0
            for index in range(count):
                fd = os.open(os.path.join(root, f'compile-{index}'),
                             os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    os.close(fd)
                    continue
                except BaseException:
                    os.close(fd)
                    raise
                held.callback(os.close, fd)
                taken += 1
                if taken == limit:
                    break
            if taken:
                yield taken
                return
            time.sleep(0.1)
