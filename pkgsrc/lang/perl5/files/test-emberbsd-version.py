#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Check Perl's cheap release and opt-in target Config metadata."""

from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def query(bmake, perl_dir, *, cross, platform, sysroot, target_config=False,
          include_version=True, override=None):
    version_owner = perl_dir / "emberbsd-version.mk"
    selector = perl_dir / "emberbsd-target-config.mk"
    includes = f'.include "{version_owner}"\n' if include_version else ""
    if target_config:
        includes += f'.include "{selector}"\n'
    with tempfile.TemporaryDirectory(prefix="perl-make-", dir=TEMP_ROOT) as tmp:
        makefile = Path(tmp, "Makefile")
        makefile.write_text(includes)
        command = [
            bmake, "-r", "-s", "-f", str(makefile),
            "USE_CROSS_COMPILE=" + cross,
            "MACHINE_PLATFORM=" + platform,
            "CROSS_DESTDIR=" + sysroot,
            "LOCALBASE=/usr/pkg",
            "PKGSRCDIR=" + str(perl_dir.parent.parent),
            "-V", "PERL5_VERSION", "-V", "PERL5_ABI_MAX",
            "-V", "EMBERBSD_PERL_TARGET_CONFIG",
        ]
        if override is not None:
            command.append("EMBERBSD_PERL_TARGET_CONFIG=" + override)
        result = subprocess.run(command, check=False, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if result.returncode != 0:
            raise SystemExit(f"bmake failed ({platform}):\n{result.stderr}")
        return result.stdout.splitlines()


def abi_ceiling(version):
    major, minor, _patch = (int(part) for part in version.split("."))
    return f"{major}.{minor + 1}.0"


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: test-emberbsd-version.py BMAKE PERL5_DIR")
    global TEMP_ROOT
    bmake = sys.argv[1]
    perl_dir = Path(sys.argv[2]).resolve()
    TEMP_ROOT = Path(sys.argv[2]).resolve().parents[3]
    version_owner = perl_dir / "emberbsd-version.mk"
    target_owner = perl_dir / "emberbsd-target-config.mk"
    if not version_owner.is_file() or not target_owner.is_file():
        raise SystemExit("missing Perl version or target Config owner")

    expected_range = ["5.44.0", "5.45.0"]
    if expected_range[1] != abi_ceiling(expected_range[0]):
        raise SystemExit("Perl ABI ceiling does not match the release version")
    for platform, arch in (
        ("NetBSD-11.0-aarch64", "aarch64-netbsd-thread-multi"),
        ("NetBSD-11.0-x86_64", "x86_64-netbsd-thread-multi"),
    ):
        config_template = perl_dir / "files/config" / f"{platform}.sh"
        match = re.search(r"^archname='([^']+)'$", config_template.read_text(), re.M)
        if not match or match.group(1) != arch:
            raise SystemExit(f"{platform}: target archname disagrees with {config_template}")
        actual = query(bmake, perl_dir, cross="yes", platform=platform,
                       sysroot="/target", target_config=True)
        expected = expected_range + [
            f"/target/usr/pkg/lib/perl5/5.44.0/{arch}/Config.pm"
        ]
        if actual != expected:
            raise SystemExit(f"{platform}: expected {expected!r}, got {actual!r}")

    # A stock cross consumer needs only native Perl and the version contract.
    # It must not require a target template for its otherwise unsupported ABI.
    stock = query(bmake, perl_dir, cross="yes", platform="NetBSD-11.0-riscv64",
                  sysroot="/target")
    if stock != expected_range + [""]:
        raise SystemExit(f"stock cross consumer: unexpected target Config: {stock!r}")

    override = query(bmake, perl_dir, cross="yes", platform="NetBSD-11.0-riscv64",
                     sysroot="/target", target_config=True,
                     override="/explicit/Config.pm")
    if override != expected_range + ["/explicit/Config.pm"]:
        raise SystemExit(f"unknown-platform override rejected: {override!r}")

    native = query(bmake, perl_dir, cross="no", platform="Darwin-arm64",
                   sysroot="", target_config=True)
    if native != expected_range + [""]:
        raise SystemExit(f"native query selected a target Config: {native!r}")

    # The selector owns its version include when a cross consumer needs a path.
    self_contained = query(bmake, perl_dir, cross="yes",
                           platform="NetBSD-11.0-aarch64", sysroot="/target",
                           target_config=True, include_version=False)
    if self_contained != expected_range + [
            "/target/usr/pkg/lib/perl5/5.44.0/aarch64-netbsd-thread-multi/Config.pm"]:
        raise SystemExit(f"self-contained target Config selector: {self_contained!r}")

    for path in (version_owner, target_owner):
        text = path.read_text()
        if "!=" in text or ":sh" in text or "${SHELL}" in text:
            raise SystemExit(f"Perl metadata runs a shell command: {path}")

    makefile_common = (perl_dir / "Makefile.common").read_text()
    buildlink = (perl_dir / "buildlink3.mk").read_text()
    if '.include "emberbsd-version.mk"' not in makefile_common or \
            '.include "emberbsd-version.mk"' not in buildlink:
        raise SystemExit("Perl source and consumers do not share the release owner")

    with tempfile.TemporaryDirectory(prefix="perl-version-fixture-", dir=TEMP_ROOT) as tmp:
        fixture = Path(tmp) / "pkgsrc/lang/perl5"
        fixture.mkdir(parents=True)
        shutil.copytree(perl_dir / "files/config", fixture / "files/config")
        version_text = version_owner.read_text()
        if "5.44.0" not in version_text or "5.45.0" not in version_text:
            raise SystemExit("version/range fixture tokens are absent")
        fixture_version = version_text.replace("5.44.0", "5.45.1").replace("5.45.0", "5.46.0")
        if abi_ceiling("5.45.1") != "5.46.0":
            raise SystemExit("changed-version ABI ceiling fixture is invalid")
        (fixture / "emberbsd-version.mk").write_text(fixture_version)
        shutil.copy2(target_owner, fixture / target_owner.name)
        actual = query(bmake, fixture, cross="yes",
                       platform="NetBSD-11.0-aarch64", sysroot="/target",
                       target_config=True, include_version=False)
        expected = ["5.45.1", "5.46.0",
                    "/target/usr/pkg/lib/perl5/5.45.1/aarch64-netbsd-thread-multi/Config.pm"]
        if actual != expected:
            raise SystemExit(f"changed version fixture: expected {expected!r}, got {actual!r}")

    print("Perl version owner: target ABIs, unknown-platform override, stock cross, native, changed fixture PASS")


if __name__ == "__main__":
    main()
