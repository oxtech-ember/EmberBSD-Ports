#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Exercise Cargo wrappers with the real SDK link launcher and observed tool fixtures.

This Darwin process test does not compile Rust/C/C++ or qualify target tools.
Each link holds one host link slot only for its own short fixture command.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

HELPER = Path(__file__).resolve().parents[1] / 'cargo-config.py'
spec = importlib.util.spec_from_file_location('cargo_config', HELPER)
module = importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('sdk-source','shell','work'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    if sys.platform!='darwin':parser.error('the shared link launcher currently supports Darwin')
    if not all(p.is_absolute() for p in vars(args).values()) or args.work.exists():
        parser.error('select absolute inputs and a new work directory')
    script=args.sdk_source/'scripts/link-launcher.py'
    if not script.is_file():parser.error('selected SDK has no link launcher')
    args.work.mkdir(parents=True)
    rustc=args.work/'rustc'
    rustc.write_text('#!'+sys.executable+'\nprint("host: aarch64-apple-darwin")\n');rustc.chmod(0o755)
    driver=args.work/'driver.py'
    # The driver reports whether it runs inside a held link slot.
    driver.write_text('''import os,sys
if '--status' in sys.argv:
    raise SystemExit(29)
print(('compile' if '-c' in sys.argv else 'link')+(' in slot' if os.environ.get('EMBERBSD_LINK_SLOT') else ' without slot'))
''')
    vendor=args.work/'vendor';vendor.mkdir()
    prefix=shlex.join([sys.executable,'-B',str(script),'--'])
    environment={k:v for k,v in os.environ.items() if k!='EMBERBSD_LINK_SLOT'}
    results=[]
    for name,selected in (('launcher',prefix),('missing-launcher-control','')):
        root=args.work/name;root.mkdir()
        command=shlex.join([sys.executable,str(driver)])
        config=root/'config.toml'
        module.configure(config=config,vendor=vendor,output=root/'out',rustc=rustc,
                         shell=args.shell,tool_path=str(Path(sys.executable).parent),mode='cross',
                         target='x86_64-unknown-netbsd',host_cc=command,host_cxx=command,
                         host_ar=command,target_cc=command,target_cxx=command,target_ar=command,
                         host_linker_launcher=selected,target_linker_launcher=selected)
        def run(tool,*extra):
            return subprocess.run([str(root/'cargo-tools'/tool),*extra],capture_output=True,text=True,
                                  timeout=30,env=environment)
        link='link in slot' if selected else 'link without slot'
        result=dict(case=name)
        for tool in ('host-linker','target-linker'):
            done=run(tool)
            assert done.returncode==0 and done.stdout.strip()==link,(tool,done.stdout,done.stderr)
            result[tool]=done.stdout.strip()
        # C compilation never goes through the linker launcher.
        cc=run('host-cc','-c')
        assert cc.returncode==0 and cc.stdout.strip()=='compile without slot',(cc.stdout,cc.stderr)
        failure=run('host-linker','--status')
        assert failure.returncode==29,(failure.stdout,failure.stderr)
        result['linker_failure']=failure.returncode
        (root/'output.log').write_text(json.dumps(result)+'\n')
        results.append(result)
    (args.work/'result.json').write_text(json.dumps(results,indent=2)+'\n')
    print('Host and target Cargo links hold a link slot, CC does not, failure status passes, and the missing-launcher control links directly.')


if __name__=='__main__':main()
