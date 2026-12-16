# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Check the package identity and reject a reused diagnostic build."""

from pathlib import Path
import subprocess
import sys
import tempfile

tool = Path(__file__).resolve().parents[1] / "files/api-header.py"
with tempfile.TemporaryDirectory() as tmp:
    src, out, cache = (Path(tmp) / name for name in ("input", "header", "cache"))

    def check(*extra, ok=False):
        run = subprocess.run([sys.executable, "-IBS", tool, src, out, *extra],
                             capture_output=True)
        assert (run.returncode == 0) == ok
        assert key not in run.stdout + run.stderr

    key = b"fedcba98" * 4
    data = b"TELEGRAM_API_HASH=" + key + b"\nTELEGRAM_API_ID=1234567\n"
    src.write_bytes(data)
    src.chmod(0o644)
    check()
    src.chmod(0o600)
    for bad in (data.replace(b"1234567", b"17349"), data * 2,
                data.replace(key, b"$(command)"), data.replace(key, key[:-1])):
        src.write_bytes(bad)
        check()
    assert not out.exists()
    src.write_bytes(data)
    check(ok=True)
    assert out.stat().st_mode & 0o077 == 0
    assert out.read_bytes() == (b"#define TDESKTOP_API_ID 1234567\n"
                                b"#define TDESKTOP_API_HASH " + key + b"\n")
    cache.write_text("TDESKTOP_API_TEST:BOOL=ON\nTDESKTOP_PACKAGED_API:UNINITIALIZED=OFF\n")
    check(cache)
    cache.write_text("TDESKTOP_API_TEST:BOOL=OFF\nTDESKTOP_PACKAGED_API:UNINITIALIZED=ON\n")
    check(cache, ok=True)
    src.write_bytes(data.replace(b"1234567", b"7654321"))
    check(cache)
    check()
    assert b"1234567" in out.read_bytes()
