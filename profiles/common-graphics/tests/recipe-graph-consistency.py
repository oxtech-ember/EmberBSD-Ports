#!/opt/emberbsd/bin/python3.15
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check source pins and package graph selection used by live profile consumers."""

from pathlib import Path
import subprocess
import sys
import tempfile


PORTS = Path(__file__).resolve().parents[3]
GRAPH = PORTS / 'scripts/graph-packages.py'


def source_rows(path):
    return [line.split('\t') for line in path.read_text(encoding='utf-8').splitlines()
            if line and not line.startswith('#')]


def verify_distinfo(path, archive):
    text = path.read_text(encoding='utf-8')
    if f'BLAKE2s ({archive}) = ' not in text or f'SHA512 ({archive}) = ' not in text or f'Size ({archive}) = ' not in text:
        raise AssertionError(f'{archive} is not covered by recipe distinfo {path}')


def check_source_manifests():
    graphics = {row[0]: row for row in source_rows(PORTS / 'profiles/common-graphics/sources.tsv')}
    changed = {
        'sysutils/hwdata': 'hwdata-0.414.tar.gz',
        'devel/glib2': 'glib-2.90.3.tar.xz',
        'devel/pcre2': 'pcre2-10.50.tar.gz',
        'fonts/harfbuzz': 'harfbuzz-15.2.0.tar.xz',
        'graphics/freetype2': 'freetype-2.15.0.tar.xz',
        'devel/pango': 'pango-1.58.3.tar.xz',
        'sysutils/dbus': 'dbus-1.16.6.tar.xz',
        'wayland/labwc': 'labwc-0.20.3.tar.gz',
    }
    for pkgpath, archive in changed.items():
        row = graphics[pkgpath]
        if row[1] != archive or len(row[2]) != 64:
            raise AssertionError(f'{pkgpath} source row does not select {archive}')
        verify_distinfo(PORTS / 'pkgsrc' / pkgpath / 'distinfo', archive)

    tools = source_rows(PORTS / 'profiles/common-build-tools/sources.tsv')
    current_tools = {
        'pkgconf-3.0.11.tar.gz': PORTS / 'profiles/common-build-tools/patches/pkgsrc-pkgconf-current.patch',
        'pyyaml-6.0.5.tar.gz': PORTS / 'pkgsrc/textproc/py-yaml/distinfo',
        'groff-1.25.0.tar.gz': PORTS / 'pkgsrc/textproc/groff/distinfo',
        'flex-2.7.24.tar.gz': PORTS / 'pkgsrc/devel/flex/distinfo',
    }
    tool_archives = {row[0] for row in tools}
    for archive, recipe in current_tools.items():
        if archive not in tool_archives:
            raise AssertionError(f'common build tools does not pin {archive}')
        verify_distinfo(recipe, archive)


def check_graph_selector():
    roots = ['devel/pango', 'fonts/harfbuzz', 'graphics/freetype2']
    with tempfile.TemporaryDirectory(prefix='ports-graph-') as directory:
        state = Path(directory)
        (state / 'packages').write_text(
            'fonts/harfbuzz harfbuzz-15.2.0nb1\n'
            'devel/pango pango-1.58.3\n'
            'graphics/freetype2 freetype2-2.15.0nb5\n', encoding='utf-8')
        result = subprocess.run([sys.executable, str(GRAPH), str(state), *roots],
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, check=False, timeout=30)
        if result.returncode:
            raise AssertionError(result.stderr.decode('utf-8', 'replace'))
        expected = ('devel/pango pango-1.58.3\n'
                    'fonts/harfbuzz harfbuzz-15.2.0nb1\n'
                    'graphics/freetype2 freetype2-2.15.0nb5\n')
        if result.stdout.decode() != expected:
            raise AssertionError('graph helper did not preserve requested package order')
        missing = subprocess.run([sys.executable, str(GRAPH), str(state), 'graphics/cairo'],
                                 stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, check=False, timeout=30)
        if missing.returncode == 0 or b'missing graph nodes' not in missing.stderr:
            raise AssertionError('graph helper accepted a missing package node')


def check_consumers_use_pins():
    consumers = {
        PORTS / 'profiles/common-media/qt-four-streams/build-sdk.rb': ('pins_by_recipe', 'harfbuzz-14.6.0'),
        PORTS / 'profiles/common-media/qt-four-streams/package-runtime.rb': ('graph-packages.py', 'freetype2-cpu-runtime-2.14.3'),
        PORTS / 'profiles/common-media/rtp/build-gstreamer.sh': ('archive_for_recipe.call', 'pcre2-10.49.tar.gz'),
        PORTS / 'profiles/common-graphics/cross/prepare-text-render.rb': ('graph-packages.py', 'harfbuzz-14.6.0'),
        PORTS / 'profiles/common-graphics/cross/prepare-wlroots-drm.rb': ('graph-packages.py', 'wlroots-0.20.2nb4'),
        PORTS / 'profiles/common-graphics/cross/prepare-wlroots-render.rb': ('graph-packages.py', 'wlroots-0.20.2nb4'),
        PORTS / 'profiles/common-graphics/cross/gui-cad-api/build.py': ('libgallium-', 'libgallium-26.2.4.so'),
        PORTS / 'profiles/common-graphics/cross/prepare-labwc-root.rb': ('graph-packages.py', 'labwc-0.20.2nb2'),
        PORTS / 'profiles/common-graphics/cross/prepare-desktop-support.rb': ('graph-packages.py', 'dbus-1.16.2nb4'),
    }
    for path, (required, stale) in consumers.items():
        text = path.read_text(encoding='utf-8')
        if required not in text or stale in text:
            raise AssertionError(f'{path.relative_to(PORTS)} still pins an old package/source version')


def main():
    check_source_manifests()
    check_graph_selector()
    check_consumers_use_pins()
    print('PASS: current recipe pins and graph-selected package identities in live consumers')


if __name__ == '__main__':
    main()
