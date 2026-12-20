# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""A prepared source is refused when its receipt names another Ports recipe.

The check runs against this checkout's own recipes and Git objects."""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'scripts/prepared-source-current.py'
GIT = os.environ['EXPORT_TEST_GIT']
spec = importlib.util.spec_from_file_location('prepared_source_current', SCRIPT)
current = importlib.util.module_from_spec(spec)
spec.loader.exec_module(current)


class PreparedSourceCurrentTest(unittest.TestCase):
    def setUp(self):
        self.sdk = os.environ['EMBERBSD_SDK_SOURCE']
        self.work = tempfile.TemporaryDirectory(dir=os.environ['EMBERBSD_TEST_WORK'])
        self.addCleanup(self.work.cleanup)

    def receipt(self, name, package, identity):
        source = Path(self.work.name, name)
        source.mkdir()
        (source / current.RECEIPT).write_text(json.dumps({
            'format': 'emberbsd-prepared-source', 'version': 1, 'package': package,
            'identity': identity, 'tree_sha256': '0' * 64}))
        return source

    def check(self, *sources, patch=None):
        command = [sys.executable, '-B', str(SCRIPT), '--sdk-source', self.sdk, '--git', GIT]
        if patch:
            command += ['--patch', patch]
        for name, path in sources:
            command += ['--source', f'{name}={path}']
        return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def libevent_identity(self):
        script, package = current.OWNERS['libevent']
        owner = current.owner_module('libevent', ROOT / script)
        return {'effective': owner.git_effective_identity(GIT),
                'owner_sha256': hashlib.sha256((ROOT / script).read_bytes()).hexdigest()}

    def test_receipt_of_the_current_recipe_passes(self):
        source = self.receipt('libevent', 'devel/libevent', self.libevent_identity())
        result = self.check(('libevent', source))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'current': ['libevent']})
        self.assertEqual(result.stderr, '')

    def test_retired_receipts_are_rejected(self):
        for api in (1, 2):
            record = self.libevent_identity()
            record['effective']['api'] = api
            with self.subTest(api=api):
                result = self.check(('libevent', self.receipt(str(api), 'devel/libevent', record)))
                self.assertEqual(result.returncode, 1)
                self.assertIn('another devel/libevent recipe', result.stderr)
        record = self.libevent_identity()
        record['effective']['legacy_api2_sha256'] = record['effective']['effective_package_sha256']
        result = self.check(('libevent', self.receipt('bridge', 'devel/libevent', record)))
        self.assertEqual(result.returncode, 1)

    def test_describe_names_the_receipt_identity_and_the_distfiles(self):
        patch_tool = shutil.which('gpatch') or shutil.which('patch')
        command = [sys.executable, '-B', str(SCRIPT), '--sdk-source', self.sdk, '--git', GIT,
                   '--patch', patch_tool, '--describe', 'libevent', '--describe', 'libarchive',
                   '--describe', 'devel/editline', '--describe', 'devel/gettext',
                   '--describe', 'devel/gtexinfo']
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        described = json.loads(result.stdout)
        # A receipt with this identity is current.
        self.assertEqual(described['libevent']['effective'], self.libevent_identity()['effective'])
        self.assertEqual(described['libevent']['package'], 'devel/libevent')
        self.assertTrue(described['libevent']['distfiles'])
        self.assertTrue(all(name.startswith('libevent-') for name in described['libevent']['distfiles']))
        # The libarchive payload is the exported files directory: no distfile.
        self.assertEqual(described['libarchive']['distfiles'], [])
        self.assertEqual(described['devel/editline']['package'], 'devel/editline')
        self.assertTrue(described['devel/editline']['distfiles'][0].startswith('libedit-'))
        # The archive that the texinfo recipe extracts is in its distinfo.
        self.assertIn('texinfo-7.3.tar.xz', described['devel/gtexinfo']['distfiles'])
        # A package path selects the owner of the package: gettext binds two recipes.
        owner = current.owner_module('gettext', ROOT / current.OWNERS['gettext'][0])
        self.assertEqual(described['devel/gettext']['effective'], owner.git_effective_identity(GIT))
        unknown = subprocess.run(command[:-10] + ['--describe', 'unknown'], stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True)
        self.assertNotEqual(unknown.returncode, 0)
        self.assertIn('known source name', unknown.stderr)

    def test_openldap_identity_binds_common_version(self):
        owner = current.owner_module('openldap', ROOT / current.OWNERS['openldap'][0])
        selector = current.selector()
        raw = {'package': 'databases/openldap', 'upstream': '1' * 40,
               'api': 3, 'effective_package_sha256': '2' * 64}
        with patch.object(owner, 'identity_module') as selected, patch.object(owner, 'version_bytes', return_value=b'2.7.1') as version:
            selected.return_value.git_package_identity.side_effect = lambda *args: dict(raw)
            first = owner.git_effective_identity(GIT)
            expected = hashlib.sha256(bytes.fromhex('2' * 64) + hashlib.sha256(b'2.7.1').digest()).hexdigest()
            self.assertEqual(first['effective_package_sha256'], expected)
            self.assertEqual(set(first), set(raw))
            self.assertTrue(selector.matches_current_git_package(first, owner.git_effective_identity(GIT)))
            version.return_value = b'2.7.2'
            self.assertFalse(selector.matches_current_git_package(first, owner.git_effective_identity(GIT)))
            version.return_value = b'2.7.1'
            raw['effective_package_sha256'] = '4' * 64
            self.assertFalse(selector.matches_current_git_package(first, owner.git_effective_identity(GIT)))

    def test_gettext_identity_binds_both_recipes(self):
        owner = current.owner_module('gettext', ROOT / current.OWNERS['gettext'][0])
        selector = current.selector()
        def raw(package, digest):
            return {'api': 3, 'package': package, 'upstream': '1' * 40,
                    'effective_package_sha256': digest * 64}
        records = {'devel/gettext': raw('devel/gettext', '2'),
                   'devel/gettext-tools': raw('devel/gettext-tools', '3')}
        with patch.object(owner, 'identity_module') as selected:
            selected.return_value.git_package_identity.side_effect = lambda root, package, git: dict(records[package])
            first = owner.git_effective_identity(GIT)
            expected = hashlib.sha256(json.dumps(['2' * 64, '3' * 64], separators=(',', ':')).encode('ascii')).hexdigest()
            self.assertEqual(first['effective_package_sha256'], expected)
            self.assertEqual(set(first), set(records['devel/gettext']))
            for package in records:
                before = records[package]
                records[package] = dict(before, effective_package_sha256='7' * 64)
                self.assertFalse(selector.matches_current_git_package(first, owner.git_effective_identity(GIT)))
                records[package] = before

    def test_receipt_of_another_recipe_is_stale(self):
        # A tree prepared before a recipe change (a stale Ports pin) names
        # other effective recipe objects.
        identity = self.libevent_identity()
        identity['effective']['effective_package_sha256'] = '1' * 64
        source = self.receipt('libevent', 'devel/libevent', identity)
        result = self.check(('libevent', source))
        self.assertEqual(result.returncode, 1)
        self.assertIn('libevent: ' + str(source) + ' is stale: it was prepared from another devel/libevent recipe',
                      result.stderr)

    def test_pkgsrc_pin_alone_does_not_make_a_receipt_stale(self):
        # The upstream revision is provenance: the effective recipe decides.
        identity = self.libevent_identity()
        identity['effective']['upstream'] = '2' * 40
        result = self.check(('libevent', self.receipt('libevent', 'devel/libevent', identity)))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_other_owner_script_is_reported_not_refused(self):
        identity = self.libevent_identity()
        identity['owner_sha256'] = '3' * 64
        result = self.check(('libevent', self.receipt('libevent', 'devel/libevent', identity)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('prepared by another scripts/source-inputs/libevent/source.py', result.stderr)

    def test_foreign_or_unidentified_receipt_is_stale(self):
        foreign = self.receipt('foreign', 'devel/other', self.libevent_identity())
        unnamed = self.receipt('unnamed', 'devel/byacc', {'fixture': True})
        result = self.check(('libevent', foreign), ('byacc', unnamed))
        self.assertEqual(result.returncode, 1)
        self.assertIn('libevent: ' + str(foreign) + ' is not a prepared devel/libevent source', result.stderr)
        self.assertIn('byacc: ' + str(unnamed) + ' is stale: its receipt does not name its recipe', result.stderr)

    def test_libopts_recipe_with_infrastructure_patch(self):
        # The AutoGen recipe is changed by an infrastructure patch; its
        # receipt records recipe file digests, rebuilt here from Git objects
        # and the patch, as the export makes them.
        patch = os.environ.get('EMBERBSD_TEST_GPATCH') or shutil.which('gpatch')
        if not patch:
            self.skipTest('GNU patch is not available')
        selector = current.selector()
        contents = current.recipe_files(selector, 'devel/autogen', GIT, patch)
        recipe = {'devel/autogen/distinfo': hashlib.sha256(contents['distinfo']).hexdigest()}
        recipe.update({'devel/autogen/' + name: hashlib.sha256(data).hexdigest()
                       for name, data in sorted(contents.items()) if name.startswith('patches/patch-')})
        generation = current.load(ROOT / 'scripts/source-inputs/autogen/recipe.py', 'autogen_recipe_test')
        with tempfile.TemporaryDirectory(dir=self.work.name) as temporary:
            for name in ('Makefile', 'Makefile.common', 'options.mk'):
                if name in contents:
                    Path(temporary, name).write_bytes(contents[name])
            generated = generation.generation_recipe(temporary)
        identity = {'package': 'autogen', 'recipe': recipe, 'generation_recipe': generated}
        source = self.receipt('libopts', 'devel/autogen', identity)
        result = self.check(('libopts', source), patch=patch)
        self.assertEqual(result.returncode, 0, result.stderr)
        # Without the infrastructure patch the Makefile differs.
        unpatched = self.receipt('unpatched', 'devel/autogen', dict(identity, generation_recipe={
            'Makefile': current.sha256(b'unpatched\n')}))
        result = self.check(('libopts', unpatched), patch=patch)
        self.assertEqual(result.returncode, 1)
        self.assertIn('it was prepared from another devel/autogen recipe', result.stderr)
        result = self.check(('libopts', source))
        self.assertEqual(result.returncode, 1)
        self.assertIn('select --patch', result.stderr)

    def test_describe_shares_inputs_without_mutating_later_results(self):
        selector = current.selector()
        script, package = current.OWNERS['tree-sitter']
        owner = current.owner_module('tree-sitter', ROOT / script)
        self.assertIs(owner.Owner().identity_module(), selector)
        original = selector.git_package_inputs
        from unittest.mock import patch
        with patch.object(selector, 'git_package_inputs', wraps=original) as query:
            with current.recipe_query_cache():
                identity = owner.git_effective_identity(GIT)
                inputs = selector.git_package_inputs(ROOT, package, GIT)
                self.assertEqual(inputs.pop('upstream'), identity['upstream'])
                inputs['tree'].clear()
                fresh = selector.git_package_inputs(ROOT, package, GIT)
                self.assertIn('Makefile', fresh['tree'])
                self.assertIn('upstream', fresh)
                self.assertEqual(query.call_count, 1)
            self.assertIs(selector.git_package_inputs, query)
        self.assertIs(selector.git_package_inputs, original)

    def test_gitlink_is_checked_once_per_batch(self):
        from unittest.mock import patch
        module = current.selector()
        original = module.pkgsrc_revision
        with patch.object(module, 'pkgsrc_revision', wraps=original) as query:
            for batch in (1, 2):
                with current.recipe_query_cache():
                    for name in ('libarchive', 'byacc'):
                        module.git_package_inputs(ROOT, current.OWNERS[name][1], GIT)
                self.assertEqual(query.call_count, batch)
        self.assertIs(module.pkgsrc_revision, original)

    def test_configuration_is_read_once_for_every_source(self):
        selector = current.selector()
        exporter_path = ROOT / 'scripts/prepare-pkgsrc.py'
        exporter = selector._exporter(exporter_path)
        self.assertEqual(Path(exporter.__file__), exporter_path)
        self.assertIs(exporter, selector._exporter(exporter_path))
        self.assertIs(exporter.configuration(ROOT), exporter.configuration(ROOT))


if __name__ == '__main__':
    unittest.main()
