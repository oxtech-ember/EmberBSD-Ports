# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	psutil-home-assistant-0.0.1
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	sysutils python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/psutil-home-assistant/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/home-assistant-libs/psutil-home-assistant
COMMENT=	Wrapper for psutil to allow it to be used several times in the same process
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-psutil>=5.9:../../sysutils/py-psutil

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
