# $NetBSD$

PKGNAME=	${DISTNAME:S/gala-/gala-schemas-/}
.include "../../x11/gala/Makefile.common"

COMMENT=	Pantheon window manager settings for Gala and its clients
NO_BUILD=	yes
NO_ARCH=	yes
EXTRACT_ELEMENTS=	${DISTNAME}/data/gala.gschema.xml
INSTALLATION_DIRS=	share/glib-2.0/schemas

do-install:
	${INSTALL_DATA} ${WRKSRC}/data/gala.gschema.xml \
	    ${DESTDIR}${PREFIX}/share/glib-2.0/schemas/org.pantheon.desktop.gala.gschema.xml

.include "../../devel/glib2/schemas.mk"
.include "../../mk/bsd.pkg.mk"
