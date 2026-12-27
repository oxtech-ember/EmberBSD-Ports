# RTAB-Map map persistence check

Origin: EmberBSD (AI-assisted).

The [local-robotics/rtabmap](../../pkgsrc/local-robotics/rtabmap/Makefile)
recipe sets the package version and dependencies.
Use the [robotics profile](../../profiles/robotics/) to select packages.
The standalone source probes in this directory use their own toolchain and inputs.

## Check the installed package

Follow the [mapping test instructions](../../profiles/robotics/tests/mapping/).
The shared test project uses all three mapping packages.

`mapping-rtabmap-map` writes one analytic RGB-D observation to a temporary
SQLite map, reopens it, and checks that the image and 16-bit metric depth remain
available with depth `2000` mm. See
[mapping/rtabmap-map.cpp](../../profiles/robotics/tests/mapping/rtabmap-map.cpp).

The installed probe contract maps six synthetic views, persists the pose graph,
then localizes a known view despite a supplied 25 cm pose error. It checks a
20 cm corrected position, verifies that an empty observation does not localize,
and ensures read-only localization does not add map nodes. See the
[contract test](tests/contract.cpp)
and [probe test list](tests/CMakeLists.txt).

## Example and limits

The [recorded-map example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/rtabmap-recorded-map)
uses a separately licensed RGB-D recording with supplied poses; it does not
estimate camera motion. The synthetic consumer does not test camera capture,
calibration, autonomous navigation, real-time performance or physical hardware.

See the [validation record](VALIDATION.md),
[source and license provenance](PROVENANCE.md),
and [package license](LICENSE).
