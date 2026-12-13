#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check shared build path normalization used by both graph producers."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cross_build_paths import (BUILD_PATH_TOKENS, MAKECONF_DIR_TOKEN,
                               add_makeconf_directory_roots,
                               normalize_makefile, normalize_path,
                               normalize_search_path)

roots = {'/checkout': '@PKGSRC@', '/checkout/config': MAKECONF_DIR_TOKEN,
         '/opt/emberbsd': '@SDK@'}
assert normalize_path('/checkout/config/native-tools.mk', roots) == \
    '@MAKECONF_DIR@/native-tools.mk'
assert normalize_path('/checkout/package.mk', roots) == '@PKGSRC@/package.mk'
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
print('PASS: shared path roots use longest match and retain selected paths only')
