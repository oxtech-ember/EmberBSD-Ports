# Telegram Desktop

Build the client and the native generators from the same
[7.5.4 source archive](https://github.com/telegramdesktop/tdesktop/releases/tag/v7.5.4).
The shared Makefile and distinfo select the source and patches for both recipes.

## Install the binary package

Check that the signed catalog lists the client for your architecture.
On an enrolled system, run this command as root.

```sh
ember-update install chat/telegram-desktop
```

Start `/usr/pkg/bin/Telegram` as a regular user in a graphical session.

For an SDK sysroot, configure the [target package repository](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/sdk-client-target-packages.md).
Set `config` to that configuration file. The target option selects the base.
The repository configuration selects the package destination.

```sh
ember-sdk --config "$config" install --target aarch64 --package chat/telegram-desktop
```

If the SDK reports a conflict with its recorded LLVM runtime, run
`ember-sdk --config "$config" update --target aarch64` and retry.
Keep the runtime check enabled.

## Build inputs

Use the common Ports export and the SDK for the selected target.
The native `chat/telegram-desktop-codegen` package provides the language,
emoji, style and password dictionary generators. CppGir uses the target GIR
files. The target uses Qt 6, FFmpeg, OpenSSL, tg_owt and tde2e from Ports.

Review the [WebRTC component notices](../../net/tg_owt/files/tg-owt-third-party)
before building from source. If you accept these terms, add
`ACCEPTABLE_LICENSES+= tg-owt-third-party` to the build profile.
WebRTC uses the shared Cisco SFrame and dav1d packages.
The upstream Rust highlighter belongs to the widget helper.
The NetBSD target does not build this helper.
The headers, generators and static libraries stay in the build environment.
The installed client uses the shared libraries from its runtime dependencies.

Use `devel/tdesktop-rust` for speech recognition, language detection, Markdown,
math, animation and wallet bindings. Its single static archive supplies one Rust
runtime. Its pkg-config file supplies the target system libraries. The component
revisions follow the upstream preparation script. The tinylid revision includes
the GPL declaration and has the same C header as the upstream pin.

On NetBSD, the upstream `LINUX` variable selects the Unix desktop sources.
The target OS stays NetBSD. WebRTC uses `WEBRTC_NETBSD`. Upstream enables the
separate widget helper only on Linux, macOS and Windows. Keep its platform
sandbox requirements when adding support for another OS.

## Diagnostics and distribution

Set `TELEGRAM_API_TEST=yes` for a local configure and build check only.
Both install and package targets reject this mode. Run `tests/api-mode.sh`
in the exported package directory with SDK bmake and the selected MAKECONF
to check both guards.

Register a [Telegram API application](https://core.telegram.org/api/obtaining_api_id)
for distribution. The package uses the name **Unofficial Telegram Desktop**
and independent icons under the [API terms](https://core.telegram.org/api/terms).
The desktop ID and URL handlers stay unchanged.

Set `TELEGRAM_API_FILE` in the private build profile to an absolute file path.
Make the file readable only by its owner (mode `0600`). Use two plain lines.
Replace the placeholders with the registered values.

```text
TELEGRAM_API_ID=<decimal ID>
TELEGRAM_API_HASH=<32 hexadecimal digits>
```

The build reads these values without executing the file. It writes a private
header under the work directory. Keep the file and intermediate products
outside Git. The client binary contains the application identity.
Use a clean client work directory when you change identities. Installation
and packaging check the selected identity and the CMake configuration.
Run `tests/api-header.py` with the SDK Python to check input validation.

Check the installed files from this recipe directory. Set `root` to the SDK
sysroot or the root of an installed system. Use the SDK host Python.

```sh
python3.15 tests/installed.py "$root"
```

The check compares the desktop entry, URL handler, D-Bus service and AppStream ID.
It also checks the icons and license notices in the package manifest.

Test the installed client as a regular user in a separate graphical session.
Use a fresh home directory and a private session bus. Keep the test offline
and use no account. Start `Telegram -noupdate` and check that the window
appears. Run `Telegram -quit` from the same session. Wait for the original
process to exit successfully. The second process can return before the first
one exits, especially in an emulated VM.

Check that the bus name `org.telegram.desktop` is free. Activate the service
with `org.freedesktop.DBus.StartServiceByName`. Check that it acquires the
name. Run `gapplication action org.telegram.desktop quit` and check that it
releases the name. Test sign-in and messaging separately with a test account.
