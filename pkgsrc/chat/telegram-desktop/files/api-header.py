# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
"""Read the distributor identity without evaluating shell or CMake input."""

import os
from pathlib import Path
import re
import stat
import sys
import tempfile


def header(source):
    with os.fdopen(os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
            raise SystemExit("Use a private API file owned by the build user (mode 0600).")
        data = stream.read(1025)
    fields = {}
    for row in data.splitlines():
        name, _, value = row.partition(b"=")
        if name in fields or len(data) > 1024:
            raise SystemExit("Invalid Telegram API file.")
        fields[name] = value
    app = fields.get(b"TELEGRAM_API_ID", b"")
    key = fields.get(b"TELEGRAM_API_HASH", b"")
    if (len(fields) != 2 or not re.fullmatch(rb"[1-9][0-9]{0,9}", app)
            or int(app) > 2147483647 or app == b"17349"
            or not re.fullmatch(rb"[0-9a-fA-F]{32}", key)):
        raise SystemExit("Provide a registered Telegram API ID and hash.")
    return b"#define TDESKTOP_API_ID " + app + b"\n#define TDESKTOP_API_HASH " + key + b"\n"


if __name__ == "__main__":
    source, output, *cache = map(Path, sys.argv[1:])
    content = header(source)
    if output.exists():
        if output.is_symlink() or output.read_bytes() != content:
            raise SystemExit("Clean the client work directory before changing the API identity.")
        if not cache:
            sys.exit(0)
    if cache:
        settings = cache[0].read_bytes()
        if (not re.search(rb"^TDESKTOP_API_TEST:[^=]+=OFF$", settings, re.M)
                or not re.search(rb"^TDESKTOP_PACKAGED_API:[^=]+=ON$", settings, re.M)
                or not output.is_file()):
            raise SystemExit("Rebuild Telegram Desktop with the selected release identity.")
        sys.exit(0)
    with tempfile.NamedTemporaryFile(dir=output.parent, delete_on_close=False) as tmp:
        tmp.write(content)
        tmp.close()
        os.replace(tmp.name, output)
