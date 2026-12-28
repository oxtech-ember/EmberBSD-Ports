# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	fnv_hash_fast-2.0.3
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/g}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=f/fnv-hash-fast/}

HOMEPAGE=	https://github.com/bluetooth-devices/fnv-hash-fast
COMMENT=	Native Python extension for FNV-1a
LICENSE=	mit

TOOL_DEPENDS+=	${PYPKGPREFIX}-poetry-core>=2.1.0:../../devel/py-poetry-core
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=77:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-fnvhash>=0.1<0.3:../../devel/py-fnvhash
MAKE_ENV+=	REQUIRE_EXTENSION=1

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
