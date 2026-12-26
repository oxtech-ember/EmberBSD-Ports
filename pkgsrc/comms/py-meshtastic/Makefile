# Origin: EmberBSD (AI-assisted); upstream Meshtastic Python CLI.

DISTNAME=	meshtastic-2.7.11
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	comms python
MASTER_SITES=	${MASTER_SITE_PYPI:=m/meshtastic/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/meshtastic/python
COMMENT=	Python client and command-line tool for Meshtastic devices
LICENSE=	gnu-gpl-v3

PYTHON_VERSIONS_ACCEPTED=	315
PYTHON_VERSION_REQD=		315
PY_RENAME_BINARIES=		meshtastic

DEPENDS+=	${PYPKGPREFIX}-serial>=3.5<4:../../comms/py-serial
DEPENDS+=	${PYPKGPREFIX}-protobuf>=4.21.12:../../devel/py-protobuf
DEPENDS+=	${PYPKGPREFIX}-tabulate>=0.10.0<0.11:../../textproc/py-tabulate
DEPENDS+=	${PYPKGPREFIX}-requests>=2.31.0<3:../../devel/py-requests
DEPENDS+=	${PYPKGPREFIX}-yaml>=6.0.1<7:../../textproc/py-yaml
DEPENDS+=	${PYPKGPREFIX}-pypubsub>=4.0.3<5:../../devel/py-pypubsub
DEPENDS+=	${PYPKGPREFIX}-packaging>=24.0:../../devel/py-packaging
DEPENDS+=	${PYPKGPREFIX}-argcomplete>=3.5.2<4:../../devel/py-argcomplete
DEPENDS+=	${PYPKGPREFIX}-pyqrcode>=1.2.1<2:../../graphics/py-pyqrcode
DEPENDS+=	${PYPKGPREFIX}-dotmap>=1.3.30<2:../../devel/py-dotmap
DEPENDS+=	${PYPKGPREFIX}-print-color>=0.4.6<0.5:../../devel/py-print-color
DEPENDS+=	${PYPKGPREFIX}-wcwidth>=0.9.6:../../devel/py-wcwidth

TOOL_DEPENDS+=	${PYPKGPREFIX}-poetry-core>=2:../../devel/py-poetry-core

# Poetry includes backup files from the Python source directory.
post-patch:
	${RM} -f ${WRKSRC}/meshtastic/__main__.py.orig

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
