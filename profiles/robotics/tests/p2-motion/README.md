# P2 motion integration check

This small consumer checks Eigen, Orocos KDL, OMPL, OSQP and Ruckig from one
installed package prefix. CMake gets the OMPL include path and its Eigen
dependency from the installed `ompl.pc` metadata. The check does not pin an
OMPL release or include-directory suffix.

Build with the SDK C++ compiler, target sysroot and installed target prefix:

```sh
sh build.sh \
  --prefix /absolute/target/usr/pkg \
  --sysroot /absolute/target-sysroot \
  --cxx /absolute/sdk/bin/aarch64--netbsd-clang++ \
  --output /absolute/work/p2-motion-check
```

The script reads `ompl.pc` and `orocos-kdl.pc` from the selected prefix. It
uses only that prefix for package metadata and library lookup. Run the output
on the matching EmberBSD target. A successful run prints
`CHECK-MOTION Eigen KDL OMPL OSQP Ruckig`.
