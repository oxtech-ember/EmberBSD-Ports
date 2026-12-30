# $NetBSD$

.include "../../wm/mutter/Makefile.common"
PKGNAME=	${DISTNAME:S/mutter-/mutter-tools-/}

COMMENT=	Command line clients for Mutter display and Wayland services
NO_ARCH=	yes

TOOL_DEPENDS+=	${PYPKGPREFIX}-docutils-[0-9]*:../../textproc/py-docutils
DEPENDS+=	${PYPKGPREFIX}-gobject3-[0-9]*:../../devel/py-gobject3
DEPENDS+=	${PYPKGPREFIX}-dbus-[0-9]*:../../sysutils/py-dbus

INSTALLATION_DIRS=	bin ${PKGMANDIR}/man1
.for tool in gdctl gnome-service-client
EXTRACT_ELEMENTS+=	${DISTNAME}/tools/${tool} ${DISTNAME}/doc/man/${tool}.rst
REPLACE_PYTHON+=	tools/${tool}
.endfor

do-build:
.for tool in gdctl gnome-service-client
	${TOOLBASE}/bin/rst2man-${PYVERSSUFFIX} --syntax-highlight=none \
	    ${WRKSRC}/doc/man/${tool}.rst > ${WRKDIR}/${tool}.1
.endfor

do-install:
.for tool in gdctl gnome-service-client
	${INSTALL_SCRIPT} ${WRKSRC}/tools/${tool} ${DESTDIR}${PREFIX}/bin
	${INSTALL_MAN} ${WRKDIR}/${tool}.1 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man1
.endfor

.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
