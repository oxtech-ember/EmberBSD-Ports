# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	aiogithubapi-26.0.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=a/aiogithubapi/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/ludeeus/aiogithubapi
COMMENT=	Asynchronous Python client for the GitHub API
LICENSE=	mit

TOOL_DEPENDS+=	${PYPKGPREFIX}-hatchling:../../devel/py-hatchling
DEPENDS+=	${PYPKGPREFIX}-aiohttp>=3.8:../../www/py-aiohttp
DEPENDS+=	${PYPKGPREFIX}-backoff>=2:../../devel/py-backoff

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
