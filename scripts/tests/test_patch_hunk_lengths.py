#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Check overlay unified patch hunk counts without rejecting other formats."""

import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'prepare-pkgsrc.py'
SPEC = importlib.util.spec_from_file_location('prepare_pkgsrc_hunk_test', SCRIPT)
prepare = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prepare)


class PatchHunkLengths(unittest.TestCase):
    def check(self, body):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'patch-test'
            path.write_bytes(body)
            prepare.patch_sha1(path)

    def test_rejects_mismatched_addition_and_removal_counts(self):
        for counts in (b'-2 +2,2', b'-2,2 +2'):
            with self.subTest(counts=counts), self.assertRaisesRegex(prepare.ExportError, 'line counts differ'):
                self.check(b'--- a\n+++ b\n@@ ' + counts + b' @@\n-old\n+new\n')

    def test_checksum_cannot_hide_a_truncated_hunk(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / 'Makefile').touch()
            (root / 'patches').mkdir()
            patch = b'--- a\n+++ b\n@@ -1,2 +1,2 @@\n-old\n+new\n'
            (root / 'patches/patch-a').write_bytes(patch)
            (root / 'distinfo').write_text('SHA1 (patch-a) = ' + hashlib.sha1(patch).hexdigest() + '\n')
            with self.assertRaisesRegex(prepare.ExportError, 'line counts differ'):
                prepare.check_recipe(root, 'fixture', root)

    def test_next_header_does_not_complete_a_short_hunk(self):
        with self.assertRaisesRegex(prepare.ExportError, 'line counts differ'):
            self.check(b'@@ -1,2 +1,2 @@\n-old\n+new\n@@ -7 +7 @@\n-a\n+b\n')

    def test_distinguishes_file_headers_from_changes(self):
        self.check(b'--- a\n+++ b\n@@ -1 +1 @@\n--- old\n+++ new\n'
                   b'--- a/next\n+++ b/next\n@@ -0,0 +1 @@\n+added\n')

    def test_accepts_context_and_omitted_count(self):
        self.check(b'--- a/a\n+++ b/a\n@@ -1,3 +1,3 @@\n context\n-old\n+new\n tail\n')
        self.check(b'--- a/a\n+++ b/a\n@@ -2 +2 @@\n-old\n+new\n')

    def test_accepts_no_newline_marker(self):
        self.check(b'--- a/a\n+++ b/a\n@@ -1 +1 @@\n-old\n\\ No newline at end of file\n+new\n\\ No newline at end of file')

    def test_blank_context_and_mail_footer(self):
        self.check(b'@@ -1,2 +1,2 @@\n-old\n+new\n\n-- \ncgit v1.3\n')

    def test_ignores_non_unified_patch(self):
        self.check(b'Index: file.c\nRCS file: /cvs/file.c\ndiff -c file.c.orig file.c\n*** 1,2 ****\n')


if __name__ == '__main__':
    unittest.main()
