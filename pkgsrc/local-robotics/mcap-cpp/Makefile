# SPDX-License-Identifier: MIT
# Origin: EmberBSD (AI-assisted), based on the Foxglove MCAP C++ release.
DISTNAME= mcap-cpp-2.2.0
CATEGORIES= devel
MASTER_SITES= \
	-https://codeload.github.com/foxglove/mcap/tar.gz/refs/tags/releases/cpp/v${PKGVERSION_NOREV}
WRKSRC= ${WRKDIR}/mcap-releases-cpp-v${PKGVERSION_NOREV}/cpp/mcap

HOMEPAGE= https://mcap.dev/
COMMENT= Header-only C++ implementation of the MCAP file format
LICENSE= mit

NO_BUILD= yes
NO_CONFIGURE= yes
NO_ARCH= yes

DEPENDS+= lz4>=1.11.1:../../archivers/lz4
DEPENDS+= zstd>=1.5.7:../../archivers/zstd

INSTALLATION_DIRS+= include/mcap lib/cmake/mcap lib/pkgconfig share/licenses/mcap-cpp

do-install:
	${INSTALL_DATA} ${WRKSRC}/include/mcap/*.hpp ${DESTDIR}${PREFIX}/include/mcap/
	${INSTALL_DATA} ${WRKSRC}/include/mcap/*.inl ${DESTDIR}${PREFIX}/include/mcap/
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/mcap-cpp/LICENSE
	${SED} -e 's,@VERSION@,${PKGVERSION_NOREV},g' ${FILESDIR}/SOURCE > ${DESTDIR}${PREFIX}/share/licenses/mcap-cpp/SOURCE
	${INSTALL_DATA} ${FILESDIR}/mcapConfig.cmake ${DESTDIR}${PREFIX}/lib/cmake/mcap/mcapConfig.cmake
	${SED} -e 's,@VERSION@,${PKGVERSION_NOREV},g' ${FILESDIR}/mcapConfigVersion.cmake > ${DESTDIR}${PREFIX}/lib/cmake/mcap/mcapConfigVersion.cmake
	${SED} -e 's,@VERSION@,${PKGVERSION_NOREV},g' \
	    ${FILESDIR}/mcap-cpp.pc.in > ${DESTDIR}${PREFIX}/lib/pkgconfig/mcap-cpp.pc

.include "../../archivers/lz4/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
