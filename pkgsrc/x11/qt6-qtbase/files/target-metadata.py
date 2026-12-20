#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Keep target Qt metadata independent of the build host.
"""Normalize installed Qt metadata for native and cross package roles."""

from pathlib import Path
import os
import re
import shutil
import sys


def fail(message):
    raise SystemExit(message)


def absolute_nonroot(value):
    if not value.startswith("/") or value == "/" or "\n" in value:
        fail("absolute, non-root paths required")
    return Path(value)


def read(path):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(f"{path}: {exc}")


def write(path, text):
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as exc:
        fail(f"{path}: {exc}")


def native_sbom(args):
    if len(args) != 4:
        fail(f"usage: {sys.argv[0]} --native-sbom ROOT WORKDIR PREFIX")
    _, root_arg, work_arg, prefix_arg = args
    root, work, prefix = map(absolute_nonroot, (root_arg, work_arg, prefix_arg))
    qmodule = root / "mkspecs/qmodule.pri"
    if qmodule.is_file() and not qmodule.is_symlink():
        # Resolve the SDK's selected pkg-config from PATH; the host tools may
        # reside in a prefix distinct from the installed Qt package prefix.
        text = re.sub(r"^PKG_CONFIG_EXECUTABLE\s*=.*$",
                      "PKG_CONFIG_EXECUTABLE = pkg-config",
                      read(qmodule), flags=re.MULTILINE)
        text = re.sub(re.escape(str(work / ".buildlink")) + r'(?=/|["\s)]|$)',
                      lambda _match: str(prefix), text)
        write(qmodule, text)
    sbom = root / "sbom"
    if not sbom.is_dir() or sbom.is_symlink():
        return
    pattern = re.compile(
        r"(^[a-z0-9][a-z0-9._+-]* was configured with:\n)(.*?)(?=^</text>$)",
        re.MULTILINE | re.DOTALL,
    )
    for path in sbom.glob("*.spdx"):
        if not path.is_file() or path.is_symlink():
            continue
        old = read(path)
        def normalize(match):
            args = re.sub(re.escape(str(work)) + r'(?=/|["\s);]|$)',
                          '<build>', match.group(2))
            return match.group(1) + args
        write(path, pattern.sub(normalize, old))


