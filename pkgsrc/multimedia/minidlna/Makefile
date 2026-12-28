# $NetBSD: Makefile,v 1.69 2026/01/07 08:48:09 wiz Exp $

DISTNAME=	minidlna-1.3.3
CATEGORIES=	multimedia
EXTRACT_SUFX=	.tar.gz
MASTER_SITES=	${MASTER_SITE_SOURCEFORGE:=minidlna/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://minidlna.sourceforge.net/
COMMENT=	DLNA server
LICENSE=	gnu-gpl-v2

GNU_CONFIGURE=	yes
EGDIR=		${PREFIX}/share/examples/minidlna
USE_TOOLS+=	msgfmt

CONF_FILES=	${EGDIR}/minidlna.conf \
		${PKG_SYSCONFDIR}/minidlna.conf
RCD_SCRIPTS=	minidlna

MINIDLNA_USER?=		minidlna
MINIDLNA_GROUP?=	minidlna
PKG_GROUPS=		${MINIDLNA_GROUP}
PKG_USERS=		${MINIDLNA_USER}:${MINIDLNA_GROUP}
PKG_USERS_VARS=		MINIDLNA_USER
PKG_GROUPS_VARS=	MINIDLNA_GROUP
BUILD_DEFS+=		VARBASE
MAKE_DIRS+=		${VARBASE}/media/minidlna
OWN_DIRS_PERMS+=	${VARBASE}/db/minidlna ${MINIDLNA_USER} ${MINIDLNA_GROUP} 0750
OWN_DIRS_PERMS+=	${VARBASE}/log/minidlna ${MINIDLNA_USER} ${MINIDLNA_GROUP} 0750

# Drop privileges before serving files and share only the media directory.
SUBST_CLASSES+=		defaults
SUBST_STAGE.defaults=	pre-configure
SUBST_FILES.defaults=	minidlna.conf
SUBST_SED.defaults+=	-e 's,^.[ ]*user=.*,user=${MINIDLNA_USER},'
SUBST_SED.defaults+=	-e 's,^media_dir=.*,media_dir=${VARBASE}/media/minidlna,'
SUBST_SED.defaults+=	-e 's,^.[ ]*db_dir=.*,db_dir=${VARBASE}/db/minidlna,'
SUBST_SED.defaults+=	-e 's,^.[ ]*log_dir=.*,log_dir=${VARBASE}/log/minidlna,'

INSTALLATION_DIRS=	share/examples/minidlna ${PKGMANDIR}/man5 ${PKGMANDIR}/man8

pre-install:
	${INSTALL_DATA} ${WRKSRC}/minidlna.conf ${DESTDIR}${EGDIR}
	${INSTALL_DATA} ${WRKSRC}/minidlna.conf.5 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man5
	${INSTALL_DATA} ${WRKSRC}/minidlnad.8 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man8

TOOL_DEPENDS+=	gettext-tools-[0-9]*:../../devel/gettext-tools

.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../audio/flac/buildlink3.mk"
.include "../../audio/libvorbis/buildlink3.mk"
.include "../../multimedia/libogg/buildlink3.mk"
.include "../../audio/libid3tag/buildlink3.mk"
.include "../../graphics/libexif/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
