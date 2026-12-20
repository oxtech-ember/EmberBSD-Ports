#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check the native installed Qt metadata rewrite."""
from pathlib import Path
import subprocess
import sys
import tempfile

script = Path(__file__).resolve().parents[1] / 'files' / 'target-metadata.py'
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    cmake = root / 'lib/cmake/Qt6/qt.toolchain.cmake'
    extra = root / 'lib/cmake/Qt6BuildInternals/QtBuildInternalsExtra.cmake'
    cmake.parent.mkdir(parents=True)
    extra.parent.mkdir(parents=True)
    cmake.write_text('set(__qt_initial_c_compiler "/work/cc")\n'
                     'set(__qt_initial_cxx_compiler "/work/cxx")\n')
    extra.write_text('set(QT_SOURCE_TREE "/work/qtbase" CACHE PATH "" FORCE)\n')
    subprocess.run([sys.executable, '-B', str(script), '--native', str(root),
                    '/selected/bin/clang', '/selected/bin/clang++'], check=True)
    assert '"/selected/bin/clang"' in cmake.read_text()
    assert '"/selected/bin/clang++"' in cmake.read_text()
    assert 'set(QT_SOURCE_TREE ""' in extra.read_text()
    sbom = root / 'sbom/qtbase.spdx'
    sbom.parent.mkdir()
    sbom.write_text('qtbase was configured with:\n'
                    '    -DCMAKE_LINKER=/work/build/.cwrapper/bin/ld\n'
                    '</text>\nPackageComment: /work/build/license\n')
    qmodule = root / 'mkspecs/qmodule.pri'
    qmodule.parent.mkdir()
    qmodule.write_text('PKG_CONFIG_EXECUTABLE = /work/build/.tools/bin/pkg-config\n'
                       'QMAKE_INCDIR_DBUS = /work/build/.buildlink/include/dbus-1.0\n')
    subprocess.run([sys.executable, '-B', str(script), '--native-sbom', str(root),
                    '/work/build', '/usr/pkg'], check=True)
    assert '    -DCMAKE_LINKER=<build>/.cwrapper/bin/ld' in sbom.read_text()
    assert 'PackageComment: /work/build/license' in sbom.read_text()
    assert qmodule.read_text() == ('PKG_CONFIG_EXECUTABLE = pkg-config\n'
                                  'QMAKE_INCDIR_DBUS = /usr/pkg/include/dbus-1.0\n')
    subprocess.run([sys.executable, '-B', str(script), '--native-default', str(root)], check=True)
    assert 'set(__qt_initial_c_compiler "")' in cmake.read_text()
    assert 'set(__qt_initial_cxx_compiler "")' in cmake.read_text()
    strange = '/selected/quote"back\\dollar$/clang'
    for _ in range(2):
        subprocess.run([sys.executable, '-B', str(script), '--native', str(root), strange,
                        '/selected/bin/clang++'], check=True)
    assert '/selected/quote\\"back\\\\dollar\\$/clang' in cmake.read_text()
    cmake.write_text('missing expected compiler fields\n')
    result = subprocess.run([sys.executable, '-B', str(script), '--native', str(root),
                             '/selected/bin/clang', '/selected/bin/clang++'],
                            capture_output=True)
    assert result.returncode != 0
    # The pre-existing target mode retains target compiler selection and
    # discards build-host source metadata independently of the native mode.
    (root / 'bin').mkdir()
    (root / 'bin/qmake').touch()
    (root / 'lib/cmake/Qt6/Qt6Config.cmake').touch()
    cmake.write_text('set(__qt_initial_c_compiler "/target/bin/cc")\n')
    extra.write_text('set(QT_SOURCE_TREE "/work/qtbase" CACHE PATH "" FORCE)\n')
    subprocess.run([sys.executable, '-B', str(script), str(root), '/target/sysroot',
                    '/target/work', '/usr/pkg', '/selected/host-tools',
                    '/usr/pkg/bin/clang', '/usr/pkg/bin/clang++', '/target-tools', '--module'], check=True)
    assert '"/target/bin/cc"' in cmake.read_text()
    assert 'set(QT_SOURCE_TREE ""' in extra.read_text()
print('PASS: native metadata selects compilers, clears source and rejects malformed input')