def native(args):
    if args[0] == "--native-default" and len(args) == 2:
        _, root_arg = args
        cc_path = cxx_path = ""
    elif len(args) == 4:
        _, root_arg, cc, cxx = args
        cc_path = str(absolute_nonroot(cc))
        cxx_path = str(absolute_nonroot(cxx))
    else:
        fail(f"usage: {sys.argv[0]} --native ROOT CC CXX | --native-default ROOT")
    root = absolute_nonroot(root_arg)

    def cmake_quote(value):
        return value.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$")

    compiler_file = root / "lib/cmake/Qt6/qt.toolchain.cmake"
    source_file = root / "lib/cmake/Qt6BuildInternals/QtBuildInternalsExtra.cmake"
    text = read(compiler_file)
    text, c_count = re.subn(
        r'^(set\(__qt_initial_c_compiler )"(?:\\.|[^"\\])*"\)',
        lambda match: f'{match.group(1)}"{cmake_quote(str(cc_path))}")',
        text,
        count=1,
        flags=re.MULTILINE,
    )
    text, cxx_count = re.subn(
        r'^(set\(__qt_initial_cxx_compiler )"(?:\\.|[^"\\])*"\)',
        lambda match: f'{match.group(1)}"{cmake_quote(str(cxx_path))}")',
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if c_count != 1 or cxx_count != 1:
        fail(f"missing native compiler fields in {compiler_file}")
    write(compiler_file, text)

    text = read(source_file)
    text, count = re.subn(
        r'^(set\(QT_SOURCE_TREE )"[^"]*"',
        r'\1""',
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        fail(f"missing source tree field in {source_file}")
    write(source_file, text)
    print("PASS: native Qt metadata uses selected compilers")


def target(args):
    runtime_root = None
    if args and args[-1].startswith("--runtime-root="):
        value = args.pop().removeprefix("--runtime-root=")
        if value:
            runtime_root = absolute_nonroot(value)
    mode = args[-1] if args[-1:] in (["--module"], ["--translations"]) else ""
    module = mode != ""
    if module:
        args = args[:-1]
    if len(args) != 8:
        fail(f"usage: {sys.argv[0]} STAGED_QT SYSROOT WORKDIR PREFIX HOST_TOOLS_PREFIX TARGET_CC TARGET_CXX TARGET_TOOLDIR [--module|--translations] [--runtime-root=DIR]")
    root, sysroot, work, prefix, host_prefix, target_cc, target_cxx, tooldir = map(absolute_nonroot, args)

    if mode == "--translations":
        translations = root / "translations"
        sbom = root / "sbom"
        if (translations.is_symlink() or not translations.is_dir() or
                not any(p.is_file() and not p.is_symlink() for p in translations.glob("*.qm")) or
                sbom.is_symlink() or not sbom.is_dir() or
                not any(p.is_file() and not p.is_symlink() for p in sbom.glob("*.spdx")) or
                (root / "lib/cmake").exists()):
            fail("not a staged Qt translations tree")
    elif not (root / "lib/cmake").is_dir():
        fail("not a staged Qt module tree")
    if not module:
        if not (root / "lib/cmake/Qt6/Qt6Config.cmake").is_file():
            fail("not a staged Qtbase tree")
        if not (root / "bin/qmake").is_file():
            fail("target qmake missing")

    # These wrappers run the build machine's generators. Target qmake/qtpaths
    # are already built and installed separately by QT_FORCE_BUILD_TOOLS.
    for name in ("host-qmake", "host-qmake6", "host-qtpaths", "host-qtpaths6", "target_qt.conf"):
        path = root / "bin" / name
        if path.is_symlink() or path.exists():
            try:
                path.unlink()
            except OSError as exc:
                fail(f"{path}: {exc}")

    preliminary = root / "mkspecs/preliminary"
    if preliminary.is_symlink():
        preliminary.unlink()
    elif preliminary.is_dir():
        shutil.rmtree(preliminary)

    files = []
    for base in (root / "mkspecs", root / "lib", root / "sbom"):
        if not base.is_dir() or base.is_symlink():
            continue
        for current, dirs, names in os.walk(base, topdown=True, followlinks=False):
            current_path = Path(current)
            dirs[:] = [name for name in dirs if not (current_path / name).is_symlink()]
            for name in names:
                path = current_path / name
                if path.is_symlink() or not path.is_file():
                    continue
                if path.suffix in (".pri", ".prl", ".conf", ".pc", ".cmake"):
                    files.append(path)
                elif base == root / "sbom" and path.parent == base and path.suffix == ".spdx":
                    files.append(path)

    for name in ("bin/qt-cmake", "bin/qt-cmake-create", "libexec/qt-cmake-private"):
        path = root / name
        if path.is_file() and not path.is_symlink():
            files.append(path)

    for path in files:
        old = read(path)
        text = old
        spdx = path.parent == root / "sbom" and path.suffix == ".spdx"
        if spdx:
            pattern = re.compile(
                r"(^[a-z0-9][a-z0-9._+-]* was configured with:\n)(.*?)(?=^</text>$)",
                re.MULTILINE | re.DOTALL,
            )

            # CMake also records the link destination and its physical path.
            paths = {work / ".buildlink": str(prefix), host_prefix: "${SDK_NATIVE_PREFIX}"}
            roots = [(sysroot, "${SDK_TARGET_SYSROOT}"), (tooldir, "${SDK_TARGET_TOOLDIR}")]
            if runtime_root is not None:
                roots.insert(0, (runtime_root, "${SDK_TARGET_RUNTIME_ROOT}"))
            for selected, role in roots:
                physical = selected.resolve()
                if physical == Path("/"):
                    fail(f"target path resolves to the filesystem root: {selected}")
                paths[selected] = paths[physical] = role
                if selected.is_symlink():
                    paths[selected.parent / selected.readlink()] = role

            def normalize_configure(match):
                args = match.group(2)
                for path in sorted(paths, key=lambda p: len(str(p)), reverse=True):
                    args = re.sub(re.escape(str(path)) + r'(?=/|["\s);]|$)',
                                  lambda _match: paths[path], args)
                return match.group(1) + args

            text = pattern.sub(normalize_configure, text)

            # Qt records the origin of each attribution entry in a package comment.
            sysroots = [re.escape(str(p)) for p, role in paths.items() if role == "${SDK_TARGET_SYSROOT}"]
            attribution = (r"(^PackageComment: <text>\nCMake target name: [^\n]+\n"
                           r"    Information extracted from:\n     )(?:" + "|".join(sysroots) + r")(?=/)")
            text = re.sub(attribution, r"\g<1>/sysroot_dir", text, flags=re.MULTILINE)
        else:
            text = re.sub(re.escape(str(sysroot)) + r"(?=/)", "", text)
            text = re.sub(
                re.escape(str(work / ".buildlink")) + r'(?=/|["\s)])',
                lambda _match: str(prefix),
                text,
            )

        # CMake does not sysroot absolute include directories on imported targets.
        # Qt's exported platform flags refer to the common prefix beside qt6.
        if path == root / "lib/cmake/Qt6/Qt6Targets.cmake":
            text = re.sub(
                r'(?<=[";])' + re.escape(str(prefix)) + r'/(include|lib)(?=[/";])',
                lambda match: "${_IMPORT_PREFIX}/../" + match.group(1),
                text,
            )

        text = re.sub(r"^PKG_CONFIG_EXECUTABLE\s*=.*$",
                      lambda _match: f"PKG_CONFIG_EXECUTABLE = {prefix}/bin/pkg-config",
                      text, flags=re.MULTILINE)
        text = re.sub(r"^QMAKE_CC\s*=.*$", lambda _match: f"QMAKE_CC = {target_cc}", text, flags=re.MULTILINE)
        text = re.sub(r"^QMAKE_CXX\s*=.*$", lambda _match: f"QMAKE_CXX = {target_cxx}", text, flags=re.MULTILINE)
        text = re.sub(r"^QMAKE_MKDIR\s*=.*$", "QMAKE_MKDIR = mkdir -p", text, flags=re.MULTILINE)
        text = re.sub(r'^original_cmake_path="[^"]*"$',
                      lambda _match: f'original_cmake_path="{prefix}/bin/cmake"',
                      text, flags=re.MULTILINE)
        text = re.sub(
            r'^(set\(__qt_platform_initial_qt_host_path(?:_cmake_dir)? )"[^"]*"\)',
            r'\1"")', text, flags=re.MULTILINE)
        text = re.sub(r'^(set\(QT_SOURCE_TREE )"[^"]*"', r'\1""', text, flags=re.MULTILINE)

        if path == root / "mkspecs/qmodule.pri":
            def disable_cross_compile(match):
                key, values = match.group(1), match.group(2)
                values = re.sub(r"\bcross_compile\b\s*", "", values)
                return key + values

            text = re.sub(
                r"^(CONFIG \+=|QT\.global_private\.enabled_features =)([^\n]*)",
                disable_cross_compile,
                text,
                flags=re.MULTILINE,
            )
            if not re.search(r"^QT\.global_private\.disabled_features =[^\n]*\bcross_compile\b", text, re.MULTILINE):
                text = re.sub(
                    r"^(QT\.global_private\.disabled_features =[^\n]*)$",
                    r"\1 cross_compile",
                    text,
                    count=1,
                    flags=re.MULTILINE,
                )

        if str(work) in text or (not spdx and str(sysroot) in text):
            fail(f"unresolved build path in {path}")
        if text != old:
            write(path, text)

    if not module:
        # qmake otherwise remembers the build host's mkspec. Relative paths keep the
        # installed SDK relocatable; this file also works after ordinary package install.
        write(root / "bin/qt.conf",
              "[Paths]\nPrefix=..\nHostPrefix=..\nHostData=.\nSysroot=\nSysrootifyPrefix=false\nTargetSpec=netbsd-g++\nHostSpec=netbsd-g++\n")
    print("PASS: target Qt metadata uses selected target compilers and paths")


if __name__ == "__main__":
    argv = sys.argv[1:]
    try:
        if argv and argv[0] == "--native-sbom":
            native_sbom(argv)
        elif argv and argv[0] in ("--native", "--native-default"):
            native(argv)
        else:
            target(argv)
    except (OSError, UnicodeError) as exc:
        fail(str(exc))
