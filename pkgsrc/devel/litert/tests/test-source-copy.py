#!/usr/bin/env python3
"""Check LiteRT pax staging against the existing tar copy behavior."""
from pathlib import Path
import os
import stat
import subprocess
import sys
import tempfile


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def run_copy(source, destination, bmake, pax):
    recipe = Path(__file__).resolve().parents[1] / "Makefile"
    install = recipe.read_text().split("do-install:\n", 1)[1].split("\n\n", 1)[0]
    harness = destination.parents[1] / "install.mk"
    harness.write_text("do-install:\n" + install + "\n")
    return subprocess.run(
        [bmake, "-r", "-f", str(harness), "do-install", f"WRKSRC={source}",
         f"DESTDIR={destination.parents[1]}", "PREFIX=", f"PAX={pax}", "INSTALL_DATA_DIR=mkdir -p"],
        check=False,
    )


def snapshot(root):
    result = {}
    for path in root.rglob("*"):
        relative = str(path.relative_to(root))
        mode = stat.S_IMODE(path.lstat().st_mode)
        if path.is_dir() and not path.is_symlink():
            result[relative] = ("directory", mode, int(path.stat().st_mtime))
        elif path.is_symlink():
            result[relative] = ("link", os.readlink(path))
        else:
            result[relative] = ("file", mode, path.read_bytes())
    return result


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: test-source-copy.py BMAKE PAX TAR")
    bmake, pax, tar = sys.argv[1:]
    temporary_root = os.environ.get("TMPDIR")
    if not temporary_root:
        raise SystemExit("set TMPDIR to an SDK-owned fixture directory")
    Path(temporary_root).mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="litert-copy-", dir=temporary_root) as temporary:
        root = Path(temporary)
        source = root / "source"
        destination = root / "share" / "litert-source"
        source.mkdir()
        files = {
            ".dotfile": b"hidden root\n",
            "space name/.nested file": b"hidden path with spaces\n",
            "litert/prebuilt/nested/platform/runtime.so": b"exclude nested binary\n",
            "litert/prebuilt/root.so": b"keep top-level file\n",
            "litert/.metadata": b"hidden nested\n",
            "litert/prebuilt/arm64/runtime.so": b"LFS shared object\n",
            "litert/prebuilt/arm64/runtime.dylib": b"LFS dynamic library\n",
            "litert/prebuilt/arm64/runtime.dll": b"LFS DLL\n",
            "litert/prebuilt/arm64/metadata.json": b"keep metadata\n",
            "litert/runtime/src.cc": b"runtime source\n",
            "litert/mode-dir/source.cc": b"directory metadata\n",
            "other/prebuilt/runtime.so": b"not excluded here\n",
        }
        for name, content in files.items():
            path = source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        (source / "executable").write_text("mode check\n")
        (source / "executable").chmod(0o751)
        (source / "link-to-dotfile").symlink_to(".dotfile")
        (source / "litert/prebuilt/arm64/ignored.so").symlink_to("metadata.json")
        empty_dir = source / "litert/empty-dir"
        empty_dir.mkdir()
        for directory in (source / "litert/mode-dir", empty_dir):
            directory.chmod(0o751)
            os.utime(directory, (1_700_000_000, 1_700_000_000))

        result = run_copy(source, destination, bmake, pax)
        require(result.returncode == 0, f"pax copy failed with {result.returncode}")
        baseline = root / "baseline"
        baseline.mkdir()
        archive = root / "old-source.tar"
        result = subprocess.run(
            [tar,
             "--exclude", "./litert/prebuilt/*/*.so",
             "--exclude", "./litert/prebuilt/*/*.dylib",
             "--exclude", "./litert/prebuilt/*/*.dll",
             "-cf", str(archive), "-C", str(source), "."],
            check=False,
        )
        require(result.returncode == 0, f"baseline tar failed with {result.returncode}")
        result = subprocess.run([tar, "-xf", str(archive), "-C", str(baseline)], check=False)
        require(result.returncode == 0, f"baseline extraction failed with {result.returncode}")
        copied = snapshot(destination)
        archived = snapshot(baseline)
        differences = {
            name: (archived.get(name), copied.get(name))
            for name in archived.keys() | copied.keys()
            if archived.get(name) != copied.get(name)
        }
        require(not differences, f"pax differs from the old copy: {differences}")
        require((destination / "litert/empty-dir").is_dir(), "empty directory was dropped")
        require(stat.S_IMODE((destination / "litert/mode-dir").stat().st_mode) == 0o751,
                "directory mode was not preserved")
        require((destination / "litert/mode-dir").stat().st_mtime == 1_700_000_000,
                "directory mtime was not preserved")

        failed = subprocess.run(
            [pax, "-rw", "-pp", "./missing-source", str(root / "failed")],
            cwd=source, check=False, capture_output=True, text=True,
        )
        require(failed.returncode != 0 and failed.stderr,
                "a missing source must fail visibly")

    print("PASS: pax matches the old tar copy, preserves directory metadata, and reports errors")


if __name__ == "__main__":
    main()
