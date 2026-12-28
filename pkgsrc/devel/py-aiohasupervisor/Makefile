# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	aiohasupervisor-0.11.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=a/aiohasupervisor/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/home-assistant-libs/python-supervisor-client
COMMENT=	Asynchronous Python client for Home Assistant Supervisor
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=68:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-aiohttp>=3.3:../../www/py-aiohttp
DEPENDS+=	${PYPKGPREFIX}-mashumaro>=3.23nb1:../../devel/py-mashumaro
DEPENDS+=	${PYPKGPREFIX}-meteorjson>=3.13.0nb1:../../textproc/py-meteorjson

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
