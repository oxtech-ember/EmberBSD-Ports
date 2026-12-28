# SPDX-License-Identifier: BSD-2-Clause
# Origin: Official Domoticz 2026.4 source release; EmberBSD packaging (AI-assisted).
DISTNAME=	domoticz_src_2026.18387
PKGNAME=	domoticz-2026.4
CATEGORIES=	net
MASTER_SITES=	https://github.com/domoticz/domoticz/releases/download/${PKGVERSION_NOREV}/

HOMEPAGE=	https://www.domoticz.com/
COMMENT=	Home automation system
LICENSE=	gnu-gpl-v3

WRKSRC=		${WRKDIR}/domoticz
USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
CMAKE_REQD+=	3.16

CMAKE_INSTALL_PREFIX=	${PREFIX}/lib/domoticz
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DGIT_SUBMODULE=OFF
CMAKE_CONFIGURE_ARGS+=	-DDISABLE_UPDATER=ON
CMAKE_CONFIGURE_ARGS+=	-DUSE_BUILTIN_JSONCPP=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_BUILTIN_MINIZIP=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_BUILTIN_SQLITE=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_BUILTIN_JWTCPP=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_STATIC_BOOST=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_LUA_STATIC=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_STATIC_OPENZWAVE=OFF
CMAKE_CONFIGURE_ARGS+=	-DWITH_OPENZWAVE=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_PYTHON=ON
CMAKE_CONFIGURE_ARGS+=	-DWITH_LIBUSB=OFF
CMAKE_CONFIGURE_ARGS+=	-DINCLUDE_LINUX_I2C=OFF
CMAKE_CONFIGURE_ARGS+=	-DINCLUDE_SPI=OFF
CMAKE_CONFIGURE_ARGS+=	-DBUILD_SHARED_LIBS=OFF

INSTALLATION_DIRS+=	bin share/licenses/domoticz

post-install:
	${INSTALL_DATA} ${WRKSRC}/License.txt ${DESTDIR}${PREFIX}/share/licenses/domoticz/LICENSE
	${SED} -e 's,@PREFIX@,${PREFIX},g' ${FILESDIR}/domoticz.sh.in > ${DESTDIR}${PREFIX}/bin/domoticz
	${CHMOD} 755 ${DESTDIR}${PREFIX}/bin/domoticz

.include "../../archivers/minizip-ng/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../lang/lua55/buildlink3.mk"
.include "../../lang/python315/buildlink3.mk"
.include "../../net/mosquitto/buildlink3.mk"
.include "../../security/jwt-cpp/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../textproc/jsoncpp/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../www/libwebem/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
