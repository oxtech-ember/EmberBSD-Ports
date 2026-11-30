#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Run the SDK's normal package update acceptance for one native replacement."""

import argparse
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk-source', required=True)
    parser.add_argument('--host-prefix', required=True)
    parser.add_argument('--prefix', required=True, help='native package prefix')
    parser.add_argument('--pkgdb', required=True)
    parser.add_argument('--old-package', required=True)
    parser.add_argument('--new-package', required=True)
    parser.add_argument('--archive', required=True)
    args = parser.parse_args()

    sdk_source = Path(args.sdk_source)
    host_prefix = Path(args.host_prefix)
    prefix = Path(args.prefix)
    pkgdb = Path(args.pkgdb)
    archive = Path(args.archive)
    if (not sdk_source.is_absolute() or not host_prefix.is_absolute() or
            not prefix.is_absolute() or not pkgdb.is_absolute() or not archive.is_absolute()):
        parser.error('SDK source, host prefix, package prefix, pkgdb and archive must be absolute')
    sys.path.insert(0, str(sdk_source / 'src'))
    from emberbsd_sdk.errors import SDKError
    from emberbsd_sdk.package_install import PackageInstaller
    from emberbsd_sdk.release_signing import ReleaseCrypto
    from emberbsd_sdk.host_prefix import load_host_prefix

    selected = load_host_prefix(host_prefix, required_roles={'openssl', 'pkg_admin', 'pkg_info'})
    crypto = ReleaseCrypto(selected)
    trust = sdk_source / 'trust/emberbsd-release-root.pem'
    installer = PackageInstaller(crypto, trust)
    config = {
        'install_mode': 'native',
        'prefix': str(prefix),
        'pkgdb': str(pkgdb),
        'host': {'os': selected.host['os'], 'arch': selected.host['cpu']},
    }
    try:
        package = dict(pkgname=args.new_package, replaces=[args.old_package],
                       artifact={'id': 'replacement'}, action='download')
        installer.check_updates([package], {'replacement': archive}, config)
        print('PASS: SDK package update check accepts the native replacement')
        return 0
    except (SDKError, OSError, ValueError, RuntimeError) as error:
        print('FAIL: SDK package update check refused replacement: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, ImportError, RuntimeError) as error:
        sys.exit('cross-bulk native replacement check: ' + str(error))
