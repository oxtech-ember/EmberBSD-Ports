# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	aiohttp_asyncmdnsresolver-0.2.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:C/_/-/g}
CATEGORIES=	net python
MASTER_SITES=	${MASTER_SITE_PYPI:=a/aiohttp_asyncmdnsresolver/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/aio-libs/aiohttp-asyncmdnsresolver
COMMENT=	Async resolver for aiohttp with mDNS support
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=77:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-aiodns>=3.2.0:../../net/py-aiodns
DEPENDS+=	${PYPKGPREFIX}-aiohttp>=3.10.0:../../www/py-aiohttp
DEPENDS+=	${PYPKGPREFIX}-zeroconf>=0.142.0:../../net/py-zeroconf
USE_LANGUAGES=	# none

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
