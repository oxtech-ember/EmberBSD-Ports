# plasma6-kwin checks

`patch-12-netbsd-dmabuf-sync-wait` lets KWin wait for client DMA-BUF fences
on EmberBSD. Without the wait, KWin composites a client buffer before the GPU
completes it. Implicit sync then delays the KWin frame past its vblank.

A Jasper Lake QBOOK15 played a video during desktop switches. 41 % of the
frames after an Xwayland buffer commit were late. 2 % of the other frames
were late.

- `dmabuf-sync-wait.sh KWIN_SOURCE_DIR` checks the patched source. It fails
  on the unpatched source, where the wait is for Linux only.
- `python3.x dmabuf-sync-file.py [/dev/dri/card0]` runs as root on the
  target. It checks that an idle DRM dumb buffer gives a readable sync file
  through `DMA_BUF_IOCTL_EXPORT_SYNC_FILE`. It does not check a pending fence.

The patch does not change `src/backends/drm/drm_buffer.cpp`. That change would
send `IN_FENCE_FD` with every atomic commit, and EmberBSD display drivers do
not have a check for that path yet.
