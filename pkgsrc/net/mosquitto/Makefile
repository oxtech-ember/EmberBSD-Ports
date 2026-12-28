# $NetBSD: Makefile,v 1.48 2026/05/14 16:41:48 ryoon Exp $

DISTNAME=	mosquitto-2.1.4
CATEGORIES=	net
MASTER_SITES=	https://mosquitto.org/files/source/

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://mosquitto.org/
COMMENT=	Open Source MQTT broker
LICENSE=	epl-v2.0 OR modified-bsd

USE_LANGUAGES+=		c c++
# Upstream does not document required compiler versions in
# README_compiling.md, but CMakeLists.txt says c99 and c++17
USE_CC_FEATURES=	c99
USE_CXX_FEATURES=	c++17

# \todo File a bug upstream.
LDFLAGS.SunOS+=		-lsocket -lnsl

USE_TOOLS+=		pkg-config

MOSQUITTO_USER=		mosquitto
MOSQUITTO_GROUP=	mosquitto

PKG_USERS=	${MOSQUITTO_USER}:${MOSQUITTO_GROUP}
PKG_GROUPS=	${MOSQUITTO_GROUP}

CONF_FILES=	${PREFIX}/share/examples/mosquitto/mosquitto.conf.example \
		${PKG_SYSCONFDIR}/mosquitto.conf

SUBST_CLASSES+=		paths
SUBST_STAGE.paths=	post-configure
SUBST_MESSAGE.paths=	Substituting paths
SUBST_FILES.paths=	mosquitto.conf
SUBST_VARS.paths=	SSLCERTS VARBASE

RCD_SCRIPTS=	mosquitto
SMF_METHODS=	mosquitto
FILES_SUBST+=	MOSQUITTO_USER=${MOSQUITTO_USER}
FILES_SUBST+=	MOSQUITTO_GROUP=${MOSQUITTO_GROUP}
FILES_SUBST+=	PKG_SYSCONFDIR=${PKG_SYSCONFDIR}
FILES_SUBST+=	VARBASE=${VARBASE}

BUILD_DEFS+=	VARBASE

PTHREAD_AUTO_VARS=	yes
.include "../../mk/pthread.buildlink3.mk"

# As of 2.1.0, cmake is the recommended build system.
.include "../../devel/cmake/build.mk"

CMAKE_CONFIGURE_ARGS+=	-DWITH_BUNDLED_DEPS=no

CMAKE_CONFIGURE_ARGS+=	-DWITH_DOCS=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_LTO=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_HTTP_API=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_CTRL_SHELL=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_EDITLINE=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_PLUGIN_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_PLUGIN_PERSIST_SQLITE=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_SYSTEMD=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_LIBDIR=lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_SYSCONFDIR=${PREFIX}/share/examples

.include "options.mk"

INSTALLATION_DIRS+=	share/licenses/mosquitto

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.txt ${WRKSRC}/edl-v10 ${WRKSRC}/epl-v20 \
	    ${DESTDIR}${PREFIX}/share/licenses/mosquitto

.include "../../textproc/cJSON/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/uthash/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
