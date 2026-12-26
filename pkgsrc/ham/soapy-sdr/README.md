# SoapySDR

This recipe updates the shared SoapySDR provider from the canonical export's
0.8.1nb1 to upstream tag `soapy-sdr-0.9.0`, commit `8b0970debaec`.
NetBSD pkgsrc trunk already uses this release. Its source metadata, PLIST,
buildlink, and `patch-CMakeLists.txt` are preserved here. The patch disables
SWIG wrappers, so the package does not add a Python ABI dependency. NetBSD
pkgsrc contributor `adam` added the patch in commit `ee18efab9b25`.

SoapySDR installs plugins under `lib/SoapySDR/modules0.9`.
The `ham/soapyplutosdr` package uses this ABI.
