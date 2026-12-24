#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Exercise Rollup source and metadata in real pkgsrc."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('pkgsrc','bmake','makeconf','shell','distdir'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--native-sdk', action='store_true',
        help='use the installed native SDK makeconf instead of the Darwin bootstrap producer')
    args=parser.parse_args()
    view = args.pkgsrc.resolve()
    with tempfile.TemporaryDirectory(prefix='rollup-pkgsrc-') as temporary:
        root = Path(temporary).resolve()
        base=[str(args.bmake),'-m',str(args.bmake.parent.parent/'share/mk'),'SHELL='+str(args.shell),
              'MAKECONF='+str(args.makeconf),'DISTDIR='+str(args.distdir),
              'WRKOBJDIR='+str(root/'objects')]
        if not args.native_sdk:
            base.append('EMBERBSD_DARWIN_BOOTSTRAP=yes')
        count=0
        def run(package,*extra,native=True,success=True):
            nonlocal count
            command=base if native else [word for word in base if not word.startswith('EMBERBSD_DARWIN_BOOTSTRAP=')]
            env=os.environ.copy()
            if not native or args.native_sdk:env.pop('EMBERBSD_DARWIN_BOOTSTRAP',None)
            result=subprocess.run([*command,*extra],cwd=view/'devel'/package,text=True,capture_output=True,env=env)
            assert (result.returncode==0)==success,(package,extra,result.stdout,result.stderr)
            count+=1
            return result.stdout.strip()
        run('rollup','fetch','checksum')
        # A blanket patch set can require crates outside the locked vendor tree.
        selection = run('rollup', '-V', '${EMBER_CARGO_PATCH_SET:Uno:tl}:${EMBER_CARGO_PATCH_CRATES:U}')
        assert selection != 'yes:', selection
        tools=run('rollup','-V','${TOOL_DEPENDS}');build=run('rollup','-V','${BUILD_DEPENDS}')
        runtime=run('rollup','-V','${DEPENDS}')
        assert 'rust-bin>=' in tools and 'python315' in tools,tools
        assert 'rust-bin' not in build,build
        assert 'mimalloc>=3.7.2' in runtime,runtime
        assert run('rollup','-V','${MIMALLOC_EMBED_LIBRARY}') == 'mimalloc-embed'
        assert 'nodejs>=26.12.1' in runtime and 'node-types-estree' not in runtime,runtime
        native_target=run('rollup','-V','${EMBER_CARGO_TARGET}');native_base=run('rollup','-V','${ROLLUP_NAPI_BASE}')
        assert native_target in ('aarch64-apple-darwin','x86_64-apple-darwin'),native_target
        assert native_base in ('darwin-arm64','darwin-x64'),native_base
        # A native bootstrap profile is not a cross profile. Use a metadata-only
        # cross fixture to check the declared package defaults without compiling.
        cross_config=root/'cross-fixture.mk.conf'
        cross_config.write_text('LOCALBASE='+str(args.bmake.parent.parent)+'\nPYTHON_VERSION_DEFAULT=315\nPKGSRC_COMPILER=clang\n')
        cross=['MAKECONF='+str(cross_config),'USE_CROSS_COMPILE=yes','CROSS_OPSYS=NetBSD','CROSS_OS_VERSION=11.2',
               'CROSS_OPSYS_VERSION=110200','CROSS_LOWER_OPSYS=netbsd','CROSS_LOWER_OPSYS_VERSUFFIX=',
               'CROSS_LOWER_VARIANT_VERSION=','CROSS_LOWER_VENDOR=','CROSS_LOWER_OS_VARIANT=','CROSS_OBJECT_FMT=ELF']
        for arch,rust,node in (('aarch64','aarch64-unknown-netbsd','netbsd-arm64'),('x86_64','x86_64-unknown-netbsd','netbsd-x64')):
            output=run('rollup',*cross,'CROSS_MACHINE_ARCH='+arch,'-V','${EMBER_CARGO_TARGET}','-V','${ROLLUP_NAPI_BASE}',native=False)
            assert output.splitlines()==[rust,node],output
            required=run('rollup',*cross,'CROSS_MACHINE_ARCH='+arch,'-V','${MIMALLOC_EMBED_LIBRARY}','-V','${MIMALLOC_REQUIRE_DYNAMIC_TLS}','-V','${MIMALLOC_REQUIRE_GENERIC_ARCH:Uno}',native=False)
            assert required.splitlines()==['mimalloc-embed','yes','yes' if arch=='aarch64' else 'no'],required
        # Darwin's distinct embedding library works alongside the ordinary override.
        run('rollup','PKG_BUILD_OPTIONS.mimalloc=malloc-override','ember-mimalloc-consumer-options')
        # The embedding library can coexist with the default allocator.
        # AArch64 still needs generic code and dynamic TLS.
        run('rollup',*cross,'CROSS_MACHINE_ARCH=aarch64','PKG_BUILD_OPTIONS.mimalloc=malloc-override',
            'ember-mimalloc-consumer-options',native=False,success=False)
        print(json.dumps({'pkgsrc_checks': count, 'scope': 'source checksums and package metadata'}))


if __name__=='__main__':
    main()
