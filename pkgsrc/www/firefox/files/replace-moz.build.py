#!/usr/bin/env python3
# Origin: Adapted from the pkgsrc www/firefox replace-moz.build.awk rules.
# EmberBSD contributors (AI-assisted).
"""Extend selected Firefox moz.build Linux conditions to BSD targets."""
import os
from pathlib import Path
import stat
import sys

OS = b' or '.join(b'CONFIG["OS_TARGET"] == "' + name + b'"'
                  for name in (b'Linux', b'NetBSD', b'OpenBSD', b'FreeBSD'))
LINUX = b'CONFIG["OS_TARGET"] == "Linux"'
X11 = b'CONFIG["MOZ_X11"] == "1"'
CPUS = (b'arm', b'aarch64', b'x86', b'x86_64')


def cond(*terms):
    return b'if ' + b' and '.join(terms) + b':'


TOP = {cond(LINUX): cond(OS)}
BOTTOM = {
    b'    DEFINES["WEBRTC_LINUX"] = True':
        b'    if CONFIG["OS_TARGET"] == "Linux":\n'
        b'        DEFINES["WEBRTC_LINUX"] = True\n'
        b'    else:\n        DEFINES["WEBRTC_BSD"] = True',
    b'if not CONFIG["MOZ_DEBUG"] and ' + LINUX + b':':
        b'if not CONFIG["MOZ_DEBUG"] and (' + OS + b'):',
    b'if CONFIG["MOZ_DEBUG"] == "1" and ' + LINUX + b':':
        b'if CONFIG["MOZ_DEBUG"] == "1" and (' + OS + b'):',
}
for name in CPUS:
    c = b'CONFIG["TARGET_CPU"] == "' + name + b'"'
    dest = cond(c, b'(' + OS + b')')
    TOP[cond(c, LINUX)] = dest
    TOP[cond(LINUX, c)] = dest
    xdest = cond(c, X11, b'(' + OS + b')')
    TOP[cond(X11, LINUX, c)] = xdest
    TOP[cond(c, X11, LINUX)] = xdest
TOP[cond(X11, LINUX)] = cond(X11, b'(' + OS + b')')


def transform(data):
    if not data:
        return data
    lines = data.split(b'\n')
    if lines[-1] == b'':
        lines.pop()
    output, skip_bottom = [], False
    for line in lines:
        if line.startswith(b'if CONFIG["OS_TARGET"] == "Android":'):
            skip_bottom = True
            output.append(line)
            continue
        head, sep, tail = line.partition(b':')
        key = head + sep if sep else line
        if key in TOP:
            skip_bottom = False
            line = TOP[key] + tail
        elif not skip_bottom and key in BOTTOM:
            line = BOTTOM[key] + tail
        output.append(line)
    return b'\n'.join(output) + b'\n'


def fail(error):
    raise error


def main(roots):
    if not roots:
        raise SystemExit('usage: replace-moz.build.py ROOT...')
    paths = []
    for root in roots:
        for directory, dirs, names in os.walk(root, onerror=fail):
            if 'moz.build' in names:
                path = Path(directory) / 'moz.build'
                if stat.S_ISREG(path.lstat().st_mode):
                    paths.append(path)
    temps = [Path(str(path) + '.new') for path in paths]
    collision = next((p for p in temps if p.exists() or p.is_symlink()), None)
    if collision:
        raise SystemExit('refusing existing temporary file: ' + str(collision))
    changed = 0
    for path, temp in zip(paths, temps):
        original = path.read_bytes()
        updated = transform(original)
        if updated == original:
            continue
        mode = stat.S_IMODE(path.stat().st_mode)
        output = temp.open('xb')
        try:
            with output:
                output.write(updated)
            os.chmod(temp, mode)
            os.replace(temp, path)
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
        changed += 1
    print(f'processed={len(paths)} changed={changed}')


if __name__ == '__main__':
    main(sys.argv[1:])
