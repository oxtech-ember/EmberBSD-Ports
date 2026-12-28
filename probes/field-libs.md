# Test the installed robotics libraries

Use the SDK to install the desired target package in an EmberBSD 11.2 sysroot.
Set `CC` and `CXX` to the SDK target compiler commands and `SYSROOT` to the
target sysroot. Build into a new directory, then copy that directory to an
EmberBSD guest with the same packages installed.

| Target package | Build from the Ports checkout | Run in the copied directory |
| --- | --- | --- |
| [devel/dbcppp](../pkgsrc/devel/dbcppp/) | `sh probes/test-field-libs.sh dbcppp "$SYSROOT/usr/pkg" dbc` | `./consumer signals.dbc kcd_sample.kcd malformed.dbc && ./c-api signals.dbc` |
| [comms/iso14229](../pkgsrc/comms/iso14229/) | `sh probes/test-field-libs.sh iso14229 "$SYSROOT/usr/pkg" uds` | `./uds` |
| [comms/libmodbus](../pkgsrc/comms/libmodbus/) | `sh probes/test-field-libs.sh libmodbus "$SYSROOT/usr/pkg" modbus` | `./probe` |
| [geography/gpsd](../pkgsrc/geography/gpsd/) | `sh probes/test-field-libs.sh gpsd "$SYSROOT/usr/pkg" gps` | `./gpsd-contract /usr/pkg/sbin/gpsd && python3.15 gpsd-serial.py` |

For gpsd set `PKG_CONFIG` to the SDK pkg-config. The probe checks the daemon
version against the installed libgps metadata and exercises loss and recovery
of a simulated position fix. The Python check covers gpsfake serial settings. Run the tests as an unprivileged user.
The Modbus RTU and gpsd tests need a working
`/dev/ptm` and ptyfs. The UDS consumer exchanges segmented messages over an
in-memory CAN transport using the separate [isotp-c package](../pkgsrc/comms/isotp-c/).
The C++ consumer reads both DBC and KCD, using [libxmlmm](../pkgsrc/devel/libxmlmm/)
for KCD. The fixtures exercise message encoding and decoding without a physical bus.
