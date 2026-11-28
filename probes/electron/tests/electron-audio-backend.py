#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""The NetBSD target selects the audio(4) backend of the BSD overlay.

Without use_audioio, media/audio builds no backend on NetBSD and Electron
plays media without sound. www/chromium selects the same backend with its
default NetBSD sunaudio option.
"""
import importlib.util
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

owner = Path(__file__).resolve().parents[1] / '../../pkgsrc/devel/electron44/files/build-electron.py'
spec = importlib.util.spec_from_file_location('electron_build', owner)
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

with tempfile.TemporaryDirectory(prefix='electron-audio-') as tmp:
    root = Path(tmp)
    go = root / 'go127/bin/go'
    go.parent.mkdir(parents=True)
    go.write_text('fixture')
    go.chmod(0o755)

    class Native:
        host = {'os': 'Linux', 'cpu': 'x86_64'}

        def tool(self, role):
            return str(root / 'bin' / role)

    options = SimpleNamespace(target='amd64', compiler_family='clang', host_compiler_family='clang',
                              sysroot=root / 'sysroot', host_prefix=root, sdk_source=root / 'sdk',
                              work=root / 'work')
    tools = {name: '/target/' + name for name in ('strip', 'objcopy')}
    providers = {'arguments': {'emberbsd_node_provider_inputs': []}}
    values = build.arguments(options, Native(), tools, 'rust-fixture', '/launcher', providers=providers)
    assert values['target_os'] == 'netbsd', values['target_os']
    assert values.get('use_audioio') is True, 'NetBSD target has no audio backend'
    for name in ('use_sndio', 'use_pulseaudio', 'use_alsa'):
        assert values.get(name) is not True, name + ' selects a second audio backend'
print('PASS: NetBSD Electron selects the audio(4) backend')
