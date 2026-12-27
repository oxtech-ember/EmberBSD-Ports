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
        self.state = self.root / "state"
        self.state.mkdir()

    def set_state(self, packages, edges):
        (self.state / "packages").write_text("\n".join(packages) + "\n")
        (self.state / "edges").write_text("\n".join(edges) + "\n")

    def state_data(self):
        return guard["_state"](self.state)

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
        self.set_state(["devel/demo demo-tools-1.2nb2", "custom/consumer robot-2.1"],
                       ["devel/demo custom/consumer"])
        nodes = {"devel/demo"}
        names = guard["affected_names"](nodes, self.state_data())
        self.assertEqual(names, {"demo", "demo-tools", "robot"})
        (self.root / "scripts").mkdir()
        script = self.root / "scripts" / "prepare.sh"
        script.write_text("pkg_add robot-2.0.tgz\npkg_delete demo-tools-1.2nb1\n")
        self.assertEqual(len(list(guard["stale_consumers"](self.root, nodes, set(), names))), 2)

    def test_checksum_receipt_is_separate_from_install_commands(self):
        (self.profile / "receipt.md").write_text(
            "| `demo-1.0.tgz` | `" + "a" * 64 + "` |\npkg_add demo-1.0.tgz\n")
        errors = list(guard["stale_consumers"](self.root, {"devel/demo"}, set(), {"demo"}))
        self.assertEqual(len(errors), 1)
        self.assertIn("receipt.md:2:", errors[0])

    def test_changed_inputs(self):
        diff = "-Size (old.tar.gz) = 1\n-Size (same.zip) = 1\n+Size (same.zip) = 2\n"
        self.assertEqual(guard["removed_archives"](diff), {"old.tar.gz"})
        self.assertEqual(guard["changed_nodes"](["pkgsrc/devel/demo/files/SOURCE",
                         "profiles/motion/test.sh", "pkgsrc/devel/Makefile"]), {"devel/demo"})

    def test_ci_checks_literal_release_without_a_graph(self):
        (self.recipe / "Makefile").write_text("DISTNAME= demo-1.2.0\n")
        cmake = self.profile / "CMakeLists.txt"
        cmake.write_text("# find_package(demo 0.5 EXACT)\nfind_package(demo\n  1.1 EXACT)\n"
                         "find_package(demo 1.2 EXACT)\nfind_package(dem 0.2 EXACT)\n")
        errors = list(guard["stale_consumers"](self.root, {"devel/demo"}, set(), {"demo"}))
        self.assertEqual(len(errors), 1)
        self.assertIn("EXACT demo 1.1 conflicts", errors[0])

    def test_ci_checks_a_renamed_provider_and_a_changed_consumer(self):
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.root, text=True)

        def snapshot():
            git("add", "pkgsrc")
            return git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                       "commit-tree", git("write-tree").strip(), "-m", "test").strip()

        git("init", "-q")
        provider = self.recipe / "Makefile"
        consumer = self.root / "pkgsrc/local/app/Makefile"
        consumer.parent.mkdir(parents=True)
        provider.write_text("DISTNAME= demo-source-1.3\nPKGNAME= demo-${DISTNAME:C/^.*-//}\n")
        consumer.write_text("DEPENDS+= demo>=1.3:../../devel/demo\n")
        base = snapshot()

        def check():
            return subprocess.run([sys.executable, "-IBS", SCRIPTS / "check-recipe-consumers.py",
                                   "--base", base], cwd=self.root, capture_output=True, text=True)

        provider.write_text(provider.read_text().replace("1.3", "1.2") + "PKGREVISION= 2\n")
        result = check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("demo>=1.3 exceeds demo-1.2nb2", result.stderr)
        consumer.write_text("DEPENDS+= demo>=1.2nb2:../../devel/demo\n")
        self.assertEqual(check().returncode, 0)
        base = snapshot()
        consumer.write_text("DEPENDS+= demo>=1.2nb3:../../devel/demo\n")
        self.assertIn("demo>=1.2nb3 exceeds demo-1.2nb2", check().stderr)
        provider.write_text("DISTNAME= demo-source-1.0\nPKGNAME= demo-${OTHER_VERSION}\n")
        self.assertEqual(check().returncode, 0)

    def test_distinguish_host_and_target_constraints(self):
        self.set_state(["devel/demo demo-1.2", "devel/demo@native demo-1.5",
                        "local/client@native client-1.0"], ["devel/demo@native local/client@native"])
        consumer = self.root / "pkgsrc" / "local" / "client"
        consumer.mkdir(parents=True)
        (consumer / "Makefile").write_text("DEPENDS+= demo>=1.4:../../devel/demo\n")
        check = guard["incompatible_direct_constraints"]
        self.assertEqual(list(check(self.root, {"devel/demo"}, self.state_data())), [])
        self.set_state(["devel/demo demo-1.2", "devel/demo demo-1.5"], [])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.state_data()

    def test_exact_cmake_pin_uses_selected_pkgname(self):
        self.set_state(["math/glm glm-1.2.0nb2"], [])
        cmake = self.profile / "CMakeLists.txt"
        cmake.write_text("find_package(glm 1.1.0 EXACT CONFIG REQUIRED)\n"
                         "find_package(Boost 1.0 EXACT CONFIG REQUIRED)\n"
                         "find_package(glm 1.0 CONFIG REQUIRED)\n")
        errors = list(guard["stale_exact_cmake"](self.root, {"math/glm"}, self.state_data()))
        self.assertEqual(len(errors), 1)
        self.assertIn("EXACT glm 1.1.0 conflicts with glm-1.2.0nb2", errors[0])
        cmake.write_text("find_package(glm 1.2 EXACT CONFIG REQUIRED)\n")
        self.assertEqual(list(guard["stale_exact_cmake"](self.root, {"math/glm"}, self.state_data())), [])
        self.set_state(["devel/boost-libs boost-libs-1.93.0"], [])
        cmake.write_text("find_package(Boost 1.92.0 EXACT CONFIG REQUIRED)\n")
        errors = list(guard["stale_exact_cmake"](self.root, {"devel/boost-libs"}, self.state_data()))
        self.assertEqual(len(errors), 1)
        self.assertIn("EXACT Boost 1.92.0 conflicts with boost-libs-1.93.0", errors[0])

    def test_direct_dependency_floor_follows_dependency_consumer_edge(self):
        consumer = self.root / "pkgsrc" / "local" / "consumer"
        consumer.mkdir(parents=True)
        (consumer / "Makefile").write_text(
            "DEPENDS+= demo>=1.3:../../devel/demo\n"
            "TOOL_DEPENDS+= demo>=99:../../devel/demo\n")
        self.set_state(["devel/demo demo-1.2nb2", "local/consumer consumer-1.0"],
                       ["devel/demo local/consumer"])
        errors = list(guard["incompatible_direct_constraints"](
            self.root, {"devel/demo"}, self.state_data()))
        self.assertEqual(len(errors), 1)
        self.assertIn("demo>=1.3 exceeds demo-1.2nb2", errors[0])
        self.set_state(["devel/demo demo-1.2nb2", "local/consumer consumer-1.0"],
                       ["local/consumer devel/demo"])
        self.assertEqual(list(guard["incompatible_direct_constraints"](
            self.root, {"devel/demo"}, self.state_data())), [])

    def test_changed_provider_and_consumer_report_each_constraint_once(self):
        consumer = self.root / "pkgsrc" / "local" / "consumer"
        consumer.mkdir(parents=True)
        (consumer / "Makefile").write_text(
            "BUILDLINK_API_DEPENDS.demo+= demo>=1.2nb1\n"
            "DEPENDS+= demo>=1.3:../../devel/demo\n")
        self.set_state(["devel/demo demo-1.2", "local/consumer consumer-1.0"],
                       ["devel/demo local/consumer", "local/consumer local/consumer"])
        errors = list(guard["incompatible_direct_constraints"](
            self.root, {"devel/demo", "local/consumer"}, self.state_data()))
        self.assertEqual(len(errors), 2)
        self.assertIn("demo>=1.2nb1", errors[0])
        self.assertIn("demo>=1.3", errors[1])

    def test_valid_minimum_wildcard_and_unknown_constraint_are_ignored(self):
        consumer = self.root / "pkgsrc" / "local" / "consumer"
        consumer.mkdir(parents=True)
        (consumer / "Makefile").write_text(
            "DEPENDS+= demo>=1.1:../../devel/demo\n"
            "DEPENDS+= demo-[0-9]*:../../devel/demo\n"
            "DEPENDS+= demo>=${DEMO_VERSION}:../../devel/demo\n")
        self.set_state(["devel/demo demo-1.2nb2", "local/consumer consumer-1.0"],
                       ["devel/demo local/consumer"])
        self.assertEqual(list(guard["incompatible_direct_constraints"](
            self.root, {"devel/demo"}, self.state_data())), [])

    def test_api_floor_cannot_exceed_own_actual_package(self):
        (self.recipe / "buildlink3.mk").write_text(
            "BUILDLINK_API_DEPENDS.demo+= demo>=1.3\n")
        self.set_state(["devel/demo demo-1.2nb2"], [])
        errors = list(guard["incompatible_direct_constraints"](
            self.root, {"devel/demo"}, self.state_data()))
        self.assertEqual(len(errors), 1)
        self.assertIn("demo>=1.3 exceeds demo-1.2nb2", errors[0])
        (self.recipe / "buildlink3.mk").write_text(
            "BUILDLINK_API_DEPENDS.demo+= demo>=1.1\n")
        self.assertEqual(list(guard["incompatible_direct_constraints"](
            self.root, {"devel/demo"}, self.state_data())), [])


if __name__ == "__main__":
    unittest.main()
