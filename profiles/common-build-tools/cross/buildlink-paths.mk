# SPDX-License-Identifier: BSD-2-Clause
# Map header diagnostics to installed paths. With CCACHE_BASEDIR, Clang
# can see a relative include directory from each CMake subdirectory.
.if ${USE_CROSS_COMPILE:U:tl} == "yes"
.for _dir in .buildlink ../.buildlink ../../.buildlink ../../../.buildlink ../../../../.buildlink
CXXFLAGS+=	-fmacro-prefix-map=${_dir}=${PREFIX}
.endfor
CXXFLAGS+=	-fmacro-prefix-map=${BUILDLINK_DIR}=${PREFIX}
.endif
