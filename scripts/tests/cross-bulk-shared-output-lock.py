#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check cross-bulk output locks across states, aliases, and signals."""

import argparse
from contextlib import ExitStack, suppress
from functools import partial
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time


PORTS = Path(__file__).resolve().parents[2]


def stop(process):
    if process.poll() is None:
        with suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGTERM)
        process.communicate(timeout=15)


def wait_for(path, process=None, timeout=10):
    until = time.monotonic() + timeout
    while time.monotonic() < until:
        if path.exists():
            return
        if process is not None and process.poll() is not None:
            stdout, stderr = process.communicate()
            raise AssertionError(f"cross-bulk exited early ({process.returncode}): {stdout}{stderr}")
        time.sleep(0.02)
    raise AssertionError(f"timed out waiting for {path}")


def makeconf(path, wrkobjdir, packages, gate, name, sdk_python, sdk_source):
    path.write_text(f"""\
WRKOBJDIR= {wrkobjdir}
WRKDIR= {wrkobjdir}/cat/{name}/work
PACKAGES= {packages}
PKGNAME= demo-1.0
PKGBASE= demo
PKGVERSION_NOREV= 1.0
PKGFILE= {packages}/All/demo-1.0.tgz
NATIVE_PKG_ADD_CMD= {sdk_python.parent.parent}/sbin/pkg_add
PKG_INFO= {sdk_python.parent.parent}/sbin/pkg_info
EMBERBSD_HOST_PYTHON= {sdk_python}
EMBERBSD_SDK_SOURCE= {sdk_source}
TEST_GATE= {gate}
TEST_NAME= {name}
EMBERBSD_NATIVE_TOOLSET_VERIFIED= fixture
""")


def launch(cleanup, root, gate, args, name, work, packages, *, hold=True, native=False):
    state = root / ("state-" + name)
    state.mkdir()
    node = "cat/demo@native" if native else "cat/demo"
    (state / "order").write_text(node + "\n")
    (state / "edges").write_text(f"{node} {node}\n")
    conf = root / ("makeconf-" + name)
    makeconf(conf, work, packages, gate, name, args.host_python, args.sdk_source)
    if not hold:
        (gate / (name + ".release")).touch()
    env = os.environ.copy()
    env.update(BMAKE=str(args.bmake), MAKECONF=str(conf), PKGSRCDIR=str(root / "tree"))
    script = PORTS / "scripts/cross-bulk.sh"
    command = [env.get("CROSS_BULK_SHELL", "/bin/sh"), str(script), "package", node, str(state)]
    process = subprocess.Popen(command, cwd=root, env=env, start_new_session=True,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    cleanup.callback(stop, process)
    if hold:
        wait_for(gate / (name + ".started"), process)
    return process


def finish(process, gate, name):
    (gate / (name + ".release")).touch()
    stdout, stderr = process.communicate(timeout=15)
    return process.returncode, stdout, stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bmake", required=True, type=Path)
    parser.add_argument("--host-python", required=True, type=Path)
    parser.add_argument("--sdk-source", required=True, type=Path)
    args = parser.parse_args()
    if not args.host_python.is_file() or not args.bmake.is_file():
        raise SystemExit("selected bmake and host Python must exist")
    with tempfile.TemporaryDirectory(prefix="cross-bulk-output-lock-") as temporary, ExitStack() as cleanup:
        root = Path(temporary)
        (root / "tree/pkgtools/pkg_install").mkdir(parents=True)
        (root / "tree/cat/demo").mkdir(parents=True)
        (root / "tree/pkgtools/pkg_install/Makefile").write_text("""\
.include "${MAKECONF}"
.PHONY: show-vars show-var
show-vars:
.for variable in ${VARNAMES}
\t@echo '${${variable}}'
.endfor
.if defined(EMBERBSD_NATIVE_TOOLSET_REFRESH) && defined(CROSS_BULK_STAGE_MANIFEST)
show-var:
\t@echo started > ${TEST_GATE}/${TEST_NAME}.started
\t@while [ -d ${TEST_GATE} ] && [ ! -f ${TEST_GATE}/${TEST_NAME}.release ]; do sleep 0.02; done
\t@false
.else
show-var:
\t@echo '${${VARNAME}}'
.endif
""")
        (root / "tree/cat/demo/Makefile").write_text(
            (root / "tree/pkgtools/pkg_install/Makefile").read_text())
        (root / "gate").mkdir()
        gate = root / "gate"
        shared_work = root / "shared-work"
        shared_packages = root / "shared-packages"
        other_packages = root / "other-packages"
        independent_work = root / "independent-work"
        independent_packages = root / "independent-packages"
        for path in (shared_work, shared_packages, other_packages,
                     independent_work, independent_packages):
            path.mkdir()
        work_alias = root / "work-alias"
        work_alias.symlink_to(shared_work, target_is_directory=True)
        start = partial(launch, cleanup, root, gate, args)

        owner = start("owner", shared_work, shared_packages)
        contenders = []
        for name, work, packages in (
                ("alias", work_alias, other_packages),
                ("packages", independent_work, shared_packages)):
            contender = start(name, work, packages, hold=False)
            time.sleep(0.2)
            if contender.poll() is not None:
                stdout, error = contender.communicate()
                raise AssertionError(f"{name} did not wait for shared output: {contender.returncode} {stdout}{error}")
            if (work / "cat" / name).exists():
                raise AssertionError(f"{name} created a work directory before acquiring output locks")
            contenders.append((name, contender))

        # Both must reach the tool probe before either gate opens.
        independent = start("independent", independent_work, independent_packages)
        # A native stage uses the -native package root, even if the selected
        # MAKECONF has the same target PACKAGES as a concurrent build.
        native = start("native", root / "native-work", shared_packages, native=True)
        collision = start("native-as-target", root / "other-work",
                          root / "shared-packages-native", hold=False)
        time.sleep(0.2)
        if collision.poll() is not None:
            stdout, error = collision.communicate()
            raise AssertionError(f"native package output did not wait: {collision.returncode} {stdout}{error}")
        for name, process in (("owner", owner), ("independent", independent), ("native", native)):
            code, _, error = finish(process, gate, name)
            if code != 2:
                raise AssertionError(f"{name} should stop at the tool probe: {code} {error}")
        for name, process in contenders + [("native-as-target", collision)]:
            stdout, error = process.communicate(timeout=15)
            if process.returncode != 2:
                raise AssertionError(f"{name} should run after lock release and stop at the tool probe: "
                                     f"{process.returncode} {stdout}{error}")

        retry = start("retry", work_alias, shared_packages)
        os.killpg(retry.pid, signal.SIGTERM)
        retry.communicate(timeout=10)
        after_signal = start("signal-retry", shared_work, shared_packages)
        code, _, error = finish(after_signal, gate, "signal-retry")
        if code != 2:
            raise AssertionError(f"retry should stop at the tool probe: {code} {error}")
    print("PASS: shared roots, aliases, separate outputs, retry and release after a signal")


if __name__ == "__main__":
    main()
