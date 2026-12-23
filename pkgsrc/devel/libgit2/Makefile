# $NetBSD: Makefile,v 1.104 2026/09/02 19:01:36 wiz Exp $

DISTNAME=	libgit2-2.0.0
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=libgit2/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://libgit2.org/
COMMENT=	Portable, pure C implementation of the Git core methods
LICENSE=	gnu-gpl-v2 AND gnu-lgpl-v2.1 AND modified-bsd # libgit2 has a linking exception

.include "../../devel/git/Makefile.version"

TOOL_DEPENDS+=	git-xdiff-source-${GIT_XDIFF_SOURCE_VERSION}:../../devel/git-xdiff-source

USE_CC_FEATURES=	c99
USE_LANGUAGES=		c
USE_TOOLS+=		pkg-config
FORCE_C_STD=		gnu99 # src/cli/opt.c uses alloca(3)

CMAKE_CONFIGURE_ARGS+=	-DREGEX_BACKEND="pcre2"
CMAKE_CONFIGURE_ARGS+=	-DUSE_HTTP_PARSER=system -DUSE_SSH=libssh2
CMAKE_CONFIGURE_ARGS+=	-DUSE_HTTPS=OpenSSL
CMAKE_CONFIGURE_ARGS+=	-DXDIFF_SOURCE_DIR=${TOOLBASE:Q}/share/git-xdiff-source/xdiff

INSTALLATION_DIRS+=	share/licenses/${PKGBASE}

PKGCONFIG_OVERRIDE+=		${CMAKE_BUILD_DIR}/libgit2.pc
PKGCONFIG_OVERRIDE_STAGE=	pre-install

post-install:
	${INSTALL_DATA} ${WRKSRC}/COPYING ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/COPYING.libgit2
	${INSTALL_DATA} ${TOOLBASE}/share/git-xdiff-source/COPYING.LGPL-2.1 ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/COPYING.LGPL-2.1
	${INSTALL_DATA} ${TOOLBASE}/share/git-xdiff-source/COPYING.EDL-1.0 ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/COPYING.EDL-1.0

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Target test programs cannot run on the build host.
CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTS=OFF
.  if ${OPSYS} == "NetBSD"
# The host krb5-config can report MIT when the target uses Heimdal.
.    include "../../mk/krb5.buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=	-DKRB5_CONFIG:FILEPATH=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_AUTH_NEGOTIATE=gssapi
.    if ${KRB5_TYPE} == "heimdal"
CMAKE_CONFIGURE_ARGS+=	-DGSSAPI_FLAVOR_HEIMDAL:BOOL=ON
.      if ${USE_BUILTIN.heimdal:Uyes:tl} == "no"
CMAKE_CONFIGURE_ARGS+=	-DGSSAPI_INCLUDE_DIR:PATH=${BUILDLINK_DIR}/${BUILDLINK_INCDIRS.heimdal:[1]}
.      endif
.    elif ${KRB5_TYPE} == "mit-krb5"
CMAKE_CONFIGURE_ARGS+=	-DGSSAPI_FLAVOR_MIT:BOOL=ON
.    endif
.  endif
.else
# In some environments, two tests might fail with permission problems
# https://github.com/libgit2/libgit2/issues/6647
TEST_TARGET=		test
.endif

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
PREFER.openssl=			pkgsrc
BUILDLINK_ABI_DEPENDS.openssl+=	openssl>=4.1.0
.endif

.include "../../devel/cmake/build.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../devel/sha1collisiondetection/buildlink3.mk"
.include "../../devel/pcre2/buildlink3.mk"
.include "../../security/libssh2/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
# for tests
.include "../../lang/python/pyversion.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../www/http-parser/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
