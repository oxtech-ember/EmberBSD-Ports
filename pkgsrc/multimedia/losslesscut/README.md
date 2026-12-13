# LosslessCut on NetBSD

Build `multimedia/losslesscut` through the normal Ports cross package
command. The fetch step requires native `lang/nodejs` as a bootstrap dependency.
The recipe uses `TOOLBASE/bin/node` and the SDK's `EMBERBSD_CROSS_BUILD_PYTHON` selection.

The fetch phase verifies the pinned source archive and populates a
native-platform Yarn cache from the upstream lockfile. It runs the
upstream Yarn release included in the source archive, with lifecycle
scripts disabled. The build phase uses the cache offline and verifies the
lockfile again with immutable install and checksum checking. The resulting
application archive contains the production JavaScript modules, the
compiled interface, and the translations.

The package launches the separately installed Electron runtime. Its FFmpeg
and FFprobe links point to the commands in the `multimedia/ffmpeg9` package.

The NetBSD preload handles a missing CommonJS argument in the
Electron 45.4.1nb2 renderer. Electron builds that supply the argument
use their normal module wrapper.
The launcher preserves the Blink Worker constructor used by the export
filename generator.
The renderer uses Node's UTF-8 decoder for FFmpeg output that crosses
Electron IPC in resizable buffers.
