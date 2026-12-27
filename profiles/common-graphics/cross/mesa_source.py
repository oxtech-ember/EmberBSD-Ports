# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Read release data for standalone graphics checks from the Ports recipes."""

import hashlib
from pathlib import Path
import re
import subprocess
import sys

PORTS = Path(__file__).resolve().parents[3]
RELEASE_TOOL = PORTS / 'profiles/common-build-tools/tool-version.sh'
MESA_RECIPE = PORTS / 'pkgsrc/graphics/MesaLib'
LLVM_RECIPE = PORTS / 'pkgsrc/lang/llvm/version.mk'


def release(component):
    return subprocess.check_output(['sh', str(RELEASE_TOOL), component], text=True).strip()


def verify_archive(archive, version):
    """Check the recipe hash and produce the receipt digest in the same read."""
    name = 'mesa-' + version + '.tar.xz'
    distinfo = (MESA_RECIPE / 'distinfo').read_text()
    expected = re.findall(r'^SHA512 \(' + re.escape(name) + r'\) = ([0-9a-f]{128})$', distinfo, re.M)
    source, receipt = hashlib.sha512(), hashlib.sha256()
    with archive.open('rb') as stream:
        while block := stream.read(1024 * 1024):
            source.update(block)
            receipt.update(block)
    if expected != [source.hexdigest()]:
        raise ValueError('Wrong Mesa source archive')
    return receipt.hexdigest(), source.hexdigest()


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: mesa_source.py MESA_ARCHIVE')
    version = release('mesa')
    verify_archive(Path(sys.argv[1]), version)
    print('mesa-' + version)
