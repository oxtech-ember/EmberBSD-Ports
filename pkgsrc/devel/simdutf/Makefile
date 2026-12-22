# $NetBSD$
DISTNAME= simdutf-9.6.0
CATEGORIES= devel
MASTER_SITES= ${MASTER_SITE_GITHUB:=simdutf/}
GITHUB_TAG= v${PKGVERSION_NOREV}
HOMEPAGE= https://github.com/simdutf/simdutf
COMMENT= SIMD-accelerated Unicode and base64
LICENSE= mit
USE_LANGUAGES= c c++
USE_CXX_FEATURES= c++20
CMAKE_CONFIGURE_ARGS+= -DBUILD_SHARED_LIBS=ON -DSIMDUTF_TESTS=ON -DSIMDUTF_CXX_STANDARD=20 -DSIMDUTF_ATOMIC_BASE64_TESTS=ON
BUILDLINK_PASSTHRU_RPATHDIRS+= ${WRKDIR}/${DISTNAME}/cmake-pkgsrc-build/src
# Build package payload targets. Build test binaries when tests run.
BUILD_TARGET= simdutf sutf fastbase64
TEST_TARGET= test
.include "../../mk/bsd.prefs.mk"
.include "../../mk/emberbsd-native-cxx-runtime.mk"
SIMDUTF_ABI= 40
.if ${OPSYS} == "Darwin"
SIMDUTF_LIB= libsimdutf.dylib
SIMDUTF_SOVERSION= libsimdutf.${SIMDUTF_ABI}.dylib
SIMDUTF_VERSIONED= libsimdutf.${SIMDUTF_ABI}.0.0.dylib
.else
SIMDUTF_LIB= libsimdutf.so
SIMDUTF_SOVERSION= libsimdutf.so.${SIMDUTF_ABI}
SIMDUTF_VERSIONED= libsimdutf.so.${SIMDUTF_ABI}.0.0
.endif
PLIST_SUBST+= SIMDUTF_LIB=${SIMDUTF_LIB} SIMDUTF_SOVERSION=${SIMDUTF_SOVERSION} SIMDUTF_VERSIONED=${SIMDUTF_VERSIONED}
GENERATE_PLIST+= cd ${DESTDIR}${PREFIX}; ${FIND} lib/cmake/simdutf -name "simdutfTargets-*.cmake" -type f -print | ${SORT};
.include "../../devel/cmake/build.mk"
PYTHON_FOR_BUILD_ONLY= tool
.include "../../lang/python/tool.mk"
.PHONY: simdutf-test-build
simdutf-test-build:
.for d in ${TEST_DIRS}
	${RUN} cd ${WRKSRC}/${CONFIGURE_DIR}/${CMAKE_BUILD_DIR}/${d} && \
	    ${SETENV} ${MAKE_ENV} ${_CMAKE_BUILD_TOOL} ${CMAKE_BUILD_ARGS} all
.endfor
pre-test: simdutf-test-build
.include "../../mk/bsd.pkg.mk"
