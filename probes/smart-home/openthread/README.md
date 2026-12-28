# Check a single-node Thread network

SPDX-License-Identifier: BSD-2-Clause

Origin: AI-assisted.

Use a disposable EmberBSD 11.2 AArch64 VM with no Thread state.
Install `net/ot-br-posix` in the guest. It supplies `otbr-agent` and `ot-ctl`.
The separate `ot-rcp` simulator provides the radio endpoint for this test.

## Build the simulator

Export these variables in the SDK build environment.

| Variable | Directory |
| --- | --- |
| `TOOLBASE` | Native tools with CMake, Ninja, pkg_info and the openthread-source package |
| `SYSROOT` | Target sysroot with the Mbed TLS PSA provider |
| `CROSS_BIN` | Target Clang and Clang++ wrappers |

Run this command from the probe directory.

```sh
sh build-ot-rcp.sh
```

The script uses the same OpenThread sources as the Ports recipe.
It reads the package version from `TOOLBASE/pkgdb` and removes the package revision.
CMake uses `OT_PLATFORM=simulation`, `OT_APP_RCP=ON` and the target libraries.

## Run the check

Copy the executable to `/ot-rcp` in the guest. Copy `otbr-network-check.sh`
to a readable directory. Run the script there as root.

```sh
sh otbr-network-check.sh
```

The script refuses to run with an active agent or an existing `tun0`.
It creates private state, starts the agent and waits for the Leader role.
It registers a route and a service and checks the global Network Data.
After an agent restart it registers both entries again.
It removes the temporary state and the interface that it created.
The script suppresses the network keys and commissioning credentials.

This check does not verify forwarding or discovery from a second node.
Use a physical radio and check ingress filtering before external use.
