#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Check graph-time Rust metadata and build-time native provider validation."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--bmake", type=Path, required=True)
parser.add_argument("--native-awk", type=Path, required=True)
parser.add_argument("--test-root", type=Path, required=True)
args = parser.parse_args()
bmake = args.bmake.resolve(strict=True)
native_awk = args.native_awk.resolve(strict=True)
test_root = args.test_root.resolve(strict=True)
repo = Path(__file__).resolve().parents[3]
provider_mk = repo / "profiles/common-build-tools/native-rust-provider.mk"
work_env = os.environ.copy()


def fake_rustc(prefix, version="1.100.0", commit="old-provider-commit"):
    bindir = prefix / "bin"
    bindir.mkdir(parents=True, exist_ok=True)
    rustc = bindir / "rustc"
    rustc.write_text(
        "#!/bin/sh\n"
        "test \"${1-}\" = -vV || exit 2\n"
        "cat <<'RUSTC_VERSION'\n"
        f"rustc {version} (test build)\n"
        f"release: {version}\n"
        f"commit-hash: {commit}\n"
        "host: aarch64-apple-darwin\n"
        "RUSTC_VERSION\n",
        encoding="utf-8",
    )
    rustc.chmod(0o755)


def invoke(makefile, toolbase, *targets):
    return subprocess.run(
        [
            str(bmake),
            "-f",
            str(makefile),
            "TOOLBASE=" + str(toolbase),
            "EMBERBSD_NATIVE_RUST_AWK=" + str(native_awk),
            *targets,
        ],
        capture_output=True,
        text=True,
        env=work_env,
    )


with tempfile.TemporaryDirectory(prefix="native-rust-provider-", dir=test_root) as temp:
    work = Path(temp)
    makefile = work / "Makefile"
    makefile.write_text(
        "EMBERBSD_NATIVE_RUST_VERSION= 1.100.1\n"
        "EMBERBSD_NATIVE_RUST_COMMIT= 20ddd01716a87c0fcf06ae4752d85a4abc15bcdf\n"
        "EMBERBSD_NATIVE_RUST_TARGET= x86_64-unknown-netbsd\n"
        "EMBERBSD_NATIVE_RUST_HOST_LINKER= /selected/native/cc\n"
        "MAKE_ENV+= CARGO_TARGET_X86_64_UNKNOWN_NETBSD_LINKER=/selected/target/cc\n"
        f'.include "{provider_mk}"\n',
        encoding="utf-8",
    )

    absent = work / "not-installed-yet"
    query = invoke(makefile, absent, "-v", "PKG_FAIL_REASON", "-v", "MAKE_ENV")
    if query.returncode != 0 or "PKG_FAIL_REASON" in query.stdout or "not-installed" in query.stderr:
        raise SystemExit("graph query failed before native Rust was installed: " + query.stderr)
    if "CARGO_TARGET_X86_64_UNKNOWN_NETBSD_LINKER=/selected/target/cc" not in query.stdout:
        raise SystemExit("graph query lost the selected target linker")

    stale = work / "stale"
    fake_rustc(stale)
    query = invoke(makefile, stale, "-v", "PKG_FAIL_REASON", "-v", "MAKE_ENV")
    if query.returncode != 0 or "PKG_FAIL_REASON" in query.stdout:
        raise SystemExit("graph query rejected a stale installed Rust provider: " + query.stderr)
    for setting in (
        "CARGO_TARGET_X86_64_UNKNOWN_NETBSD_LINKER=/selected/target/cc",
        "CARGO_TARGET_AARCH64_APPLE_DARWIN_LINKER=/selected/native/cc",
    ):
        if setting not in query.stdout:
            raise SystemExit("graph query lost the host/target linker split: " + setting)

    # A host build script must link against the selected native ABI.
    tools = work / "tools"
    abi = invoke(makefile, stale, f"TOOLS_DIR={tools}", "EMBERBSD_HOST_ABI_LDFLAGS=-isysroot /selected/sdk",
                 "-v", "MAKE_ENV", "-v", "TOOLS_PATH.ember-rust-host-linker", "-v", "TOOLS_ARGS.ember-rust-host-linker")
    rows = abi.stdout.splitlines()
    if (abi.returncode or len(rows) != 3 or rows[1:] != ["/selected/native/cc", "-isysroot /selected/sdk"]
            or f"CARGO_TARGET_AARCH64_APPLE_DARWIN_LINKER={tools}/bin/ember-rust-host-linker" not in rows[0]
            or "CARGO_TARGET_X86_64_UNKNOWN_NETBSD_LINKER=/selected/target/cc" not in rows[0]):
        raise SystemExit("Cargo linkers did not preserve the host ABI and target selection: " + abi.stdout)

    actual = invoke(makefile, stale, "emberbsd-native-rust-provider-check")
    if actual.returncode == 0:
        raise SystemExit("build-time guard accepted the stale Rust version")

    fake_rustc(stale, version="1.100.1", commit="wrong-commit")
    actual = invoke(makefile, stale, "emberbsd-native-rust-provider-check")
    if actual.returncode == 0:
        raise SystemExit("build-time guard accepted an unpinned Rust commit")

    fake_rustc(
        stale,
        version="1.100.1",
        commit="20ddd01716a87c0fcf06ae4752d85a4abc15bcdf",
    )
    actual = invoke(makefile, stale, "emberbsd-native-rust-provider-check")
    if actual.returncode != 0:
        raise SystemExit("build-time guard rejected the selected Rust provider: " + actual.stderr)

print("PASS: graph metadata works before Rust install and accepts stale tools")
print("PASS: the build guard rejects wrong Rust versions and commits")
print("PASS: host and target Cargo linkers stay distinct")
