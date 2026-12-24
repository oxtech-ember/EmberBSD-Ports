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

## Mirror of a new external monitor

`patch-20-mirror-new-output` works with `KWIN_MIRROR_NEW_OUTPUT=1`. KWin then
shows one picture on the built-in panel and one new external monitor. The
monitor is the source and is full. The panel takes the borders.

- A stored setup keeps the choice of the user.
- Without the variable, KWin extends the desktop as before.
- "Mirror screens" in the monitor dialog has the same direction after
  `plasma6-kscreen` `patch-common_osdaction.cpp`.

`mirror-new-output.patch` adds the test to KWin. Apply it with `patch -p1` in
the patched source. Configure with `-DBUILD_TESTING=ON`, build
`testOutputChanges`, then run `testOutputChanges testMirrorNewOutput` in a
guest without a GPU. Outputs are virtual. The test does not check a real GPU
or a cable.
