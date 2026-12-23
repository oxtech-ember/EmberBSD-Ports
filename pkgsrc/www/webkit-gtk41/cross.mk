# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted), native generators and real target introspection.
CMAKE_CONFIGURE_ARGS+= -DGI_SCANNER_EXE:FILEPATH=${TOOLBASE}/bin/g-ir-scanner
CMAKE_CONFIGURE_ARGS+= -DGI_COMPILER_EXE:FILEPATH=${TOOLBASE}/bin/g-ir-compiler
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
EMBERBSD_GI_MESON_OPTIONS= no
.include "../../devel/gobject-introspection/cross.mk"
CMAKE_CONFIGURE_ARGS+= -DGI_LDD_WRAPPER:FILEPATH=${EMBERBSD_GI_FILESDIR}/elf-needed.sh
CMAKE_CONFIGURE_ARGS+= -DGI_TARGET_GIR_DIR:PATH=${CROSS_DESTDIR}${CROSS_LOCALBASE}/share/gir-1.0

# On amd64 Clang lowers WebKit's 16-byte compare-and-swap to compiler-rt.
# Expose the target -latomic provider to both the probe and the build.
.if ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
.include "../../lang/compiler-rt/buildlink3.mk"
LDFLAGS+= -L${BUILDLINK_PREFIX.compiler-rt}/lib
.endif

pre-configure: emberbsd-webkit-atomic
.PHONY: emberbsd-webkit-atomic
emberbsd-webkit-atomic:
	${RUN}${SETENV} ${CONFIGURE_ENV} ${SH} ${.CURDIR}/../../www/webkit-gtk41/files/check-atomic.sh \
	    ${CROSS_DESTDIR:Q} ${MACHINE_GNU_PLATFORM:Q} \
	    ${TOOLDIR:Q}/bin/${MACHINE_GNU_PLATFORM}-readelf \
	    ${WRKSRC:Q}/Source/cmake/WebKitCompilerFlags.cmake \
	    ${WRAPPER_BINDIR:Q}/c++ --sysroot=${CROSS_DESTDIR:Q} ${CXXFLAGS} ${LDFLAGS}
.endif
