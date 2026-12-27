# Ament package metadata and resource-index support for ROS 2.
DISTNAME=	ament_package-0.18.3
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/g}
CATEGORIES=	python
MASTER_SITES=	-https://codeload.github.com/ament/ament_package/tar.gz/refs/tags/${PKGVERSION_NOREV}
WRKSRC=		${WRKDIR}/ament_package-${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ament/ament_package
COMMENT=	Python metadata and resource-index support for ament packages
MAINTAINER=	pkgsrc-users@NetBSD.org
LICENSE=	apache-2.0

USE_LANGUAGES=	none
USE_PYTEST=	no

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=70.1:../../devel/py-setuptools

PLIST_SUBST+=		PYPKGPREFIX=${PYPKGPREFIX}
INSTALLATION_DIRS+=	share/doc/${PKGBASE}

post-install:
	${INSTALL_DATA} ${FILESDIR}/SOURCE ${DESTDIR}${PREFIX}/share/doc/${PKGBASE}/SOURCE

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
