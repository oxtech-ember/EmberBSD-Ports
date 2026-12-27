# PCL point cloud check

Origin: EmberBSD (AI-assisted).

The [graphics/pcl](../../pkgsrc/graphics/pcl/Makefile)
recipe sets the package version and dependencies.
Use the [robotics profile](../../profiles/robotics/) to select packages.
The standalone source probes in this directory use their own toolchain and inputs.

## Check the installed package

Follow the [mapping test instructions](../../profiles/robotics/tests/mapping/).
The shared test project uses all three mapping packages.

`mapping-pcl-filter` rejects a point beyond the configured range and a NaN
point, keeps four valid points, then checks two voxel centroids at
`(0.2,0.2,0.2)` and `(1.2,0.2,0.2)` within `1e-6`. See
[mapping/pcl-filter.cpp](../../profiles/robotics/tests/mapping/pcl-filter.cpp).

The probe suite also checks ICP recovery of a `0.012` radian rotation and
`(0.04,-0.03,0.02)` translation, plane fitting and empty inputs. See the
[contract tests](tests/CMakeLists.txt)
and [test sources](tests/contract.cpp).

## Example and limits

The [PCL point cloud example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/pcl-cloud)
uses common installed libraries. These synthetic checks do not validate a
camera or LiDAR, calibration, visualization, real-time deadlines or sustained
board operation.

See the [validation record](VALIDATION.md),
[source and license provenance](PROVENANCE.md),
and [package license](LICENSE).
