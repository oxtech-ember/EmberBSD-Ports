#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Test patch updates and multiple revisions of one Cargo workspace."""
import hashlib
from io import BytesIO
from pathlib import Path
import runpy
import tarfile
import tempfile
import unittest


GEN = runpy.run_path(Path(__file__).resolve().parents[1] / 'artcraft-inputs.py')


class CraftInputs(unittest.TestCase):
    def test_archive_digests_and_cargo_identity(self):
        data = bytes(range(256)) * 4096 + b'tail'
        expected = hashlib.sha256(data).hexdigest()
        rows = (f'BLAKE2s (a.crate) = {hashlib.blake2s(data).hexdigest()}',
                f'SHA512 (a.crate) = {hashlib.sha512(data).hexdigest()}',
                f'Size (a.crate) = {len(data)} bytes')
        for checksum in (None, expected):
            self.assertEqual(GEN['archive_digests'](BytesIO(data), 'a.crate', checksum), rows)
        with self.assertRaisesRegex(ValueError, 'Cargo checksum mismatch: a.crate'):
            GEN['archive_digests'](BytesIO(data[:-1]), 'a.crate', expected)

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
            + ('dependencies = ["zbus 6.7.0"]\n' if name == 'platform' else '')
            for name, rev in [('svg', first), ('ui-contract', first), ('xml', second), ('jxl', second),
                              ('automation', second), ('update', first), ('dialogs', first),
                              ('platform', second), ('font-store', second)]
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
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{second} automation-hmac': {'one'},
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{first} update-sha2': {'one'},
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{second} platform-zbus6': {'one'},
            f'ARTCRAFT_FONT_STORE_SRC=\tcraft-libs-{second}': {'one'},
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{first} svg': {'one'},
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{first} icon-svg': {'one'},
            f'ARTCRAFT_GIT_PATCHES+=\tcraft-libs-{second} craft-xml-042': {'one'},
            f'ARTCRAFT_JXL_MANIFESTS+=\t../craft-libs-{second}/Cargo.toml': {'one'},
        })


if __name__ == '__main__':
    unittest.main()
