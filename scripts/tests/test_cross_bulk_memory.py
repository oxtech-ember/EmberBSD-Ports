# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Exercise memory contention independently of the number of host CPUs."""

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cross_bulk_memory as memory


class MemoryJobs(unittest.TestCase):
    def test_reserved_memory_and_partial_allocation(self):
        with tempfile.TemporaryDirectory() as root:
            with patch.object(memory, 'available_memory', return_value=16 * memory.GIB):
                with memory.compile_slots(root, 5) as first:
                    with memory.compile_slots(root, 24) as second:
                        self.assertEqual((first, second), (5, 2))
                with memory.compile_slots(root, 24) as again:
                    self.assertEqual(again, 7)
            with patch.object(memory, 'available_memory', return_value=0):
                with memory.compile_slots(root, 24) as low:
                    self.assertEqual(low, 1)

    def test_failure_returns_slots(self):
        with tempfile.TemporaryDirectory() as root, \
                patch.object(memory, 'available_memory', return_value=10 * memory.GIB):
            with self.assertRaises(InterruptedError):
                with memory.compile_slots(root, 8):
                    raise InterruptedError
            with memory.compile_slots(root, 8) as jobs:
                self.assertEqual(jobs, 4)

    def test_netbsd_counts_the_file_cache(self):
        report = ('     4096 bytes per page\n   250000 pages free\n'
                  '   366000 pages inactive\n  4750000 cached file pages\n')
        self.assertEqual(memory.netbsd_memory(report), 5000000 * 4096)

    def test_linux_available_and_ancestor_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = Path(tmp) / 'proc'
            root = Path(tmp) / 'cgroup'
            (proc / 'self').mkdir(parents=True)
            (root / 'runner/job').mkdir(parents=True)
            (proc / 'meminfo').write_text('MemAvailable: 16777216 kB\n')
            (proc / 'self/cgroup').write_text('0::/runner/job\n')
            (root / 'runner/job/memory.max').write_text('max')
            (root / 'runner/memory.max').write_text(str(12 * memory.GIB))
            (root / 'runner/memory.current').write_text(str(4 * memory.GIB))
            self.assertEqual(memory.linux_memory(proc, root), 8 * memory.GIB)
            (proc / 'meminfo').write_text('MemAvailable: 1048576 kB\n')
            self.assertEqual(memory.linux_memory(proc, root), memory.GIB)


if __name__ == '__main__':
    unittest.main()
