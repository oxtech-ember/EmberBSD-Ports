# Optional device profiles

Select a profile for the target architecture in the [SDK client](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/bootstrap-client.md).
Each profile is a list of package roots. The release catalog selects the
packages and their shared dependencies. The default SDK remains unchanged.

```sh
ember-sdk show --target aarch64 --set gateway
ember-sdk plan --target aarch64 --set gateway
ember-sdk install --target aarch64 --set gateway
```

Use `--target` for a fresh SDK-managed sysroot. With an existing build
configuration, use its configured target and omit `--target` on `plan` and
`install` as described in [target packages](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/sdk-client-target-packages.md).
Installation populates the target sysroot. Running an application or enabling
a service on a device is a separate step.

| Profile | How to use it on the target |
| --- | --- |
| [gateway](../../profiles/package-sets/gateway.txt) | Run `sh /usr/pkg/share/examples/ember-gateway/prepare.sh vioif0 vioif1 lab`. Review the generated NPF, DHCP and DNS files before using them. See the [two-network example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/network/gateway). |
| [wall-panel](../../profiles/package-sets/wall-panel.txt) | Start `ember-panel` in a graphical session with a local MQTT broker. See [topics and payloads](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/desktop/ember-panel). |
| [voice-assistant](../../profiles/package-sets/voice-assistant.txt) | Supply a [local multilingual model](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/ai/ember-voice), then run `ember-voice --model /path/to/ggml-base.bin --record 8`. |
| [mobile](../../profiles/package-sets/mobile.txt) | Select Plasma Mobile in the session chooser. The set includes the Plasma on-screen keyboard. |
| [tv](../../profiles/package-sets/tv.txt) | Select Plasma Bigscreen in the session chooser. The set includes its on-screen keyboard. The WebEngine viewer and controller are disabled in this build. |

On EmberBSD the two Plasma shells open `ember-wifi --show` for Wi-Fi settings.
They omit controls that require Plasma NetworkManager or ModemManager.
The graphical profiles require a working display and input stack. For a
standalone WebAssembly interpreter select `--package lang/wamr`. The
[decoder test](../../pkgsrc/lang/wamr/tests/vm.test) exercises the shared
runtime with a valid module and checks rejection of an invalid one.


## Virtual Wayland check

In a disposable AArch64 guest, add `wayland/labwc`, `sysutils/dbus` and
`devel/qt6-qttools` for the test. Initialize D-Bus with `dbus-uuidgen --ensure`
as root. EmberBSD shared memory requires a sticky, world-writable tmpfs
on `/var/shm`. In a minimal guest without that mount, prepare it once as root.

```sh
mkdir -p /var/shm
mount_tmpfs -m 1777 -s ram%25 tmpfs /var/shm
```

Run the checks from a regular account with a writable temporary directory.

```sh
sh virtual-session.sh mobile
sh virtual-session.sh tv
```

The check starts a private D-Bus session and a software-rendered Wayland
output. It checks the shell ID, an active KDE activity and the selected home screen
(Folio or Bigscreen), then opens the native Wi-Fi manager. A device test
still needs KWin, accelerated graphics and physical input.

To isolate display discovery, build [output-order.cpp](output-order.cpp)
with the target C++ compiler, Qt 6 Gui and Core, and `libkworkspace6`. Add
the target's `include/kworkspace6` to the include path. Start the resulting
program as a Labwc session with `WLR_BACKENDS=headless`,
`WLR_HEADLESS_OUTPUTS=2`, `WLR_RENDERER=pixman` and `QT_QPA_PLATFORM=wayland`.
It requires two named outputs and compares their order with Qt's.
