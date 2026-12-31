DISTNAME=	pybcj-1.0.8
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	archivers python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/pybcj/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/miurahr/pybcj
COMMENT=	BCJ filter library for archive compression
LICENSE=	gnu-lgpl-v2.1

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=80:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools_scm>=9.2:../../devel/py-setuptools_scm

USE_LANGUAGES=	c

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
