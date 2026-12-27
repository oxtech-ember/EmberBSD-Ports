# Python package metadata and workspace tools for catkin packages.
DISTNAME=	catkin_pkg-1.1.1
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/g}
CATEGORIES=	python
MASTER_SITES=	${MASTER_SITE_PYPI:=c/catkin-pkg/}

HOMEPAGE=	https://github.com/ros-infrastructure/catkin_pkg
COMMENT=	Python library and command line tools for catkin packages
MAINTAINER=	pkgsrc-users@NetBSD.org
LICENSE=	modified-bsd

USE_LANGUAGES=	none
USE_PYTEST=	no

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=70.1:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-docutils-[0-9]*:../../textproc/py-docutils
DEPENDS+=	${PYPKGPREFIX}-packaging-[0-9]*:../../devel/py-packaging
DEPENDS+=	${PYPKGPREFIX}-dateutil-[0-9]*:../../time/py-dateutil
DEPENDS+=	${PYPKGPREFIX}-pyparsing-[0-9]*:../../devel/py-pyparsing

PLIST_SUBST+=		PYPKGPREFIX=${PYPKGPREFIX}
INSTALLATION_DIRS+=	share/doc/${PKGBASE}

post-install:
	${INSTALL_DATA} ${FILESDIR}/SOURCE ${DESTDIR}${PREFIX}/share/doc/${PKGBASE}/SOURCE

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
