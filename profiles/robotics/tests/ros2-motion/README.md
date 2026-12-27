# Motion contract probe

`ros_motion` builds a one degree-of-freedom Pinocchio model with a unit-mass
prismatic link. It checks forward kinematics at 0.75 m and inverse dynamics
for a 2 m/s^2 acceleration with gravity and velocity set to zero. It then
checks overlapping and separated unit-diameter spheres with FCL.

The program prints one `CHECK-*` line for each successful calculation and
returns nonzero at the first failed condition. CMake installs it to `bin`.
