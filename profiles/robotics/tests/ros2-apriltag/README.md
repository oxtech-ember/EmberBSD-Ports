# AprilTag ROS 2 check

Build this CMake project against the target prefix. Install the apriltag-ros package
and the ROS 2 middleware on the target. Run `synthetic_tag_graph` as a regular user.

The executable loads AprilTagNode from the component index. It publishes a synthetic
image and camera calibration. It checks the family, ID, frame names and position
of a 16 cm tag. It returns zero on success. No physical camera is necessary.
