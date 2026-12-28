# Robotics on EmberBSD

## Select packages

Use the recipe paths for the components you need. The dependency graph supplies the package names and revisions.
For example, run this command from the Ports root after you order the selected roots.
Set `STATE` to the directory that contains the graph's `packages` file.

```sh
python3 scripts/graph-packages.py "$STATE" local-robotics/openvins local-robotics/rclcpp
```

For [motion planning](tests/p2-motion/), select `math/eigen3`, `devel/orocos-kdl`,
`local-robotics/ruckig`, `local-robotics/ompl` and `local-robotics/osqp`.
Use `local-robotics/fusion` for inertial sensors and `local-robotics/mcap-cpp` for recording.

## Native ROS 2

Select `local-robotics/rclcpp`, `local-robotics/rclc` and `local-robotics/tf2` for the C++ and C clients and transforms.
The recipes use the Lyrical distribution and Cyclone DDS. They install modules under one target prefix.
The [installed consumer](tests/ros2/) checks utilities, C interfaces, transforms and a C++ topic.
The libraries do not start a daemon.

## Estimation and control

Select [OpenVINS](../../pkgsrc/local-robotics/openvins/) for standalone visual-inertial odometry.
It uses the shared Eigen, OpenCV, Ceres and Boost packages.

Select `local-robotics/robot-state-publisher` for URDF transforms and `local-robotics/ros2-control` for controller management.
For a differential drive, select `local-robotics/ros2-controllers`.
It adds the joint state broadcaster and the differential drive controller.
It uses the shared `control-toolbox` and `ros-filters` packages.
The [wheel and scan checks](tests/ros2-drive/) use simulated wheel feedback
and a synthetic point cloud. They require no physical drive.

See the [installed extension checks](tests/ros2-extensions/).
Nav2 provides map services, AMCL localization, costmaps, planning and control.
It also includes the behavior server, velocity smoother and collision monitor.
This configuration disables Groot monitoring. The controller manager uses
standard mutexes where the target lacks priority inheritance.
This port makes no hard real-time guarantee.

Select `local-robotics/robot-localization` for sensor fusion and `local-robotics/nav2` for navigation.
The message packages install their distribution notices in `share/licenses`.
EmberBSD uses [BSD-3-Clause for geographic_msgs](../../pkgsrc/local-robotics/geographic-msgs/files/LICENSE)
and [BSD-2-Clause for map_msgs](../../pkgsrc/local-robotics/navigation-msgs/files/LICENSE).

## Manipulation and visual tags

Select only the components that your program uses.

| Task | Recipe | Installed check |
| --- | --- | --- |
| Kinematics and inverse dynamics | `local-robotics/pinocchio` | [Prismatic joint](tests/ros2-motion/) |
| Collision and separation | `local-robotics/fcl` | [Sphere pairs](tests/ros2-motion/) |
| Geometry, meshes and robot descriptions | `local-robotics/geometric-shapes`, `local-robotics/srdfdom`, `devel/bullet`, `local-robotics/octomap-msgs` | [Model and occupancy map](tests/ros2-models/) |
| Detection from C | `local-robotics/apriltag` | [Synthetic tag](tests/ros2-apriltag/) |
| Detection and pose in ROS 2 | `local-robotics/apriltag-ros` | [Image, camera calibration and transforms](tests/ros2-apriltag/) |
| Behavior tree actions | `local-robotics/behaviortree-ros2` | [Action server and client](tests/ros2-behavior/) |

For manipulation, select `local-robotics/moveit2`. It builds the planning scene,
kinematics, the occupancy map monitor, the OMPL planner and the `move_group` server.
The [planning check](tests/ros2-planning/) uses an in-process robot model.
Start the server separately if an application uses its ROS 2 interfaces.

For execution, add `local-robotics/ros2-controllers`. The package provides
joint trajectory and parallel gripper controllers. MoveIt provides the simple
controller manager, ros2_control integration, the planning interface and Servo.
The [execution check](tests/ros2-execution/) plans a path, executes it through
the trajectory action and cancels a return motion after it receives feedback.

For persistent scenes, add `local-robotics/warehouse-ros-sqlite`.
Set `warehouse_plugin` to `warehouse_ros_sqlite::DatabaseConnection` and
`warehouse_host` to a writable database file. The [storage check](tests/ros2-warehouse/)
reopens the file and retrieves a planning scene. The backend is optional.

