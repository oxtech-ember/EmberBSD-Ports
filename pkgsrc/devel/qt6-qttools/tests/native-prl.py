#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Verify QtTools native qmake metadata normalization."""
from pathlib import Path
import subprocess
import sys
import tempfile

script = Path(__file__).resolve().parents[1] / 'files' / 'native-prl.py'
with tempfile.TemporaryDirectory(prefix='qttools test ') as tmp:
    base = Path(tmp)
    lib = base / 'stage/lib'
    lib.mkdir(parents=True)
    work = base / 'work space'
    prefix = '/usr/pkg'
    original = (
        f'QMAKE_PRL_LIBS = -L"{work}/.buildlink/lib" -lGL -lxkbcommon\n'
        f'QMAKE_PRL_LIBS_FOR_CMAKE = -L"{work}/.buildlink/lib";-lGL;-lxkbcommon\n'
        f'PLAIN = -L{work}/.buildlink/lib\n'
        f'OTHER = {work}/.buildlink-sibling/lib /prefix{work}/.buildlink/lib /prefix-L{work}/.buildlink/lib\n'
    )
    prl = lib / 'libQt6Designer.prl'
    prl.write_text(original, encoding='utf-8')
    unrelated = base / 'unrelated'
    unrelated.write_text(original, encoding='utf-8')
    (lib / 'link.prl').symlink_to(unrelated)
    command = [sys.executable, '-B', str(script), str(base / 'stage'), str(work), prefix]
    subprocess.run(command, check=True)
    expected = original.replace(f'-L"{work}/.buildlink/lib', '-L"' + prefix + '/lib')
    expected = expected.replace(f'PLAIN = -L{work}/.buildlink/lib', 'PLAIN = -L' + prefix + '/lib')
    assert prl.read_text(encoding='utf-8') == expected
    assert unrelated.read_text(encoding='utf-8') == original
    subprocess.run(command, check=True)
    assert prl.read_text(encoding='utf-8') == expected
print('PASS: QtTools native PRL boundary normalization')
