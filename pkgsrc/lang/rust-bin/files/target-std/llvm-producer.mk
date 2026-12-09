# Shared Rust target standard-library producer for the selected LLVM runtime.
# The including package selects a NetBSD CPU or wasm32-wasip1.
.include "${.PARSEDIR}/build-goals.mk"
# The macOS SDK and deployment version are inputs of a Darwin build host only.
.if ${OPSYS} == "Darwin"
_EMBERBSD_RUST_HOST_INPUTS= EMBERBSD_RUST_MACOS_SDK EMBERBSD_RUST_MACOS_MINIMUM
_EMBERBSD_RUST_HOST_ARGS= --macos-sdk ${EMBERBSD_RUST_MACOS_SDK:Q} --macos-minimum ${EMBERBSD_RUST_MACOS_MINIMUM:Q}
.else
_EMBERBSD_RUST_HOST_INPUTS=
_EMBERBSD_RUST_HOST_ARGS=
.endif
.if ${_EMBERBSD_RUST_NEEDS_BUILD_INPUTS} == "yes"
.for var in EMBERBSD_SDK_SOURCE EMBERBSD_RUST_COMPILER_PREFIX EMBERBSD_RUST_TARGET_SYSROOT ${_EMBERBSD_RUST_HOST_INPUTS}
.if empty(${var}:U)
PKG_FAIL_REASON+= "Set ${var} to the selected SDK input."
.endif
.endfor
.endif
BUILD_DEFS+= EMBERBSD_SDK_SOURCE EMBERBSD_RUST_COMPILER_PREFIX EMBERBSD_RUST_TARGET_SYSROOT
BUILD_DEFS+= EMBERBSD_RUST_BOOTSTRAP_PREFIX
BUILD_DEFS+= EMBERBSD_RUST_MACOS_SDK EMBERBSD_RUST_MACOS_MINIMUM EMBERBSD_RUST_BUILD_JOBS
# Optional prepared LLVM runtime stage and the base it was checked against,
# as selected for the cross tools. Without it the sysroot record is used.
BUILD_DEFS+= EMBERBSD_RUST_TARGET_RUNTIME_STAGE EMBERBSD_RUST_TARGET_RUNTIME_BASE
_EMBERBSD_RUST_RUNTIME_ARGS=
.if !empty(EMBERBSD_RUST_TARGET_RUNTIME_STAGE:U)
_EMBERBSD_RUST_RUNTIME_ARGS+= --runtime-stage ${EMBERBSD_RUST_TARGET_RUNTIME_STAGE:Q}
.if !empty(EMBERBSD_RUST_TARGET_RUNTIME_BASE:U)
_EMBERBSD_RUST_RUNTIME_ARGS+= --runtime-base ${EMBERBSD_RUST_TARGET_RUNTIME_BASE:Q}
.endif
.elif !empty(EMBERBSD_RUST_TARGET_RUNTIME_BASE:U)
PKG_FAIL_REASON+= "EMBERBSD_RUST_TARGET_RUNTIME_BASE requires EMBERBSD_RUST_TARGET_RUNTIME_STAGE."
.endif
EMBERBSD_RUST_BUILD_JOBS?= ${MAKE_JOBS:U1}
_EMBERBSD_RUST_BOOTSTRAP_ARGS=
.if !empty(EMBERBSD_RUST_BOOTSTRAP_PREFIX:U)
_EMBERBSD_RUST_BOOTSTRAP_ARGS= --bootstrap-prefix ${EMBERBSD_RUST_BOOTSTRAP_PREFIX:Q}
.endif
.if ${OPSYS} == "Darwin" && ${MACHINE_ARCH} == "aarch64"
RUST_HOST_TRIPLE= aarch64-apple-darwin
.elif ${OPSYS} == "Darwin" && ${MACHINE_ARCH} == "x86_64"
RUST_HOST_TRIPLE= x86_64-apple-darwin
.elif ${OPSYS} == "Linux" && ${MACHINE_ARCH} == "x86_64"
RUST_HOST_TRIPLE= x86_64-unknown-linux-gnu
.else
PKG_FAIL_REASON+= "Unsupported Rust build host"
.endif
.if ${RUST_STD_TARGET} == "amd64"
RUST_TARGET_TRIPLE= x86_64-unknown-netbsd
.elif ${RUST_STD_TARGET} == "aarch64"
RUST_TARGET_TRIPLE= aarch64-unknown-netbsd
.elif ${RUST_STD_TARGET} == "wasm32-wasip1"
RUST_TARGET_TRIPLE= wasm32-wasip1
.else
PKG_FAIL_REASON+= "Unsupported Rust std target"
.endif
_EMBERBSD_RUST_STD_PRODUCER= ${_PKGSRCDIR}/lang/rust-bin/files/target-std/llvm-producer.py
STD_SUBDIR= lib/rustlib/${RUST_TARGET_TRIPLE}
STD_OUTPUT= ${WRKDIR}/dist-extract/rust-std-${PKGVERSION_NOREV}-${RUST_TARGET_TRIPLE}/rust-std-${RUST_TARGET_TRIPLE}/lib/rustlib/${RUST_TARGET_TRIPLE}
STD_DESTINATION= ${DESTDIR}${PREFIX}/${STD_SUBDIR}
GENERATE_PLIST+= cd ${DESTDIR}${PREFIX} && find ${STD_SUBDIR} -type f -print | ${SORT};
INSTALLATION_DIRS= ${STD_SUBDIR} share/licenses/${PKGBASE}

do-build:
	${TOOL_PYTHONBIN} -B ${_EMBERBSD_RUST_STD_PRODUCER:Q} --source ${WRKSRC:Q} --work ${WRKDIR:Q} \
	    --host-prefix ${PREFIX:Q} --compiler-prefix ${EMBERBSD_RUST_COMPILER_PREFIX:Q} \
	    --sysroot ${EMBERBSD_RUST_TARGET_SYSROOT:Q} --sdk-source ${EMBERBSD_SDK_SOURCE:Q} \
	    ${_EMBERBSD_RUST_BOOTSTRAP_ARGS} \
	    ${_EMBERBSD_RUST_HOST_ARGS} \
	    --target ${RUST_STD_TARGET:Q} --jobs ${EMBERBSD_RUST_BUILD_JOBS:Q} \
	    ${_EMBERBSD_RUST_RUNTIME_ARGS}

do-install:
	${CP} -R ${STD_OUTPUT:Q}/lib ${STD_DESTINATION:Q}
	${INSTALL_DATA} ${WRKSRC}/LICENSE-APACHE ${WRKSRC}/LICENSE-MIT ${WRKSRC}/COPYRIGHT \
	    ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}