The [upstream manifest](https://github.com/wg-perception/object_recognition_msgs/blob/2.0.0/package.xml)
declares BSD. EmberBSD distributes the object recognition interfaces under
[BSD-3-Clause](../../pkgsrc/local-robotics/object-recognition-msgs/files/LICENSE).

Use the [ROS 2 middleware setup](tests/ros2/) for the ROS 2 nodes.
The checks use synthetic data. They do not drive motors or require a camera.

## Mapping and sensor data

Select only the packages that your application uses.

| Task | Recipe paths |
| --- | --- |
| Estimate poses with a factor graph | `local-robotics/gtsam` |
| Filter and register point clouds | `graphics/pcl` |
| Build and reopen an RGB-D map without a desktop | `local-robotics/rtabmap` |
| Convert ROS images and use the raw image transport | `local-robotics/cv-bridge`, `local-robotics/image-transport` |
| Use calibrated camera models | `local-robotics/image-geometry` |
| Rectify images and convert depth to XYZ | `local-robotics/depth-image-proc` |
| Project a cloud onto a planar scan or convert a scan to a cloud | `local-robotics/pointcloud-to-laserscan` |
| Convert, transform and filter ROS point clouds | `local-robotics/pcl-ros` |
| Synchronize sensors, estimate odometry and build a map | `local-robotics/rtabmap-ros` |
| Record and read MCAP data with ROS 2 C++ | `local-robotics/rosbag2-cpp`, `local-robotics/rosbag2-storage-mcap` |

Select `depth-image-proc` and `rtabmap-ros` for the complete perception path.
Their dependencies supply the camera models, image processing and PCL components.
Use `image-proc` alone for debayering, rectification, resizing or marker detection.
Use `pcl-conversions` alone to convert between ROS and PCL data types.

Start native nodes directly or load the components from the ament index.
For example, start the XYZ node on a target with the default package prefix.

```sh
export AMENT_PREFIX_PATH=/usr/pkg
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
/usr/pkg/lib/depth_image_proc/point_cloud_xyz_node
```

Publish rectified depth on `image_rect` and calibration on `camera_info` with matching timestamps.
Subscribe to `points` to start conversion.
For scan mapping, feed `scan_cloud` and matching `odom` messages to the SLAM component.
Provide the transform from the sensor frame to the base frame.
See the [perception and SLAM checks](tests/perception/) for working examples.

The native RTAB-Map package includes RGB-D, stereo and ICP odometry.
It has no GUI, Python launcher or Nav2 integration.

RTAB-Map uses GTSAM, PCL and OpenCV from Ports.
GTSAM uses Spectra and the CCOLAMD subset of SuiteSparse.
See the [mapping checks](tests/mapping/) for installed CMake consumers.

Set `rosbag2_storage::StorageOptions::storage_id` to `mcap`.
The MCAP plugin uses the shared header package and the LZ4 and Zstandard libraries.
The [ROS 2 data checks](tests/ros2-data/) use the native C++ API.
These packages do not install the Python bindings or the `ros2 bag` CLI.

## Zenoh-Pico bridge

This profile packages Zenoh-Pico from the [canonical recipe](../../pkgsrc/local-robotics/zenoh-pico).
The recipe owns the selected release.
The [independent Examples scenario](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/zenoh-ros2)
connects a simulated C controller to typed ROS 2 Jazzy messages on Ubuntu 24.04.
This bridge scenario uses only Zenoh-Pico on the EmberBSD controller.

The package provides the shared C library, headers, CMake and pkg-config
metadata, upstream license/notice and an installed provenance file. It does
not start a daemon. The example uses a TCP client-to-peer connection without
a separate router. Its ROS bridge uses `rclcpp` with `rmw_fastrtps_cpp`;
it does not emulate `rmw_zenoh` discovery or serialization.

## Additional native libraries

[OpenCV source probe](../../probes/robotics-foundations/README.md)
passed native installed-consumer checks for CPU vision. The current OpenCV, Eigen
and gpsd packages are owned by the `graphics/opencv`, `math/eigen3` and
`geography/gpsd` recipes. The probe remains a separate historical source check
with a local AArch64 CPU-detection patch. Physical camera
and receiver support is not established by these tests.

## Source and patches

- Upstream source, selected release, revision and checksums are recorded by the [canonical recipe](../../pkgsrc/local-robotics/zenoh-pico).
- The original tests used pkgsrc `fff4deb639a1a640476203c80f752fb77b6cb14b` (`pkgsrc-2026Q3`).
- Upstream BSD platform implementation; no new OS abstraction is introduced.
- The test harness uses explicit build parallelism because BSD make rejects
  the original bare `-j`. Its nested shared-library test selects its own library
  when pkgsrc suppresses build RPATH.
- The POSIX runtime patch applies the existing socket timeout to TCP sends
  on both outgoing and accepted sockets. DROP congestion control alone only
  avoids transmit-lock waiting. Examples includes filled-buffer regressions
  for both paths, with an independent two-second alarm.
- Local patches are AI-assisted, not submitted or accepted upstream.

Zenoh-Pico is dual-licensed EPL-2.0 OR Apache-2.0. The recipe selects the
Apache-2.0 alternative recognized by pkgsrc and preserves upstream notices.
No stable EmberBSD SDK ABI is promised by this third-party library package.
The example requires the exact selected version on both endpoints.

## Native build

On the target OS/architecture, install the C toolchain, Git, CMake, Ninja,
Bash and pkg_tools. pkgsrc resolves missing dependencies normally. The build
uses CMake/C; it does not require project-owned Python tooling.

```sh
git clone https://github.com/oxtech-ember/EmberBSD-Ports.git
cd EmberBSD-Ports
git submodule update --init --depth 1 upstream/pkgsrc
work=/var/tmp/ember-robotics-build
mkdir "$work"
# Provide a verified source-data export at "$work/pkgsrc". See the root README.
mkdir "$work/work" "$work/distfiles" "$work/packages"
cat > "$work/mk.conf" <<CONF
.if defined(BSD_PKG_MK)
WRKOBJDIR= $work/work
DISTDIR= $work/distfiles
PACKAGES= $work/packages
MAKE_JOBS= 2
CMAKE_GENERATOR= ninja
.endif
CONF
make -C "$work/pkgsrc/local-robotics/zenoh-pico" \
  MAKECONF="$work/mk.conf" package
make -C "$work/pkgsrc/local-robotics/zenoh-pico" \
  MAKECONF="$work/mk.conf" test
```

Use an absolute unused directory without whitespace. The export helper adds
all local categories, including `local-ai` and `local-robotics`. It rejects an
existing destination, an unexpected submodule revision or an upstream category
collision. Keep settings in `mk.conf` so dependency builds retain them.
The recipe's test target selects its build library through `LD_LIBRARY_PATH`.
Run tests on an otherwise idle guest with an active loopback interface. The
suite runs serially because upstream timing assertions have narrow tolerances.

## Install, check and remove

Set `STATE` to the retained SDK selected-build state. It must contain this
recipe in its package graph. An isolated installation uses the ordinary tools:

```sh
set -eu
STATE=/absolute/selected-build-state
mkdir "$work/runtime" "$work/pkgdb"
python3.15 -B scripts/graph-packages.py "$STATE" local-robotics/zenoh-pico > "$work/zenoh-packages"
read -r PKGPATH PKGNAME < "$work/zenoh-packages"
test "$PKGPATH" = local-robotics/zenoh-pico && test -n "$PKGNAME"
pkg_add -K "$work/pkgdb" -p "$work/runtime" \
  "$work/packages/All/$PKGNAME.tgz"
pkg_admin -K "$work/pkgdb" check zenoh-pico
```

Use `$work/runtime` as the example's `CMAKE_PREFIX_PATH` and its `lib` directory
in `LD_LIBRARY_PATH`. Remove the test installation with:

```sh
pkg_delete -K "$work/pkgdb" "$PKGNAME"
```

For system installation, an administrator uses `pkg_add` without the private
prefix/database flags. The default prefix is `/usr/pkg`. Packages must match
the target OS and architecture. This profile does not publish a signed pkgin
channel or install a controller service.

## Validation boundary

Historical validation of the then-selected 1.10.1 package on 2026-10-06: QEMU/HVF
AArch64, EmberBSD EMBER64 kernel at
`b4f718dabd085ed117a24f84d8558e4a43091dc0`, NetBSD 11.0 userland, one
virtual CPU and 2 GiB RAM. GCC 12.5.0, CMake 4.3.3 and Ninja 1.13.2.
That recipe revision passed all 42 upstream tests (111.14 seconds). The installed
package passed the protocol and both TCP send-timeout tests, removal,
reinstallation and `pkg_admin check` (188 files). Binary package SHA256:
`4b61b479310bee4d15526e97b612201dc7ce3d6f7129e52644b156a27c06cabd`.

The installed EmberBSD controller also passed the complete ROS exchange and
reconnection scenario against a separate Ubuntu 24.04.5 AArch64 / Jazzy VM.
That host used rclcpp 28.1.22 and rmw_fastrtps_cpp 8.4.4. The accepted-command
count went from 0 to 1 before the pause and to 2 after recovery; rejected
commands did not increment it. A missing peer separately produced failure
without a `SUCCESS` marker. No physical board was used.

The companion example checks serialization, rejection of stale/duplicate
commands, real ROS topic discovery and typed messages, acknowledgements and
state changes. Its reconnection test stalls the bridge for 22 seconds, resumes
the same process and requires fresh telemetry and a newly accepted command.
An old command must remain rejected. Publication success is not execution proof.

The demonstration uses simulated devices. It does not establish physical
sensor/actuator support, a multi-board analysis pipeline, real-time guarantees,
authentication/TLS, physical cable-disconnection recovery, other ROS
configurations or automatic Zenoh discovery. See Examples for the exact
message contract, QoS, test invocation and limits.
