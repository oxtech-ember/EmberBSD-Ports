# flang package contents

Flang links its own libraries and MLIR statically into its programs
(`BUILD_SHARED_LIBS=OFF`, see the Makefile). The package therefore installs
only what a Fortran build uses: the programs (`flang`, `flang-new`, `bbc`,
`fir-opt`, `tco`, `f18-parse-demo`, `fir-lsp-server`) and
`ISO_Fortran_binding.h` (in `include/flang` and in the Clang resource
directory). `LLVM_INSTALL_TOOLCHAIN_ONLY=ON` leaves out the static flang
libraries (`libFortran*.a`, `libFIR*.a`, about 8.3 GiB in the Darwin host
package), their C++ headers and the `FlangTargets` CMake package: no Ports
package links them, and `lang/flang-rt` builds the runtime from the flang
source. MLIR is a build dependency only (`BUILDLINK_DEPMETHOD.mlir=build`),
so a host that installs a binary flang does not install mlir.

A program that wants to link the flang front-end libraries (for example an
out-of-tree flang plugin) needs its own flang build; none exists in Ports.

`tests/recipe-install.sh CMAKE LLVM_PREFIX MLIR_PREFIX LLVM_PROJECT_SOURCE
NEW_WORK` configures the real flang source with the recipe's arguments and
checks that the install rules install no archive, no flang C++ header and no
Flang CMake package, that the PLIST lists exactly the installed files, and
that MLIR is a build dependency only.
