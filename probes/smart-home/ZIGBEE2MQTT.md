# Zigbee2MQTT source probe

Use the [Ports recipe](../../pkgsrc/local-homeautomation/zigbee2mqtt/) for the current target package.
The [source manifest](sources/) fixes the inputs for this standalone check.

For the installed application, run the [target checks](zigbee2mqtt/README.md).
The standalone script requires Node 26.13.0 and
[pnpm 11.26.0](sources/pnpm.tsv) for the pinned archive.
That Node version is outside the engine range of the pinned source.

```sh
NODE=/absolute/common-node/bin/node sh build-zigbee2mqtt.sh \
    /absolute/new-zigbee-work /absolute/archive-cache
NODE=/absolute/common-node/bin/node
"$NODE" test-onboarding.mjs /absolute/new-zigbee-work/source \
    /absolute/new-http-check
```

The archive cache must contain the Zigbee2MQTT and pnpm archives. The script
installs dependencies with `--frozen-lockfile --ignore-scripts`, preserving
the upstream package integrity checks. `--package-import-method=copy`
isolates the later patch from pnpm's content store. It then applies the local
serial patch before running the upstream allowed dependency build scripts.
On NetBSD this script uses GCC 16.2 for native add-ons.
The installed package uses the SDK toolchain and shared Ports modules.

The GitHub archive contains no `.git`. After the upstream build, the script
records `5c0c1c60` in `dist/.hash`, from the actual release commit
`5c0c1c60078e1737c5dee5f8217583bca7610e66`. This makes the application's
version reporting reproducible without inventing Git metadata.

## NetBSD serial adaptation

[`serialport-netbsd-list.patch`](patches/serialport-netbsd-list.patch) adapts
the exact npm package `@serialport/bindings-cpp` 13.0.1. That package ships
compiled JavaScript, so the patch targets its shipped `dist` files. Its C++
implementation already has NetBSD termios/Unix I/O branches.
Use the pseudo-terminal test to check native I/O.

NetBSD selection reuses the existing Unix open/read/write implementation and
enumerates dial-out character nodes. It no longer executes Linux `udevadm`.
The list excludes normal files, symlinks and dial-in aliases. It skips a node
removed during enumeration and reports other filesystem errors.
It never opens ports during discovery or fabricates USB metadata.

NetBSD can retain static device nodes without attached hardware. These are
path candidates only. Coordinator type, actual attachment, custom baud rates
and USB vendor/product discovery remain unverified. An explicitly configured
serial or TCP coordinator still requires a real runtime check.
