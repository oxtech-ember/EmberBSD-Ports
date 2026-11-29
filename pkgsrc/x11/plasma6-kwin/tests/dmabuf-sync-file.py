#!/usr/bin/env python3
"""Check the DMA-BUF sync-file export that the KWin patch uses.

Run as root on the target device: dmabuf-sync-file.py [/dev/dri/card0]
The script creates a dumb buffer, exports it as a DMA-BUF and asks for a
read sync file with DMA_BUF_IOCTL_EXPORT_SYNC_FILE. An idle buffer must give
a valid sync file that poll(2) reports as readable.
"""
import fcntl
import os
import select
import struct
import sys

IOC_INOUT = 0xC0000000


def iowr(group, nr, size):
    return IOC_INOUT | ((size & 0x1FFF) << 16) | (ord(group) << 8) | nr


def readable(fd):
    p = select.poll()
    p.register(fd, select.POLLIN)
    return any(ev & select.POLLIN for _, ev in p.poll(0))


def main():
    card = os.open(sys.argv[1] if len(sys.argv) > 1 else "/dev/dri/card0", os.O_RDWR)
    # struct drm_mode_create_dumb: height, width, bpp, flags, handle, pitch, size
    dumb = bytearray(struct.pack("IIIIIIQ", 64, 64, 32, 0, 0, 0, 0))
    fcntl.ioctl(card, iowr("d", 0xB2, 32), dumb)
    handle = struct.unpack("IIIIIIQ", dumb)[4]
    # struct drm_prime_handle: handle, flags, fd
    prime = bytearray(struct.pack("IIi", handle, os.O_CLOEXEC | os.O_RDWR, -1))
    fcntl.ioctl(card, iowr("d", 0x2D, 12), prime)
    dmabuf = struct.unpack("IIi", prime)[2]
    # struct dma_buf_export_sync_file: flags (DMA_BUF_SYNC_READ), fd
    req = bytearray(struct.pack("Ii", 1, -1))
    fcntl.ioctl(dmabuf, iowr("b", 2, 8), req)
    syncfd = struct.unpack("Ii", req)[1]
    if syncfd < 0 or not readable(syncfd):
        print("FAIL: idle buffer gave no readable sync file", file=sys.stderr)
        return 1
    print("ok: DMA_BUF_IOCTL_EXPORT_SYNC_FILE gives a readable sync file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
