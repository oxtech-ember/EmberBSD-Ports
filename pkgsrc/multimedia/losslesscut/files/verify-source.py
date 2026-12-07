"""Verify the pkgsrc source digest before the cache fetch uses the archive."""

import hashlib
from pathlib import Path
import sys


archive, distinfo = map(Path, sys.argv[1:])
label = f"SHA512 ({archive.name}) = "
with archive.open("rb") as source:
    actual = hashlib.file_digest(source, "sha512").hexdigest()
with distinfo.open(encoding="utf-8") as checksums:
    expected = [line[len(label):].strip() for line in checksums if line.startswith(label)]
if expected != [actual]:
    raise SystemExit(f"{archive}: SHA512 differs from {distinfo}")
