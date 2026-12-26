# Check the installed OpenCV 5 Python module

Install `graphics/opencv-contrib` and its dependencies, including
`graphics/opencv` and `math/py-numpy`. The contrib package supplies the
single `cv2` module. Use the Python version of that package.

Run this command as a regular user on the target. No display, camera,
network or external image data is necessary.

```sh
LD_BIND_NOW=1 OPENBLAS_NUM_THREADS=1 python3.15 -I -B probes/opencv-python/test-installed.py
```

The test checks the contrib modules and a lossless PNG round trip.
It detects a generated ArUco marker, trains an LBPH recognizer and
checks its prediction. A synthetic stereo pair with parallel cameras
must give a finite disparity matrix and an identity pixel map.
On success, the script prints `CHECK-VISION`, both library versions,
marker ID 11 and label 7.

## Build and coverage

For a cross build, run generators with the host Python and `protoc`.
Use target headers, NumPy and the target extension suffix for `cv2`.
Both recipes use the same OpenCV version and external Protobuf.
See `profiles/common-build-tools/tests/opencv-cv2.sh`,
`opencv-dnn-protobuf.sh` and `numpy-blas-option.py` for the recipe checks.

The AArch64 test uses packages built with Clang and installed in an
EmberBSD 11.2 VM. It covers the installed Python interface. It does
not measure physical camera calibration or run the full upstream suites.
