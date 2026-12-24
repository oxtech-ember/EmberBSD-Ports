# $NetBSD$
DISTNAME= libsrtp-2.8.3
CATEGORIES= security
MASTER_SITES= ${MASTER_SITE_GITHUB:=cisco/}
GITHUB_TAG= v${PKGVERSION_NOREV}
HOMEPAGE= https://github.com/cisco/libsrtp/
COMMENT= Secure real-time transport protocol library
LICENSE= modified-bsd

USE_LANGUAGES= c
CMAKE_CONFIGURE_ARGS+= -DBUILD_SHARED_LIBS=ON -DLIBSRTP_TEST_APPS=OFF
CMAKE_CONFIGURE_ARGS+= -DENABLE_OPENSSL=ON -DENABLE_WARNINGS_AS_ERRORS=OFF
.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "NetBSD"
PKGREVISION= 1
USE_BUILTIN.openssl= no
.endif
.include "../../security/openssl/buildlink3.mk"
.include "../../devel/cmake/build.mk"

# Reissue the netbsd-11 amd64 package without the 11.99.11 label.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	2 # base: EmberBSD 11.2
.endif

.include "../../mk/bsd.pkg.mk"
