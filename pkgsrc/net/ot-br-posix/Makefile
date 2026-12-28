# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ot-br-posix-2026.12.0
CATEGORIES=	net
MASTER_SITES=	${MASTER_SITE_GITHUB:=openthread/}
GITHUB_PROJECT=	ot-br-posix
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/openthread/ot-br-posix/
COMMENT=	OpenThread border router agent and control client
LICENSE=	modified-bsd

TOOL_DEPENDS+=	openthread-source>=2026.12.0nb1:../../net/openthread
USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
USE_TOOLS+=	pkg-config
CMAKE_CONFIGURE_ARGS+=	-DOTBR_VERSION=${PKGVERSION_NOREV}
CMAKE_CONFIGURE_ARGS+=	-DOTBR_VENDOR_NAME=EmberBSD
# The device supplies radio calibration and regulatory data. Use no sample values.
CMAKE_CONFIGURE_ARGS+=	-DOT_POSIX_FACTORY_CONFIG=${PKG_SYSCONFDIR}/openthread-factory.conf
CMAKE_CONFIGURE_ARGS+=	-DOT_POSIX_PRODUCT_CONFIG=${PKG_SYSCONFDIR}/openthread.conf
CMAKE_CONFIGURE_ARGS+=	-DOTBR_MDNS=openthread
CMAKE_CONFIGURE_ARGS+=	-DOTBR_REST=ON -DOTBR_DBUS=OFF -DOTBR_WEB=OFF
CMAKE_CONFIGURE_ARGS+=	-DOTBR_BORDER_ROUTING=ON -DOTBR_BACKBONE_ROUTER=ON
CMAKE_CONFIGURE_ARGS+=	-DOTBR_TREL=ON -DOTBR_NAT64=ON
CMAKE_CONFIGURE_ARGS+=	-DOT_FIREWALL=OFF -DOTBR_NFTABLES=OFF -DOTBR_PF=OFF
CMAKE_CONFIGURE_ARGS+=	-DOTBR_DOC=OFF -DOTBR_TOOLS=OFF -DBUILD_TESTING=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=OFF -DOT_READLINE=readline
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_WITH_INSTALL_RPATH=ON -DCMAKE_INSTALL_RPATH=${PREFIX}/lib
MAKE_DIRS_PERMS+=	${VARBASE}/lib/thread ${REAL_ROOT_USER} ${REAL_ROOT_GROUP} 0700
INSTALLATION_DIRS+=	sbin share/licenses/ot-br-posix
BUILD_TARGET=	otbr-agent ot-ctl

post-extract:
	${RMDIR} ${WRKSRC:Q}/third_party/openthread/repo
	${LN} -s ${TOOLBASE:Q}/share/openthread-source ${WRKSRC:Q}/third_party/openthread/repo

# The upstream service units and packet filter scripts target other systems.
do-install:
	${INSTALL_PROGRAM} ${WRKSRC:Q}/${CMAKE_BUILD_DIR}/src/agent/otbr-agent ${DESTDIR:Q}${PREFIX:Q}/sbin
	${INSTALL_PROGRAM} ${WRKSRC:Q}/${CMAKE_BUILD_DIR}/third_party/openthread/repo/src/posix/ot-ctl ${DESTDIR:Q}${PREFIX:Q}/sbin
	${INSTALL_DATA} ${WRKSRC:Q}/LICENSE ${DESTDIR:Q}${PREFIX:Q}/share/licenses/ot-br-posix/
	${INSTALL_DATA} ${TOOLBASE:Q}/share/openthread-source/LICENSE ${DESTDIR:Q}${PREFIX:Q}/share/licenses/ot-br-posix/OpenThread

BUILDLINK_API_DEPENDS.mbedtls4+=	mbedtls4>=4.3.0nb1
BUILDLINK_API_DEPENDS.cpp-httplib+=	cpp-httplib>=0.73.0
.include "../../devel/readline/buildlink3.mk"
.include "../../security/mbedtls4/buildlink3.mk"
.include "../../textproc/cJSON/buildlink3.mk"
.include "../../www/cpp-httplib/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
