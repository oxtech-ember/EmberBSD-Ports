# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Check package revisions and the identity inside a renderer archive."""

import io
from pathlib import Path
import runpy
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
PREPARE = runpy.run_path(str(
    ROOT / "profiles/common-graphics/tests/prepare-librsvg-package.py"
))


class PackageIdentity(unittest.TestCase):
    def test_revision(self):
        for base in ("librsvg-2.63.5", "shared-mime-info-2.5.1"):
            for suffix in ("", "nb1", "nb12"):
                name = base + suffix
                self.assertEqual(PREPARE["package_name"](Path(name + ".tgz"), base), name)
            for suffix in ("nb0", "nb01", "nb", "nb3x", ".1"):
                with self.subTest(suffix=suffix), self.assertRaises(RuntimeError):
                    PREPARE["package_name"](Path(base + suffix + ".tgz"), base)

    def test_renamed_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "librsvg-2.63.5nb3.tgz"
            with tarfile.open(archive, "w:gz") as package:
                data = b"@name librsvg-2.63.5nb2\n"
                info = tarfile.TarInfo("+CONTENTS")
                info.size = len(data)
                package.addfile(info, io.BytesIO(data))
            name = PREPARE["package_name"](archive, "librsvg-2.63.5")
            with self.assertRaisesRegex(RuntimeError, "wrong package archive"):
                PREPARE["package_entries"](archive, name)


if __name__ == "__main__":
    unittest.main()
