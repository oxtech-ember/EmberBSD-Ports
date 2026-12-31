#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD; AI-assisted dependency revision check regressions.
"""Subprocess checks for scripts/check-cross-revisions.py."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
SCRIPT = SCRIPTS / 'check-cross-revisions.py'
CROSS = '.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD"'

# A shared Makefile with a cross-only revision and a wrapper SDK package,
# like textproc/icu and textproc/icu-devel.
ICU = {
    'textproc/icu/Makefile': f'''
        DISTNAME=	icu4c-78.3-src
        PKGNAME=	${{DISTNAME:S/4c//:S/-src//}}
        .if defined(EMBERBSD_ICU_DEVEL)
        PKGNAME=	icu-devel-78.3
        .endif
        {CROSS}
        PKGREVISION= 4
        .endif
        ''',
    'textproc/icu-devel/Makefile': '''
        EMBERBSD_ICU_DEVEL= yes
        .include "../../textproc/icu/Makefile"
        .if ${USE_CROSS_COMPILE:Uno:tl} != "yes" || ${OPSYS} != "NetBSD"
        PKG_FAIL_REASON+= "cross only"
        .endif
        ''',
}


def run(files):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / 'pkgsrc'
        for name, text in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(textwrap.dedent(text).lstrip())
        result = subprocess.run([sys.executable, str(SCRIPT), str(root)],
                                capture_output=True, text=True)
        return result.returncode, result.stdout.replace(str(root) + '/', '')


def with_bl3(pin, extra=None):
    files = dict(ICU)
    files['textproc/icu-devel/buildlink3.mk'] = (
        'BUILDLINK_API_DEPENDS.icu-devel+= %s\n' % pin)
    files.update(extra or {})
    return files


class CrossRevisionTest(unittest.TestCase):
    def test_exact_pin_on_conditional_revision(self):
        # The next2 pass: icu-devel-78.3nb4 was built and the exact pin
        # still named nb3, so every icu-devel consumer rebuilt it in place.
        status, out = run(with_bl3('icu-devel-78.3nb3'))
        self.assertEqual(status, 1)
        self.assertIn('exact pattern icu-devel-78.3nb3 on textproc/icu-devel', out)
        status, out = run(with_bl3('icu-devel-78.3nb4'))
        self.assertEqual(status, 1, 'an exact pin breaks at the next bump')

    def test_minimum_pin_against_cross_revision(self):
        self.assertEqual(run(with_bl3('icu-devel>=78.3nb4'))[0], 0)
        status, out = run(with_bl3('icu-devel>=78.3nb5'))
        self.assertEqual(status, 1)
        self.assertIn('needs nb5 but the cross build of textproc/icu-devel '
                      'has PKGREVISION 4', out)

    def test_unconditional_pattern_checks_each_build(self):
        consumer = {'misc/consumer/Makefile': 'DEPENDS+= icu>=78.3nb4:../../textproc/icu\n'}
        status, out = run(with_bl3('icu-devel>=78.3nb4', consumer))
        self.assertEqual(status, 1)
        self.assertIn('the native build of textproc/icu has PKGREVISION 0', out)
        self.assertNotIn('cross build of textproc/icu ', out)

    def test_tool_depends_is_native(self):
        tool = {'misc/consumer/Makefile': f'''
            {CROSS}
            TOOL_DEPENDS+= icu>=78.3nb1:../../textproc/icu
            BUILD_DEPENDS+= icu>=78.3nb4:../../textproc/icu
            .endif
            '''}
        status, out = run(with_bl3('icu-devel>=78.3nb4', tool))
        self.assertEqual(status, 1)
        self.assertEqual(out.count('needs'), 1, out)
        self.assertIn('icu>=78.3nb1 needs nb1 but the native build', out)

    def test_later_assignment_wins(self):
        files = {
            'x11/qt/Makefile': f'''
                PKGNAME= qt-6.12.0
                PKGREVISION= 13
                {CROSS}
                PKGREVISION= 6
                .endif
                ''',
            'x11/qt/buildlink3.mk': f'''
                {CROSS}
                BUILDLINK_API_DEPENDS.qt+= qt>=6.12.0nb8
                .else
                BUILDLINK_API_DEPENDS.qt+= qt>=6.12.0nb13
                .endif
                ''',
        }
        status, out = run(files)
        self.assertEqual(status, 1)
        self.assertIn('qt>=6.12.0nb8 needs nb8 but the cross build of x11/qt '
                      'has PKGREVISION 6', out)
        self.assertNotIn('nb13 needs', out)

    def test_other_version_is_left_alone(self):
        files = {
            'textproc/enchant2/Makefile': 'DISTNAME= enchant-2.8.21\n'
                                          'PKGNAME= ${DISTNAME:S/enchant/enchant2/}\n'
                                          'PKGREVISION= 1\n',
            'textproc/enchant2/buildlink3.mk':
                'BUILDLINK_ABI_DEPENDS.enchant2+= enchant2>=2.8.19nb2\n',
        }
        self.assertEqual(run(files), (0, ''))
        files['textproc/enchant2/buildlink3.mk'] = \
            'BUILDLINK_ABI_DEPENDS.enchant2+= enchant2>=2.8.21nb2\n'
        self.assertEqual(run(files)[0], 1)

    def test_revision_from_shared_makefile(self):
        # devel/zlib takes its revision from Makefile.common.
        files = {
            'devel/zlib/Makefile.common': 'ZLIB_VERSION= 1.3.2\nZLIB_PATCH_REVISION= 3\n',
            'devel/zlib/Makefile': '.include "../../devel/zlib/Makefile.common"\n'
                                   'DISTNAME= zlib-${ZLIB_VERSION}\n'
                                   'PKGREVISION= ${ZLIB_PATCH_REVISION}\n',
            'devel/zlib/buildlink3.mk': 'BUILDLINK_API_DEPENDS.zlib+= zlib>=1.3.2nb3\n',
        }
        self.assertEqual(run(files), (0, ''))
        files['devel/zlib/buildlink3.mk'] = 'BUILDLINK_API_DEPENDS.zlib+= zlib>=1.3.2nb4\n'
        self.assertEqual(run(files)[0], 1)

    def test_wrong_tree_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            # The parent of a pkgsrc tree, as an export stage gives it.
            package = stage / 'pkgsrc' / 'devel' / 'zlib'
            package.mkdir(parents=True)
            (package / 'Makefile').write_text('DISTNAME= zlib-1.3.2\n')
            (package.parent / 'Makefile').write_text(
                'SUBDIR+= zlib\n.include "../mk/misc/category.mk"\n')
            for path in (stage / 'missing', stage, package / 'Makefile'):
                result = subprocess.run([sys.executable, str(SCRIPT), str(path)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, path)
                self.assertIn(str(path), result.stderr)
            result = subprocess.run([sys.executable, str(SCRIPT), str(stage / 'pkgsrc')],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bookkeeping_bump(self):
        base = {
            'devel/libfoo/Makefile': 'DISTNAME= libfoo-1.0\nPKGREVISION= 1\n'
                                     '# The library.\n',
            'devel/libfoo/buildlink3.mk': 'BUILDLINK_API_DEPENDS.libfoo+= libfoo>=1.0\n'
                                          'BUILDLINK_ABI_DEPENDS.libfoo+= libfoo>=1.0\n',
            'devel/libfoo/distinfo': 'SHA1 (libfoo-1.0.tar.gz) = 1\n',
            'devel/libfoo/README.md': 'notes\n',
            'x11/libbar/Makefile': 'DISTNAME= libbar-2.0\n.include "../../devel/libfoo/buildlink3.mk"\n',
            'x11/libbar/buildlink3.mk': '.include "../../devel/libfoo/buildlink3.mk"\n',
            'x11/app/Makefile': 'DISTNAME= app-3.0\nPKGREVISION= 4\n.include "../../x11/libbar/buildlink3.mk"\n',
            'x11/other/Makefile': 'DISTNAME= other-1.0\n',
        }

        def since(changes, initial=base):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / 'pkgsrc'
                def write(files):
                    for name, text in files.items():
                        path = root / name
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text(text)
                write(initial)
                git = ['git', '-C', tmp, '-c', 'user.name=t', '-c', 'user.email=t@t']
                subprocess.run(git + ['init', '-q'], check=True)
                # The fixture contains .mk files a developer may ignore globally.
                subprocess.run(git + ['add', '-f', '--', 'pkgsrc'], check=True)
                subprocess.run(git + ['commit', '-q', '-m', 'base'], check=True)
                write(changes)
                # Make equal-length edits visible even on coarse-mtime file systems.
                for name in changes:
                    os.utime(root / name, (1000000000, 1000000000))
                result = subprocess.run([sys.executable, str(SCRIPT), str(root), '--base', 'HEAD'],
                                        capture_output=True, text=True)
                return result.returncode, result.stdout

        rev = 'DISTNAME= libfoo-1.0\nPKGREVISION= 2\n# The library.\n'
        status, out = since({'devel/libfoo/Makefile': rev})
        self.assertEqual(status, 1, out)
        self.assertIn('devel/libfoo/Makefile: PKGREVISION 2 is a bookkeeping bump', out)
        # A conditional revision is still only a revision.
        self.assertEqual(since({'devel/libfoo/Makefile': rev + '.if ${OPSYS} == "NetBSD"\nPKGREVISION= 3\n.endif\n'})[0], 1)
        # A comment, documentation or a test is not a package change.
        self.assertEqual(since({'devel/libfoo/Makefile': rev + '# More.\n', 'devel/libfoo/README.md': 'more\n',
                                'devel/libfoo/tests/t.sh': 'true\n'})[0], 1)
        # A patch, a distinfo or a statement change is.
        self.assertEqual(since({'devel/libfoo/Makefile': rev, 'devel/libfoo/patches/patch-a': 'x\n'}), (0, ''))
        self.assertEqual(since({'devel/libfoo/Makefile': rev, 'devel/libfoo/distinfo': 'SHA1 (x) = 2\n'}), (0, ''))
        self.assertEqual(since({'devel/libfoo/Makefile': rev + 'CONFIGURE_ARGS+= --x\n'}), (0, ''))
        # A lower or removed revision (a version update) is not a bump.
        self.assertEqual(since({'devel/libfoo/Makefile': 'DISTNAME= libfoo-1.1\n'}), (0, ''))
        # One catalog supplies the crate inputs for several applications.
        shared = 'x11/common/catalog.mk'
        editor = 'DISTNAME= editor-1.0\n.include "../../x11/common/suite.mk"\n'
        suite = {'x11/editor/Makefile': editor,
                 'x11/common/suite.mk': '.include "catalog.mk"\n',
                 shared: 'CARGO_CRATE_DEPENDS+= image-1.0\n'}
        revision = {'x11/editor/Makefile': editor + 'PKGREVISION= 1\n'}
        self.assertEqual(since({**revision, shared: 'CARGO_CRATE_DEPENDS+= image-1.1\n'}, suite), (0, ''))
        for other in ('# More text\n', 'PKGREVISION= 1\n'):
            self.assertEqual(since({**revision, shared: suite[shared] + other}, suite)[0], 1)
        self.assertEqual(since({**revision, 'x11/other/catalog.mk': 'CARGO_CRATE_DEPENDS+= image-1.1\n'}, suite)[0], 1)
        # A native tool can compile the library's sources with its patches.
        tool = 'DISTNAME= tool-1.0\nPATCHDIR= ${.CURDIR}/../libfoo/patches\n'
        generator = {'devel/tool/Makefile': tool}
        bump = {'devel/tool/Makefile': tool + 'PKGREVISION= 1\n'}
        for path, expected in (('devel/libfoo/patches/patch-api.c', 0),
                               ('devel/other/patches/patch-api.c', 1),
                               ('devel/libfoo/patches/README', 1)):
            self.assertEqual(since({**bump, path: 'new input\n'}, generator)[0], expected, path)
        # A consumer bump needs a raised BUILDLINK_ABI_DEPENDS of a provider
        # that it includes, directly or through another buildlink3.mk.
        app = 'DISTNAME= app-3.0\nPKGREVISION= 5\n.include "../../x11/libbar/buildlink3.mk"\n'
        self.assertEqual(since({'x11/app/Makefile': app})[0], 1)
        abi = {'devel/libfoo/buildlink3.mk': 'BUILDLINK_API_DEPENDS.libfoo+= libfoo>=1.0\n'
                                             'BUILDLINK_ABI_DEPENDS.libfoo+= libfoo>=1.1\n',
               'devel/libfoo/Makefile': 'DISTNAME= libfoo-1.1\n'}
        self.assertEqual(since({**abi, 'x11/app/Makefile': app}), (0, ''))
        # Electron selects its buildlinks in a separate recipe fragment.
        split = 'DISTNAME= app-3.0\nPKGREVISION= 4\n.include "runtime-dependencies.mk"\n'
        fragments = {
            **base, 'x11/app/Makefile': split,
            'x11/app/runtime-dependencies.mk': '.include "./common.mk"\n',
            'x11/app/common.mk': '.include "runtime-dependencies.mk"\n'
                                 '.include "../../x11/libbar/buildlink3.mk"\n',
        }
        bump = {'x11/app/Makefile': split.replace('= 4', '= 5')}
        self.assertEqual(since({**abi, **bump}, fragments), (0, ''))
        self.assertEqual(since(bump, fragments)[0], 1)
        unrelated = {**fragments, 'x11/app/common.mk': '.include "../../mk/bsd.pkg.mk"\n',
                     'mk/bsd.pkg.mk': '.include "../devel/libfoo/buildlink3.mk"\n'}
        self.assertEqual(since({**abi, **bump}, unrelated)[0], 1)
        provider = 'devel/libfoo/buildlink3.mk'
        api = 'BUILDLINK_API_DEPENDS.libfoo+= libfoo>=1.0\n'
        floor = 'BUILDLINK_ABI_DEPENDS.libfoo+= libfoo>='
        for label, contents in (
            ('lower floor', api + floor + '0.9\n'),
            ('trailing comment', api + floor + '1.0 # Same ABI floor.\n'),
            ('removed floor', api),
            ('equivalent version', api + floor + '1.0.0\n'),
        ):
            with self.subTest(label=label):
                status, out = since({provider: contents, 'x11/app/Makefile': app})
                self.assertEqual(status, 1, out)
                self.assertIn('x11/app/Makefile: PKGREVISION 5 is a bookkeeping bump', out)
        with self.subTest(label='raised nb floor of a transitive provider'):
            self.assertEqual(since({
                provider: api + floor + '1.0nb1\n',
                'x11/app/Makefile': app,
            }), (0, ''))
        setting = 'BUILDLINK_ABI_DEPENDS.libfoo'
        low = setting + '= libfoo>=1.0\n'
        high = setting + '= libfoo>=2.0\n'
        mask = '.if defined(TOOLS)\n' + low + '.else\n' + low + '.endif\n'
        variable = setting + '+= libfoo>=${FLOOR}\n'
        for label, old, new, expected in (
                ('conditional raise', '.if defined(X)\n' + low + '.endif\n',
                 '.if defined(X)\n' + high + '.endif\n', 0),
                ('narrower condition', '.if defined(X) || defined(Y)\n' + high + '.endif\n',
                 '.if defined(X)\n' + low + '.endif\n', 1),
                ('overridden assignment', low + low, high + low, 1),
                ('overridden in both branches', low + mask, high + mask, 1),
                ('removed overriding branches', low + mask.replace('1.0', '3.0'), high, 1),
                ('higher than both removed branches', low + mask, high, 0),
                ('strongest appended bound', high, high + setting + '+= libfoo>=1.0\n', 1),
                ('referenced literal', 'FLOOR=1.0\n' + variable, 'FLOOR=2.0\n' + variable, 0),
                ('unresolved old bound', variable, low, 1),
                ('prerelease to release', floor + '2.0rc1\n', floor + '2.0\n', 0),
                ('same external package prefix', setting + '+= ${PYPKGPREFIX}-foo>=1.0nb1\n',
                 setting + '+= ${PYPKGPREFIX}-foo>=1.0nb2\n', 0),
                ('different external package prefix', setting + '+= ${OLD}-foo>=2.0\n',
                 setting + '+= ${NEW}-foo>=1.0\n', 1),
        ):
            with self.subTest(label=label):
                status, out = since({provider: api + new, 'x11/app/Makefile': app},
                                    {**base, provider: api + old})
                self.assertEqual(status, expected, out)
        version = 'devel/libfoo-floor/Makefile.version'
        for include, immediate in (
            ('../../devel/libfoo/Makefile.version', 'devel/libfoo/Makefile.version'),
            ('emberbsd-version.mk', 'devel/libfoo/emberbsd-version.mk'),
        ):
            initial = {
                **base,
                provider: f'.include "{include}"\n' + api + variable,
                immediate: '.include "../../devel/libfoo-floor/Makefile.version"\n',
                version: 'FLOOR=1.0\n',
            }
            for label, contents, expected in (
                ('raised', 'FLOOR=1.1\n', 0),
                ('lowered', 'FLOOR=0.9\n', 1),
                ('comment only', 'FLOOR=1.0 # Same floor.\n', 1),
            ):
                with self.subTest(include=include, label=label):
                    status, out = since({version: contents, 'x11/app/Makefile': app}, initial)
                    self.assertEqual(status, expected, out)
                    if expected:
                        self.assertIn('x11/app/Makefile: PKGREVISION 5 is a bookkeeping bump', out)
        config = 'CONFIGURE_ARGS+= --verbose'
        self.assertEqual(since({'x11/app/Makefile': app + config + ' # documented\n'}, {
            **base, 'x11/app/Makefile': base['x11/app/Makefile'] + config + '\n',
        })[0], 1)
        status, out = since({**abi, 'x11/other/Makefile': 'DISTNAME= other-1.0\nPKGREVISION= 1\n'})
        self.assertEqual(status, 1, out)
        self.assertIn('x11/other/Makefile', out)

    def test_base_marker(self):
        makefile = 'DISTNAME= libfoo-1.0\nPKGREVISION=\t1\n'
        def since(new, initial=makefile):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'pkgsrc/devel/libfoo/Makefile'
                path.parent.mkdir(parents=True)
                path.write_text(initial)
                git = ['git', '-C', tmp, '-c', 'user.name=t', '-c', 'user.email=t@t']
                subprocess.run(git + ['init', '-q'], check=True)
                subprocess.run(git + ['add', '-f', '--', 'pkgsrc'], check=True)
                subprocess.run(git + ['commit', '-q', '-m', 'base'], check=True)
                path.write_text(new)
                os.utime(path, (1000000000, 1000000000))
                result = subprocess.run([sys.executable, str(SCRIPT), str(path.parents[2]), '--base', 'HEAD'],
                                        capture_output=True, text=True)
                return result.returncode, result.stdout

        head = 'DISTNAME= libfoo-1.0\n'
        marked = head + 'PKGREVISION=\t2 # base: EmberBSD 11.2\n'
        self.assertEqual(since(marked), (0, ''))
        # A new revision line and a conditional one are accepted the same way.
        self.assertEqual(since(marked, initial=head), (0, ''))
        conditional = head + '.if ${MACHINE_ARCH} == "x86_64"\nPKGREVISION=\t2 # base: EmberBSD 11.2\n.endif\n'
        self.assertEqual(since(conditional, initial=head), (0, ''))
        for label, new in (
                ('no marker', head + 'PKGREVISION=\t2\n'),
                ('marker on another line', head + '# base: EmberBSD 11.2\nPKGREVISION=\t2\n'),
                ('no release', head + 'PKGREVISION=\t2 # base: EmberBSD\n'),
                ('other system', head + 'PKGREVISION=\t2 # base: NetBSD 11.2\n'),
                ('other case', head + 'PKGREVISION=\t2 # Base: EmberBSD 11.2\n'),
                ('extra words', head + 'PKGREVISION=\t2 # base: EmberBSD 11.2 rebuild\n'),
                ('no space', head + 'PKGREVISION=\t2# base: EmberBSD 11.2\n'),
                ('conditional assignment', head + 'PKGREVISION?=\t2 # base: EmberBSD 11.2\n'),
                ('second unmarked bump', marked + '.if ${OPSYS} == "NetBSD"\nPKGREVISION=\t3\n.endif\n'),
        ):
            with self.subTest(label=label):
                status, out = since(new)
                self.assertEqual(status, 1, out)
                self.assertIn('is a bookkeeping bump', out)
        # A marker on an unchanged revision does not cover another bump.
        status, out = since(head + 'PKGREVISION=\t1 # base: EmberBSD 11.2\nPKGREVISION=\t2\n')
        self.assertEqual(status, 1, out)

    def test_ports_tree(self):
        tree = SCRIPTS.parent / 'pkgsrc'
        result = subprocess.run([sys.executable, str(SCRIPT), str(tree)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
