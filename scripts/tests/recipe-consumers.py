#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Exercise graph selection and the changed-recipe consumer guard."""

from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
guard = runpy.run_path(str(SCRIPTS / "check-recipe-consumers.py"))


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.packages = self.root / "packages"
        self.profile = self.root / "profiles" / "motion"
        self.profile.mkdir(parents=True)
        self.recipe = self.root / "pkgsrc" / "devel" / "demo"
        (self.recipe / "files").mkdir(parents=True)

    def select(self, *nodes):
        return subprocess.run(
            [sys.executable, "-IBS", SCRIPTS / "graph-packages.py", self.root, *nodes],
            capture_output=True, text=True)

    def test_graph_identity(self):
        self.packages.write_text("devel/demo@native demo-1.2\ndevel/demo demo-1.2nb8\n")
        p = self.select("devel/demo", "devel/demo@native")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout, "devel/demo demo-1.2nb8\ndevel/demo@native demo-1.2\n")

    def test_fail_before_output(self):
        for text in ("", "devel/demo@native demo-1.2\n", "devel/demo demo-1\n" * 2,
                     "devel/demo ../demo-1.2\n", "devel/demo demo-1.2 extra\n"):
            with self.subTest(text=text):
                self.packages.write_text("devel/ok ok-1.0\n" + text)
                p = self.select("devel/ok", "devel/demo")
                self.assertNotEqual(p.returncode, 0)
                self.assertEqual(p.stdout, "")

    def test_stale_consumers(self):
        (self.profile / "install.sh").write_text('pkg_add "$dir/demo-1.1nb3.tgz"\n')
        (self.profile / "sources.tsv").write_text("devel/demo\tdemo-1.1.tar.gz\tsha\turl\n")
        (self.recipe / "distinfo").write_text("Size (demo-1.2.tar.gz) = 23\n")
        (self.recipe / "Makefile").write_text("DISTNAME=\tdemo-1.2\n")
        (self.recipe / "files/SOURCE").write_text("Release: 1.1\n")
        check = guard["stale_consumers"]
        self.assertEqual(len(list(check(self.root, {"devel/demo"}, set(), {"demo"}))), 3)
        self.assertEqual(list(check(self.root, {"other/pkg"}, set(), {"pkg"})), [])
        (self.profile / "install.sh").write_text('pkg_add "$dir/$pkgname.tgz"\n')
        (self.profile / "sources.tsv").write_text("devel/demo\tdemo-1.2.tar.gz\tsha\turl\n")
        (self.recipe / "files/SOURCE").write_text("Release: @PKGVERSION_NOREV@\n")
        (self.profile / "validation.md").write_text("Tested demo-1.1nb3.tgz\n")
        self.assertEqual(list(check(self.root, {"devel/demo"}, set(), {"demo"})), [])

    def test_graph_alias_and_reverse_dependency(self):
        self.packages.write_text("devel/demo demo-tools-1.2nb2\ncustom/consumer robot-2.1\n")
        (self.root / "edges").write_text("devel/demo custom/consumer\n")
        nodes = {"devel/demo"}
        names = guard["affected_names"](nodes, self.root)
        self.assertEqual(names, {"demo", "demo-tools", "robot"})
        (self.root / "scripts").mkdir()
        script = self.root / "scripts" / "prepare.sh"
        script.write_text("pkg_add robot-2.0.tgz\npkg_delete demo-tools-1.2nb1\n")
        self.assertEqual(len(list(guard["stale_consumers"](self.root, nodes, set(), names))), 2)

    def test_changed_inputs(self):
        diff = "-Size (old.tar.gz) = 1\n-Size (same.zip) = 1\n+Size (same.zip) = 2\n"
        self.assertEqual(guard["removed_archives"](diff), {"old.tar.gz"})
        self.assertEqual(guard["changed_nodes"](["pkgsrc/devel/demo/files/SOURCE",
                         "profiles/motion/test.sh", "pkgsrc/devel/Makefile"]), {"devel/demo"})


if __name__ == "__main__":
    unittest.main()
