# GTSAM mapping check

Origin: EmberBSD (AI-assisted).

The [local-robotics/gtsam](../../pkgsrc/local-robotics/gtsam/Makefile)
recipe sets the package version and dependencies.
Use the [robotics profile](../../profiles/robotics/) to select packages.
The standalone source probes in this directory use their own toolchain and inputs.

## Check the installed package

Follow the [mapping test instructions](../../profiles/robotics/tests/mapping/).
The shared test project uses all three mapping packages.

`mapping-pose2` solves a three-pose path with a prior and two relative
measurements. It must recover `(0,0,0)`, `(1,0,0)` and `(1,1,pi/2)` within
`1e-7`, with graph error at most `1e-12`. The source is in
[mapping/pose2.cpp](../../profiles/robotics/tests/mapping/pose2.cpp).

The installed probe suite also covers linear fusion, an underconstrained graph
and a missing state in [tests/contract.cpp](tests/contract.cpp).
Its independent linear answer is `(1/3, 8/3)` with cost `1/6`.

## Example and limits

The [GTSAM graph example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/gtsam-graph)
writes initial and optimized states to CSV and checks the result independently.
The checks use synthetic CPU graphs. They do not test real sensors, navigation,
physical hardware or real-time deadlines.

See the [probe tests](tests/CMakeLists.txt),
[validation record](VALIDATION.md),
[source and license provenance](PROVENANCE.md),
and [package license](LICENSE).
