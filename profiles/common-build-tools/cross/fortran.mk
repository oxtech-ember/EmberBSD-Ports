# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD; late language policy after final option selection.
# GCC's Fortran runtime and intrinsic modules are a separate SDK role.
# Dependency queries need the selected runtime edges before a compiler is
# installed. Defer executable/toolset checks only for compiler-free metadata
# and source-integrity goals; a default build or mixed request still checks.
.include "${PKGSRCDIR}/EMBERBSD-METADATA-GOALS.MK"
.if ${TOOLS_USE_CROSS_COMPILE:Uno:tl} == "yes" && \
    ${EMBERBSD_CROSS_COMPILER_FAMILY:Uclang} == "clang" && \
    ${PKGSRC_COMPILER:[-1]} != "clang"
.error The selected Clang cross profile does not permit a package compiler substitution
.endif
_EMBER_FLANG_MODE=
.if !empty(USE_LANGUAGES:Mfortran) || !empty(USE_LANGUAGES:Mfortran77)
.if ${TOOLS_USE_CROSS_COMPILE:Uno:tl} == "yes"
.if ${EMBERBSD_CROSS_COMPILER_FAMILY:Uclang} == "clang"
_EMBER_FLANG_MODE=cross
.endif
.elif "${EMBERBSD_HOST_COMPILER_FAMILY:U}" == "clang"
# Native dependency recursion builds for the build host. A Clang build uses
# the same host Flang there, never a pkgsrc GCC Fortran.
_EMBER_FLANG_MODE=native
.endif
.endif
.if !empty(_EMBER_FLANG_MODE)
# Host Flang compiles for the target and links the shared Flang-RT, a
# normal runtime dependency like libgfortran: one copy per process.
# The driver searches the lib directory beside its real path, so packages run
# a hard link that has no host library directory beside it.
.if ${_EMBER_FLANG_MODE} == "native" || ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "${PKGSRCDIR}/lang/flang-rt/buildlink3.mk"
.else
# The host script links probes against the target sysroot.
.include "${PKGSRCDIR}/lang/flang-rt/toolchain.mk"
EMBERBSD_TARGET_BUILD_DEPENDS+=${FLANG_RT_API_DEPENDS}:../../lang/flang-rt
.endif
.for _ember_flang_req in ${BUILDLINK_API_DEPENDS.flang-rt:U${FLANG_RT_API_DEPENDS}}
TOOL_DEPENDS+=${_ember_flang_req:S/^flang-rt/flang/}:../../lang/flang
.endfor
.if ${_EMBER_COMPILER_FREE_GOALS} != "yes"
.if empty(EMBERBSD_FLANG:M/*) || !exists(${EMBERBSD_FLANG})
PKG_FAIL_REASON+="EMBERBSD_FLANG must select the build-host Ports flang driver"
.else
.include "${.PARSEDIR}/EMBERBSD-CROSS-FLANG-VERSION.MK"
.if ${_EMBER_FLANG_MODE} == "cross"
_EMBER_FLANG_TRIPLE=${_EMBER_CROSS_TRIPLET}
_EMBER_FLANG_RT=${CROSS_DESTDIR}${CROSS_LOCALBASE}/lib/clang/${_EMBER_FLANG_MAJOR}
_EMBER_FLANG_RESOURCE=${CROSS_DESTDIR}/${_EMBER_TARGET_RUNTIME_PREFIX}/lib/clang/${_EMBER_FLANG_MAJOR}
.else
_EMBER_FLANG_TRIPLE=${MACHINE_GNU_PLATFORM}
_EMBER_FLANG_RT=${LOCALBASE}/lib/clang/${_EMBER_FLANG_MAJOR}
_EMBER_FLANG_RESOURCE=${_EMBER_FLANG_RT}
.endif
.if empty(_EMBER_FLANG_VERSION:M[0-9]*.[0-9]*.[0-9]*) || !exists(${_EMBER_FLANG_RESOURCE})
PKG_FAIL_REASON+="EMBERBSD_FLANG must match the major version of the SDK Clang runtime"
.endif
.if ${_EMBER_FLANG_MODE} == "native"
# The native prefix must already hold its Flang-RT; recursion never builds a
# GCC Fortran in its place.
.if !exists(${_EMBER_FLANG_RT}/finclude/flang/${_EMBER_FLANG_TRIPLE})
PKG_FAIL_REASON+="Install lang/flang-rt into the native prefix before native Fortran"
.endif
_EMBER_FLANG_RT_LIBDIR=${BUILDLINK_DIR}/lib
.elif ${USE_CROSS_COMPILE:Uno:tl} == "yes"
_EMBER_FLANG_RT_LIBDIR=${BUILDLINK_DIR}/lib
.else
# Fake-cross Libtool is a native host script; it links Flang-RT from the
# sysroot but never registers the target package in the native database.
_EMBER_FLANG_RT_LIBDIR=${CROSS_DESTDIR}${CROSS_LOCALBASE}/lib
.if !exists(${_EMBER_FLANG_RT_LIBDIR}/libflang_rt.runtime.so.${_EMBER_FLANG_MAJOR})
PKG_FAIL_REASON+="Install lang/flang-rt into the target sysroot before fake-cross Fortran"
.endif
.endif
# Flang adds -lflang_rt.runtime itself, also to links without the package
# LDFLAGS. The wrappers drop -L directories that buildlink does not know;
# the linker reads this one directly.
CWRAPPERS_APPEND_LINK.f77+=-Wl,-L${_EMBER_FLANG_RT_LIBDIR}
FC=flang
PKG_FC=${WRKDIR}/.flang/bin/flang
override-tools: ${PKG_FC}
# Flang searches beside its executable for target runtimes. Keep the driver
# in a private directory with no host libraries on the target link path.
.if ${NATIVE_OPSYS} == "Darwin"
_EMBER_FLANG_DRIVER=${WRKDIR}/.flang/isolated/bin/flang
# The previous launcher was a hard link with the compiler's own timestamp.
.PHONY: ${PKG_FC} ${_EMBER_FLANG_DRIVER}
${PKG_FC}: ${_EMBER_FLANG_DRIVER}
	${RUN}${MKDIR} ${.TARGET:H:Q}
	${RUN}tmp=${.TARGET:Q}.tmp.$$$$; \
	    trap '${RM} -f "$$tmp"' 0; \
	    ${PRINTF} '%s\n' '#!${SH}' \
	    'export DYLD_FALLBACK_LIBRARY_PATH='${EMBERBSD_FLANG:[*]:H:H:Q:Q}'/lib' \
	    'exec '${_EMBER_FLANG_DRIVER:Q:Q}' "$$@"' > "$$tmp"; \
	    ${CHMOD} +x "$$tmp"; \
	    ${CMP} -s "$$tmp" ${.TARGET:Q} || ${MV} -f "$$tmp" ${.TARGET:Q}
.else
_EMBER_FLANG_DRIVER=${PKG_FC}
.endif
${_EMBER_FLANG_DRIVER}:
	${RUN}${MKDIR} ${.TARGET:H:Q}
# Darwin can report a hard link's most recent name to the dynamic loader,
# even when the installed compiler is invoked through its original prefix.
.if ${NATIVE_OPSYS} == "Darwin"
	${RUN}if [ -f ${.TARGET:Q} ] && [ ! ${.TARGET:Q} -ef ${EMBERBSD_FLANG:Q} ] && \
	    ${CMP} -s ${EMBERBSD_FLANG:Q} ${.TARGET:Q}; then exit 0; fi; \
	    tmp=${.TARGET:Q}.tmp.$$$$; \
	    trap '${RM} -f "$$tmp"' 0; \
	    ${CP} -p ${EMBERBSD_FLANG:Q} "$$tmp"; \
	    ${MV} -f "$$tmp" ${.TARGET:Q}
.else
	${RUN}${LN} -f ${EMBERBSD_FLANG:Q} ${.TARGET:Q} 2>/dev/null || ${CP} -p ${EMBERBSD_FLANG:Q} ${.TARGET:Q}
.endif
_MKPIE_FCFLAGS=${_MKPIE_CFLAGS}
# Flang has no stack protector; compiler.mk passes the C flag to every
# language wrapper.
CWRAPPERS_TRANSFORM.f77+=${_SSP_CFLAGS:@f@rm:${f}@}
.if ${_EMBER_FLANG_MODE} == "cross"
CWRAPPERS_APPEND.f77+=--target=${_EMBER_CROSS_TRIPLET}
.endif
CWRAPPERS_APPEND.f77+=-resource-dir=${_EMBER_FLANG_RESOURCE}
CWRAPPERS_APPEND.f77+=-fintrinsic-modules-path=${_EMBER_FLANG_RT}/finclude/flang/${_EMBER_FLANG_TRIPLE}
.if ${_EMBER_FLANG_MODE} == "native" && ${OPSYS} == "Darwin"
# CMake's Darwin platform gives Fortran the C driver's -install_name, which
# the Flang driver rejects; Flang hands it to the linker instead.
_EMBER_FLANG_DARWIN_SONAME=-Xlinker -install_name -Xlinker
CMAKE_CONFIGURE_ARGS+=-DCMAKE_SHARED_LIBRARY_SONAME_Fortran_FLAG:STRING=${_EMBER_FLANG_DARWIN_SONAME:Q}
.endif
.if ${_EMBER_FLANG_MODE} == "cross"
CWRAPPERS_APPEND_LINK.f77+=-fuse-ld=${LD}
CWRAPPERS_APPEND_LINK.f77+=--rtlib=compiler-rt
CWRAPPERS_APPEND_LINK.f77+=-Wl,-rpath-link,${CROSS_DESTDIR}/usr/lib
CWRAPPERS_APPEND_LINK.f77+=-Wl,-rpath-link,${CROSS_DESTDIR}${CROSS_LOCALBASE}/lib
.endif
.endif # existing driver
.endif # non-metadata
.elif ${TOOLS_USE_CROSS_COMPILE:Uno:tl} == "yes" && \
    (!empty(USE_LANGUAGES:Mfortran) || !empty(USE_LANGUAGES:Mfortran77))
.if ${EMBERBSD_CROSS_COMPILER_FAMILY} != "gcc"
PKG_FAIL_REASON+="The cross compiler family must be clang or gcc for Fortran packages"
.else
FC=${TOOLDIR}/bin/${_EMBER_CROSS_TRIPLET}-gfortran
.if ${_EMBER_COMPILER_FREE_GOALS} != "yes" && !exists(${FC})
PKG_FAIL_REASON+="The selected GCC16 compiler generation has no Fortran frontend"
.endif
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
DEPENDS+=gcc16-fortran-runtime-16.2.0nb1:../../lang/gcc16-fortran-runtime
BUILD_DEPENDS+=gcc16-fortran-devel-16.2.0nb1:../../lang/gcc16-fortran-devel
.endif
# Fake-cross Libtool is a native host script. Its target runtime dependencies
# are checked in the SDK, never registered in the native package database.
_EMBER_FORTRAN_SUPPORT=${CROSS_DESTDIR}/usr/pkg/gcc16/lib/gcc/${_EMBER_CROSS_TRIPLET}/16.2.0
.if ${_EMBER_COMPILER_FREE_GOALS} != "yes"
EMBERBSD_FORTRAN_CAPABILITY?=
EMBERBSD_FORTRAN_PYTHON?=
EMBERBSD_FORTRAN_PORTS_SOURCE?=
.if empty(EMBERBSD_FORTRAN_CAPABILITY:M/*) || empty(EMBERBSD_FORTRAN_PYTHON:M/*) || empty(EMBERBSD_SDK_SOURCE:M/*) || empty(EMBERBSD_FORTRAN_PORTS_SOURCE:M/*)
PKG_FAIL_REASON+="Set absolute Fortran capability, host Python, Ports and explicit SDK source paths"
.else
_EMBER_FORTRAN_ALIASES!=${EMBERBSD_FORTRAN_PYTHON:Q} -I -S -B ${EMBERBSD_FORTRAN_PORTS_SOURCE:Q}/pkgsrc/lang/gcc16-fortran-runtime/files/fortran_target.py --target ${EMBERBSD_CROSS_TARGET:Q} || printf '\n%s\n' invalid-gcc16-fortran-target
.if empty(_EMBER_FORTRAN_ALIASES) || !empty(_EMBER_FORTRAN_ALIASES:Minvalid-gcc16-fortran-target)
PKG_FAIL_REASON+="Cannot obtain the GCC16 Fortran target library contract"
_EMBER_FORTRAN_ALIASES=
.endif
_EMBER_FORTRAN_CHECK!=${EMBERBSD_FORTRAN_PYTHON:Q} -B ${EMBERBSD_FORTRAN_PORTS_SOURCE:Q}/profiles/development-toolchain/cross/check-fortran.py --sdk-source ${EMBERBSD_SDK_SOURCE:Q} --target ${EMBERBSD_CROSS_TARGET:Q} --compiler ${FC:Q} --capability ${EMBERBSD_FORTRAN_CAPABILITY:Q}
.if ${_EMBER_FORTRAN_CHECK:U} != "verified-gcc16-fortran"
PKG_FAIL_REASON+="The selected Fortran frontend does not match its completed capability receipt"
.endif
.endif
.if !exists(${CROSS_DESTDIR}/usr/pkg/gcc16/lib/libgfortran.spec) || \
    !exists(${_EMBER_FORTRAN_SUPPORT}/include/ISO_Fortran_binding.h)
PKG_FAIL_REASON+="Install the verified GCC16 Fortran runtime and SDK roles before cross compilation"
.endif
.for _alias in ${_EMBER_FORTRAN_ALIASES:U}
.if !exists(${CROSS_DESTDIR}/usr/pkg/gcc16/lib/${_alias})
PKG_FAIL_REASON+="Install the verified GCC16 Fortran runtime and SDK roles before cross compilation"
.endif
.endfor
.endif
CWRAPPERS_APPEND.f77+=-B${_EMBER_FORTRAN_SUPPORT}/
CWRAPPERS_APPEND.f77+=-B${CROSS_DESTDIR}/usr/pkg/gcc16/lib/
CWRAPPERS_APPEND.f77+=-fintrinsic-modules-path=${_EMBER_FORTRAN_SUPPORT}/finclude
CWRAPPERS_APPEND.f77+=-Wl,-rpath-link,${CROSS_DESTDIR}/usr/lib
.endif
.endif
