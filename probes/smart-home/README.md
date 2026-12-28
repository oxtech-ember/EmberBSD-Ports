# Smart home on EmberBSD

Install the applications and their dependencies from the same target catalog.
The package recipes select the source versions. Run the following checks in
an isolated EmberBSD 11.2 AArch64 guest. Use a new data directory for each test.

| Application | Recipe | Test |
| --- | --- | --- |
| Mosquitto | [Broker and clients](../../pkgsrc/net/mosquitto/) | [MQTT, authentication, TLS, persistence and boot](../mosquitto/README.md) |
| Domoticz | [Controller](../../pkgsrc/local-homeautomation/domoticz/) | [Web UI, sensor, automation and restart](test-domoticz.sh) |
| Zigbee2MQTT | [Bridge](../../pkgsrc/local-homeautomation/zigbee2mqtt/) | [Node.js, MQTT, serial ports and onboarding](zigbee2mqtt/README.md) |
| OpenThread Border Router | [Agent and control client](../../pkgsrc/net/ot-br-posix/) | [IPv6 multicast](test-otbr-multicast.c) and [simulated radio](openthread/README.md) |
| Home Assistant Core | [Controller](../../pkgsrc/local-homeautomation/home-assistant/) | [Setup, authentication, MQTT and history](home-assistant/README.md) |

## Test the installation

Run the [Node.js check](test-node.cjs) with the target runtime and headers.
It checks the target architecture, the module ABI, public configuration and zlib.

Build the [yyjson test](test-yyjson-reader.c) with the target compiler and
link it with `-lyyjson` from the target sysroot. Run it in the guest.
It checks the shared reader, an allocation pool and the nesting limit.

On an isolated test system, install Domoticz, Mosquitto with its clients,
Python and curl. Run `sh test-domoticz.sh` as an unprivileged user.
The test uses temporary data, local ports 18080 and 18883, and the normal
first-run setup. It checks a virtual sensor, Lua and Python automation,
an MQTT update and persistence across a restart.

Compile `test-otbr-multicast.c` with the target C compiler. Run the program
as an unprivileged user on the target. It checks IPv6 multicast membership
on the loopback interface. A radio is not required for this check.

Use a trusted, locally attached Thread radio. The host sends the MAC keys to
the coprocessor over Spinel. Keep the radio transport private.
When the device requires calibration, supply `openthread-factory.conf` and
`openthread.conf` in the package configuration directory.
Use data from the device manufacturer. The example values are not calibration data.

## Shared dependencies

Use the SDK Clang toolchain and the C++ runtime from the target sysroot.
The [Node.js recipe](../../pkgsrc/lang/nodejs/) supplies the runtime and headers
for the serial port and Unix datagram modules. Ports installs the JavaScript
modules. You can start the bridge without running npm or pnpm.

Mosquitto and OTBR use [cJSON](../../pkgsrc/textproc/cJSON/). Domoticz uses
the shared web server library, SQLite, Lua and Python. Use the same
[Python](../../pkgsrc/lang/python315/) for Home Assistant. Its Rust extensions
use the SDK Cargo configuration and the Python headers from the target sysroot.

A serial port list and a pseudo-terminal test check the driver interface.
Use a known coordinator and a device to verify Zigbee pairing. Use a Thread
radio or the upstream simulator to verify network formation. Check IPv6
forwarding and the ingress policy separately.

## Reproduce the source probes

The [source manifests](sources) pin the inputs for standalone probes.
Their versions apply only to those probes. Use the recipes above for package builds.
The preparation script verifies each archive before extraction.
Keep downloaded files outside this repository.

```sh
sh prepare.sh domoticz /absolute/new-domoticz /absolute/archive-cache
sh prepare.sh home-assistant /absolute/new-ha /absolute/archive-cache
sh test-prepare.sh /absolute/archive-cache /absolute/new-contract-work
```

Use a new absolute work directory. Supply the archive cache as the final
argument to reuse local downloads. See the [Zigbee2MQTT](ZIGBEE2MQTT.md),
[Home Assistant](HOME-ASSISTANT.md) and [OTBR](OTBR.md) source probes.
