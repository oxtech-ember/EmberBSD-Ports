# Check installed ROS 2 clients

Build this directory with CMake and the SDK toolchain for the target.
Set `CMAKE_PREFIX_PATH` to the installed target package prefix.
Install the targets and copy the two executables to the EmberBSD system
with the same packages. Use the following commands on the target.

```sh
export AMENT_PREFIX_PATH=/usr/pkg
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export CYCLONEDDS_URI='<CycloneDDS><Domain><General><Interfaces><NetworkInterface name="lo0" /></Interfaces><AllowMulticast>false</AllowMulticast></General></Domain></CycloneDDS>'
roscheck && rosnode
```

Use an active loopback interface with an IPv4 address.
The first test checks names, error reporting, strings and RMW initialization.
The second checks a transform and waits up to 15 seconds for a topic message.
Both programs return zero on success. This test covers one process on one host.
