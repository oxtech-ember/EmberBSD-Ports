# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
# Validate a pinned native rustc before a cross package invokes Cargo.
.if !defined(EMBERBSD_NATIVE_RUST_PROVIDER_MK)
EMBERBSD_NATIVE_RUST_PROVIDER_MK:=

EMBERBSD_NATIVE_RUST_AWK?= ${EMBERBSD_NATIVE_AWK:U${TOOLBASE}/bin/nawk}
EMBERBSD_NATIVE_RUST_HOST_LINKER?= ${EMBERBSD_CROSS_BUILD_CC}

# Graph queries can run before TOOL_DEPENDS is installed. Read only the host
# triple here so the linker variable is ready when the real build parses again.
.if exists(${TOOLBASE}/bin/rustc)
_EMBERBSD_NATIVE_RUST_HOST!= ${TOOLBASE:Q}/bin/rustc -vV 2>/dev/null | \
	${EMBERBSD_NATIVE_RUST_AWK:Q} '/^host: / { print $$2; exit }'
.endif
.if !empty(_EMBERBSD_NATIVE_RUST_HOST) && \
	!empty(_EMBERBSD_NATIVE_RUST_HOST:C/[A-Za-z0-9_-]//g)
_EMBERBSD_NATIVE_RUST_HOST=
.endif
.if !empty(_EMBERBSD_NATIVE_RUST_HOST)
_EMBERBSD_NATIVE_RUST_HOST_KEY= ${_EMBERBSD_NATIVE_RUST_HOST:tu:S/-/_/g}
_EMBERBSD_NATIVE_RUST_TARGET_KEY= ${EMBERBSD_NATIVE_RUST_TARGET:tu:S/-/_/g}
.  if ${_EMBERBSD_NATIVE_RUST_HOST_KEY} != ${_EMBERBSD_NATIVE_RUST_TARGET_KEY}
_EMBERBSD_RUST_HOST_LINKER= ${EMBERBSD_NATIVE_RUST_HOST_LINKER}
.    if !empty(EMBERBSD_HOST_ABI_LDFLAGS:U)
# Cargo accepts one executable here. Let pkgsrc pass the native ABI arguments.
TOOLS_CREATE+= ember-rust-host-linker
TOOLS_PATH.ember-rust-host-linker= ${EMBERBSD_NATIVE_RUST_HOST_LINKER}
TOOLS_ARGS.ember-rust-host-linker= ${EMBERBSD_HOST_ABI_LDFLAGS}
_EMBERBSD_RUST_HOST_LINKER= ${TOOLS_DIR}/bin/ember-rust-host-linker
pre-build: $${_EMBERBSD_RUST_HOST_LINKER}
.    endif
MAKE_ENV+= CARGO_TARGET_${_EMBERBSD_NATIVE_RUST_HOST_KEY}_LINKER=${_EMBERBSD_RUST_HOST_LINKER:Q}
.  endif
.endif

pre-configure: emberbsd-native-rust-provider-check
.PHONY: emberbsd-native-rust-provider-check
emberbsd-native-rust-provider-check:
	${RUN}set -eu; \
	rustc=${TOOLBASE:Q}/bin/rustc; \
	if ! "$$rustc" -vV | ${EMBERBSD_NATIVE_RUST_AWK:Q} \
	    -v version=${EMBERBSD_NATIVE_RUST_VERSION:Q} \
	    -v expected_commit=${EMBERBSD_NATIVE_RUST_COMMIT:Q} \
	    -v expected_host=${_EMBERBSD_NATIVE_RUST_HOST:Q} \
	    '/^release: / { release=$$2 } /^commit-hash: / { commit=$$2 } /^host: / { host=$$2 } \
	     END { if (release != version || commit != expected_commit || host == "" || \
	        host ~ /[^A-Za-z0-9_-]/ || (expected_host != "" && host != expected_host)) exit 1 }'; then \
	    ${ECHO} "Selected native rustc does not match the pinned provider." >&2; exit 1; \
	fi

.endif
