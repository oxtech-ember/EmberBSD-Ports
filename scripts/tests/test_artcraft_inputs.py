#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Test patch updates and multiple revisions of one Cargo workspace."""
from io import BytesIO
from pathlib import Path
import runpy
import tarfile
import tempfile
import unittest


GEN = runpy.run_path(Path(__file__).resolve().parents[1] / 'artcraft-inputs.py')


class CraftInputs(unittest.TestCase):
    def setUp(self):
        context = tempfile.TemporaryDirectory()
        self.addCleanup(context.cleanup)
        self.root = Path(context.name)

    def test_patch_update_preserves_sibling_and_archive(self):
        app = self.root / 'one'
        folder = app / 'patches'
        folder.mkdir(parents=True)
        link = app / 'distinfo'
        shared = self.root / 'artcraft.distinfo'
        link.symlink_to('../artcraft.distinfo')
        original = 'BLAKE2s (unavailable.tar.gz) = archive\nSHA1 (patch-two_source) = sibling\n'
        shared.write_text(original)
        patch = folder / 'patch-one_source'
        patch.write_bytes(b'$NetBSD$\nabc')
        GEN['refresh_patches'](app)
        self.assertIn('SHA1 (patch-one_source) = a9993e364706816aba3e25717850c26c9cd0d89d\n',
                      shared.read_text())
        self.assertTrue(link.is_symlink())
        stamp = shared.stat().st_mtime_ns
        GEN['refresh_patches'](app)
        self.assertEqual(stamp, shared.stat().st_mtime_ns)
        patch.unlink()
        GEN['refresh_patches'](app)
        self.assertEqual(shared.read_text(), original)
        (folder / 'patch-two_source').touch()
        with self.assertRaises(ValueError):
            GEN['refresh_patches'](app)
        self.assertEqual(shared.read_text(), original)

    def test_select_only_the_revision_that_provides_the_crate(self):
        first, second = 'a' * 40, 'b' * 40
        lock = ''.join(
            f'[[package]]\nname = "craft-{name}"\n'
            f'source = "git+https://github.com/storytold/craft-libs.git?rev={rev}#{rev}"\n'
            for name, rev in [('svg', first), ('ui-contract', first), ('xml', second)]
        ).encode()
        app = self.root / 'one'
        app.mkdir()
        (app / 'Cargo.lock').write_bytes(lock)
        with tarfile.open(self.root / 'one-1.tar.gz', 'w:gz') as archive:
            entry = tarfile.TarInfo('one-1/Cargo.lock')
            entry.size = len(lock)
            archive.addfile(entry, BytesIO(lock))
        *_, settings = GEN['index'](self.root, ['one-1'], self.root)
        self.assertEqual(dict(settings), {
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{first} svg': {'one'},
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{first} icon-svg': {'one'},
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{second} craft-xml-042': {'one'},
        })


if __name__ == '__main__':
    unittest.main()
