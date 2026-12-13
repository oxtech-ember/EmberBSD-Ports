#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check native profile inputs and cross-checkout build digests."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PORTS = Path(__file__).resolve().parents[2]
INPUTS = PORTS / 'scripts/cross-bulk-inputs.py'
NAMES = '.CURDIR .MAKE.MAKEFILES PKGNAME PKGPATH MAKECONF'


def checked(argv, **kwargs):
    result = subprocess.run(argv, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, **kwargs)
    if result.returncode:
        raise SystemExit(result.stderr)
    return result.stdout


def make_checkout(root, name):
    checkout = root / name
    profile = checkout / 'profiles/common-build-tools'
    cross = profile / 'cross'
    cross.mkdir(parents=True)
    shutil.copy2(PORTS / 'profiles/common-build-tools/mk.conf', profile / 'mk.conf')
    shutil.copy2(PORTS / 'profiles/common-build-tools/cross/mk.conf', cross / 'mk.conf')
    for directory in (profile, cross):
        shutil.copy2(PORTS / 'pkgsrc/defaults.mk.conf',
                     directory / 'EMBERBSD-DEFAULTS-MK.CONF')
        shutil.copy2(PORTS / 'pkgsrc/versions.mk',
                     directory / 'EMBERBSD-VERSIONS.MK')
    shutil.copy2(PORTS / 'profiles/common-build-tools/cross/native-tools.mk',
                 cross / 'native-tools.mk')
    pkgsrc = checkout / 'pkgsrc'
    package = pkgsrc / 'devel/profile-fixture'
    package.mkdir(parents=True)
    # Supply the generated host selection locally. This test exercises make
    # inputs without provisioning a second native prefix.
    (package / 'native.mk').write_text('TOOLS_PLATFORM.pkg-config=/opt/emberbsd/bin/pkg-config\n')
    makeconf = cross / 'mk.conf'
    (package / 'Makefile').write_text(
        'BSD_PKG_MK=yes\nOPSYS=Fixture\nOS_VERSION=1\nMACHINE_ARCH=fixture\n'
        'LOCALBASE=/opt/emberbsd\nPREFIX=/opt/emberbsd\n'
        'EMBERBSD_HOST_PREFIX=/opt/emberbsd\n'
        'EMBERBSD_HOST_COMPILER_FAMILY=clang\n'
        'EMBERBSD_SDK_SOURCE=/sdk/source\n'
        'EMBERBSD_NATIVE_TOOLSET_MAKECONF=${.CURDIR}/native.mk\n'
        'EMBERBSD_NATIVE_TOOLSET_VERIFIED=${_EMBER_NATIVE_TOOLSET_KEY}\n'
        f'MAKECONF={makeconf}\nUSE_CROSS_COMPILE=no\n'
        f'.include "{makeconf}"\n'
        'PKGNAME=profile-fixture-1.0\nPKGPATH=devel/profile-fixture\n')
    return checkout, pkgsrc, package


def metadata(bmake, package):
    return checked([str(bmake), '-C', str(package), '-V', '.CURDIR',
                    '-V', '.MAKE.MAKEFILES', '-V', 'PKGNAME', '-V', 'PKGPATH',
                    '-V', 'MAKECONF'])


def digest(pkgsrc, values):
    return checked([sys.executable, '-B', str(INPUTS), '--pkgsrc', str(pkgsrc),
                    '--wrkdir', '', '--names', NAMES], input=values).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bmake', help='SDK bmake path or command name')
    parser.add_argument('work_parent', type=Path)
    args = parser.parse_args()
    selected_bmake = shutil.which(args.bmake) or args.bmake
    bmake = Path(selected_bmake).resolve(strict=True)
    parent = args.work_parent.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix='native-profile-', dir=parent) as temp:
        scratch = Path(temp)
        records = {}
        for name in ('checkout-one', 'checkout-two'):
            checkout, pkgsrc, package = make_checkout(scratch, name)
            values = metadata(bmake, package)
            if name == 'checkout-one':
                paths = values.split()
                required = (
                    '/profiles/common-build-tools/cross/../mk.conf',
                    '/profiles/common-build-tools/cross/../cross/native-tools.mk',
                    '/profiles/common-build-tools/cross/../EMBERBSD-DEFAULTS-MK.CONF',
                    '/profiles/common-build-tools/cross/../EMBERBSD-VERSIONS.MK',
                )
                for suffix in required:
                    if not any(suffix in path for path in paths):
                        raise SystemExit('native profile omitted ' + suffix)
            records[name] = digest(pkgsrc, values)
            if name == 'checkout-one':
                parent_mkconf = checkout / 'profiles/common-build-tools/mk.conf'
                parent_mkconf.write_text(
                    parent_mkconf.read_text() + '\nEMBERBSD_PROFILE_DIGEST_FIXTURE=yes\n')
                if digest(pkgsrc, metadata(bmake, package)) == records[name]:
                    raise SystemExit('a parent profile change did not alter the digest')
        if records['checkout-one'] != records['checkout-two']:
            raise SystemExit('native profile digests differ across checkout roots')
    print('PASS: native profile inputs and checkout-stable digest')


if __name__ == '__main__':
    main()
