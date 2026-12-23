# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Remove absolute editor paths from the installed KiCad examples and icons."""

from collections import defaultdict
from pathlib import Path
import os
import re
import sys


HOME = r'(?:[A-Za-z]:)?[/\\](?:Users|home)[/\\]'
ICON = re.compile(r'\s+inkscape:export-filename="[^"]*"')
LINK = re.compile(r'(\((?:model|uri)\s+")' + HOME + r'([^"]+)"')
OUTPUT = re.compile(r'("plot"\s*:\s*"|\(outputdirectory\s+")' + HOME + r'[^"]+"')
STEP = re.compile(r"(/\*\s*name\s*\*/\s*')" + HOME + r"([^']+)'")
PROJECT = '${KIPRJMOD}/'


def basename(value):
    return value.replace('\\', '/').rsplit('/', 1)[-1]


def clean(path, example=None, files=None):
    def link(match):
        project = next(p for p in path.parents if p == example or any(p.glob('*.kicad_pro')))
        name = basename(match[2])
        matches = files.get(name, ())
        if len(matches) == 1:
            name = os.path.relpath(matches[0], project)
        return match[1] + PROJECT + name + '"'

    if path.is_symlink() or not path.is_file():
        return
    original = path.read_bytes()
    if not any(x in original for x in (b'/Users/', b'/home/', b'\\Users\\')):
        return
    text = original.decode('utf-8')
    if path.suffix == '.svg':
        text = ICON.sub('', text)
    elif path.suffix == '.step':
        text = STEP.sub(lambda m: m[1] + basename(m[2]) + "'", text)
    else:
        # Users can supply missing external models in the project directory.
        text = LINK.sub(link, text)
        text = OUTPUT.sub(r'\1."', text)
    updated = text.encode('utf-8')
    if updated != original:
        path.write_bytes(updated)


def main(share):
    for path in (share / 'icons/hicolor/scalable/apps').glob('*.svg'):
        clean(path)
    demos = share / 'kicad/demos'
    if not demos.is_dir():
        return
    for example in demos.iterdir():
        files = defaultdict(list)
        inputs = []
        for path in example.rglob('*'):
            files[path.name].append(path)
            if (path.suffix in ('.svg', '.kicad_pcb', '.kicad_mod', '.kicad_pro', '.step')
                    or path.name == 'fp-lib-table'):
                inputs.append(path)
        for path in inputs:
            clean(path, example, files)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
