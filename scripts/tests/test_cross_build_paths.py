#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check shared build path normalization used by both graph producers."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cross_build_paths import (BUILD_PATH_TOKENS, MAKECONF_DIR_TOKEN,
                               MAKECONF_PROFILE_TOKEN,
                               add_makeconf_directory_roots,
                               normalize_makefile, normalize_path,
                               normalize_search_path)

roots = {'/checkout': '@PKGSRC@', '/checkout/config': MAKECONF_DIR_TOKEN,
         '/opt/emberbsd': '@SDK@'}
assert normalize_path('/checkout/config/native-tools.mk', roots) == \
    '@MAKECONF_DIR@/native-tools.mk'
assert normalize_path('/checkout/package.mk', roots) == '@PKGSRC@/package.mk'
for flag in ('-isysroot', '-iquote', '-idirafter', '-include'):
    assert normalize_path(flag + '/opt/emberbsd/include', roots) == \
        flag + '@SDK@/include'
assert normalize_search_path('/opt/emberbsd/bin:/opt/homebrew/bin:/usr/bin', roots,
                              ambient=('/opt/homebrew/bin', '/usr/bin')) == \
    '@SDK@/bin'
assert normalize_search_path('/opt/homebrew/bin:/usr/bin', roots,
                              ambient=('/opt/homebrew/bin', '/usr/bin')) == ''
assert normalize_search_path('/sdk/selected/bin:/usr/bin:/opt/homebrew/bin', roots,
                              ambient=('/usr/bin', '/opt/homebrew/bin')) == '/sdk/selected/bin'
assert normalize_search_path('/work/cat/pkg/bin:/opt/emberbsd/bin:/usr/bin', roots,
                              exclude_roots=('/work',), ambient=('/usr/bin',)) == '@SDK@/bin'
assert normalize_makefile('WRKOBJDIR=/build/objects\nCFLAGS=-I/opt/emberbsd/include\n',
                          roots, relocatable_variables=BUILD_PATH_TOKENS) == [
    'WRKOBJDIR=@WRKOBJDIR@', 'CFLAGS=-I@SDK@/include']
assert {'MAKECONF', 'EMBERBSD_CROSS_TOOLS', 'EMBERBSD_CROSS_SYSROOT'} <= set(BUILD_PATH_TOKENS)
specific = {'/selected/config': '@HOST_PREFIX@'}
add_makeconf_directory_roots('/selected/config/mk.conf', specific)
assert specific['/selected/config'] == '@HOST_PREFIX@'
assert '/selected/config/native-tools.mk' not in specific
checkout = Path(__file__).resolve().parents[2]
profile_makeconf = checkout / 'profiles/common-build-tools/cross/mk.conf'
profile_roots = {}
add_makeconf_directory_roots(str(profile_makeconf), profile_roots)
assert normalize_path(str(profile_makeconf.parent / 'native-tools.mk'), profile_roots) == \
    '@MAKECONF_DIR@/native-tools.mk'
assert normalize_path(str(profile_makeconf.parent.parent / 'mk.conf'), profile_roots) == \
    '@MAKECONF_PROFILE@/mk.conf'
assert profile_roots[str(profile_makeconf.parent.parent)] == MAKECONF_PROFILE_TOKEN
unrelated = {}
add_makeconf_directory_roots('/usr/cross/mk.conf', unrelated)
assert '/usr' not in unrelated
assert normalize_path('/usr/mk.conf', unrelated) == '/usr/mk.conf'
print('PASS: shared path roots use longest match and retain selected paths only')
