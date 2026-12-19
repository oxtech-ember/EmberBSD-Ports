# Betaflight Configurator

This package builds the [Betaflight App 2026.12.2 web interface](https://github.com/betaflight/betaflight-app/tree/9ed9a74d7091c3e2293f3f89437ae9cf1c62e28a)
from the 10 December 2026 release. The EmberBSD shell uses the system
Electron runtime and Web Serial. The package does not include firmware.

Use the normal Ports fetch and build phases. Select the native SDK Node.js,
npm, bsdtar and @electron/asar tools. Upstream specifies Node.js 24.21.x
or later in the 24.x series. Ports uses its shared Node.js 26 toolchain.

The fetch phase verifies the source archives before it reads the npm lock.
It uses the pinned Leaflet.MultiOptionsPolyline commit from the lock through
a checked source archive. No GitHub SSH access is necessary. npm checks the
registry archives against the lock and skips lifecycle scripts. The build
installs the same dependencies offline, runs Vite and packages the output
with the local Electron shell. The helper extracts the ASAR and compares
each file with its input before it publishes the build output.

The shell permits a second window only for the bundled Receiver MSP page.
This page receives channel data from the main application. Both windows
use the Electron sandbox and have no Node.js integration.

Run the shell tests with the selected native Node.js.

```sh
"$EMBERBSD_HOST_PREFIX/bin/node" tests/serial.cjs
"$EMBERBSD_HOST_PREFIX/bin/node" tests/app-paths.cjs
```

These tests cover mocked Electron events and URL policy. Check the UI,
the serial chooser and the flight controller connection separately.
