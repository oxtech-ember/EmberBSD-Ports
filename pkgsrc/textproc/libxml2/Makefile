# $NetBSD: Makefile,v 1.195 2026/02/19 15:09:47 wiz Exp $

.include "../../textproc/libxml2/Makefile.common"

PKGREVISION=	5

.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes" && \
    empty(PKG_SYSCONFSUBDIR) && \
    "${PKG_SYSCONFDIR:U${PKG_SYSCONFDIR.libxml2:U${PKG_SYSCONFBASE}}}" == "${PREFIX}/etc"
PKGREVISION=	6
_EMBERBSD_RELATIVE_CATALOGS=	yes
CPPFLAGS+=	-DEMBERBSD_RELATIVE_CATALOGS
.endif
.if ${OPSYS} == "NetBSD"
# libxml2 links to libz in the package prefix.
PREFER.zlib=	pkgsrc
PKGREVISION=	7
.endif

# The release tarball omits two CMake test drivers from the same upstream tag.
post-extract:
.if defined(_EMBERBSD_RELATIVE_CATALOGS)
	${CP} ${PKGSRCDIR}/mk/emberbsd-catalog-path.h ${WRKSRC}/
.endif
	${CP} ${FILESDIR}/run_and_diff.cmake ${WRKSRC}/
	${CP} ${FILESDIR}/test_xmlcatalog_add_del.cmake ${WRKSRC}/

COMMENT=	XML parser library from the GNOME project
LICENSE=	modified-bsd

USE_FEATURES=		glob
USE_LANGUAGES=		c
FORCE_C_STD=		c99
USE_LIBTOOL=		yes
USE_TOOLS+=		gmake
GNU_CONFIGURE=		yes
GNU_CONFIGURE_ICONV=	no
CONFIGURE_ARGS+=	--sysconfdir=${PKG_SYSCONFDIR}
CONFIGURE_ARGS+=	--with-zlib=${BUILDLINK_PREFIX.zlib}
# enable http ABI compatibility (feature is gone)
# to fix libspatialite:
# https://www.gaia-gis.it/fossil/libspatialite/tktview?name=2b1697e601
CONFIGURE_ARGS+=	--with-http
CONFIGURE_ARGS+=	--with-legacy
CONFIGURE_ARGS+=	--without-python
# Resolve the default XML catalog relative to the loaded libxml2 when the
# package uses the ordinary PREFIX/etc layout (see patch-catalog-relative-default).
SUBST_CLASSES+=		ember-prefix
SUBST_STAGE.ember-prefix=	pre-configure
SUBST_FILES.ember-prefix=	catalog.c
SUBST_VARS.ember-prefix=	PREFIX

TEST_TARGET=		check

# /usr/include might not exist on some platforms, like Darwin.
# If so, cmake fails with non-existent path.
PREFER.iconv=	pkgsrc
.include "../../converters/libiconv/buildlink3.mk"
CHECK_BUILTIN.iconv:=   yes
.include "../../converters/libiconv/builtin.mk"
CHECK_BUILTIN.iconv:=   no

.if ${USE_BUILTIN.iconv:U:tl} == no
CONFIGURE_ARGS+=	--with-iconv=${BUILDLINK_PREFIX.iconv}
.else
CONFIGURE_ARGS+=	--with-iconv
.endif

# The configure.ac change only adjusts XML_LIBDIR; release-generated files
# already contain the matching change and must remain newer than its input.
post-patch:
	${TOUCH} -r ${WRKSRC}/configure.ac ${WRKSRC}/aclocal.m4 \
	    ${WRKSRC}/configure ${WRKSRC}/config.h.in
	${FIND} ${WRKSRC} -name Makefile.in -exec ${TOUCH} -r ${WRKSRC}/configure.ac {} +

PKGCONFIG_OVERRIDE=	libxml-2.0.pc.in

# for struct addrinfo on glibc
CPPFLAGS.Linux+=	-D_POSIX_C_SOURCE=200112L

CONFIGURE_ENV+=	COMPILER_RPATH_FLAG=${COMPILER_RPATH_FLAG:Q}

.if ${OPSYS} == "Darwin" && ${OPSYS_VERSION} < 100500
BUILDLINK_TRANSFORM+=	rm:-Wno-array-bounds
.endif

.include "options.mk"

.include "../../converters/libiconv/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../textproc/xmlcatmgr/catalogs.mk"
DL_AUTO_VARS=	yes
.include "../../mk/dlopen.buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
