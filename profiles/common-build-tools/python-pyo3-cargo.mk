# SPDX-License-Identifier: BSD-2-Clause
# Cross-build PyO3 extensions from Python wheel backends.
# Use with Maturin or setuptools-rust; backend dependencies belong to the recipe.
.if !defined(EMBERBSD_PYTHON_PYO3_CARGO_MK)
EMBERBSD_PYTHON_PYO3_CARGO_MK:=

# Keep the target Python in the runtime package graph. pyversion.mk adds its
# native tool dependency for cross builds; wheel.mk still runs TOOL_PYTHONBIN.
PYTHON_VERSIONS_ACCEPTED=315
PYTHON_FOR_BUILD_ONLY=no
# Define the Python build and install targets before Cargo sets its defaults.
.include "../../lang/python/wheel.mk"
.include "../../lang/rust/emberbsd-cargo.mk"
# Keep the runtime role after the Cargo helper adds the build interpreter.
PYTHON_FOR_BUILD_ONLY=no

# Both Maturin 1.17 and setuptools-rust 1.14 call Cargo through their backend.
# Use a PATH shim so backend metadata and builds share pkgsrc's offline vendor
# config and the selected native Rust SDK plus target C linker.
_EMBER_PYO3_CARGO_BIN=	${WRKDIR}/.cargo/pyo3-bin
_EMBER_PYO3_CARGO=	${_EMBER_PYO3_CARGO_BIN}/cargo
MAKE_ENV+=	CARGO=${_EMBER_PYO3_CARGO:Q}
MAKE_ENV+=	CARGO_HOME=${WRKDIR:Q}/.cargo CARGO_NET_OFFLINE=true
MAKE_ENV+=	PATH=${_EMBER_PYO3_CARGO_BIN:Q}:${PATH:Q}
MAKE_ENV+=	MATURIN_NO_INSTALL_RUST=1

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
EMBER_CARGO_TARGET?=${RUST_SELECTED_TARGET_TRIPLE}
MAKE_ENV+=	CARGO_BUILD_TARGET=${EMBER_CARGO_TARGET:Q}
MAKE_ENV+=	PYO3_CROSS=1
MAKE_ENV+=	PYO3_CROSS_PYTHON_VERSION=${PYVERSSUFFIX}
MAKE_ENV+=	PYO3_CROSS_PYTHON_IMPLEMENTATION=CPython
# The target Python lives under CROSS_DESTDIR/LOCALBASE during cross builds.
# Its lib/pythonX.Y has _sysconfigdata and lets CFFI find matching headers.
MAKE_ENV+=	PYO3_CROSS_LIB_DIR=${_CROSS_DESTDIR:Q}${LOCALBASE:Q}/lib/python${PYVERSSUFFIX}
.endif

# Keep the caller directory. Python backends can pass relative manifest paths.
pre-configure: emberbsd-pyo3-cargo-wrapper
.PHONY: emberbsd-pyo3-cargo-wrapper
emberbsd-pyo3-cargo-wrapper: ember-cargo-configure
	${RUN} ${MKDIR} ${_EMBER_PYO3_CARGO_BIN:Q}
	${RUN} ${PRINTF} '%s\n' '#!${SH}' \
	    'exec ${TOOL_PYTHONBIN:Q} -B -I -S ${_EMBER_CARGO_HELPER:Q} run --cargo ${EMBER_CARGO_PREFIX:Q}/bin/cargo --config ${EMBER_CARGO_CONFIG:Q} --source . -- "$$@"' \
	    >${_EMBER_PYO3_CARGO:Q}
	${RUN} ${CHMOD} 755 ${_EMBER_PYO3_CARGO:Q}

.endif
