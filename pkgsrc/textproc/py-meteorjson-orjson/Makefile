# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	meteorjson_orjson-0.1.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/}
CATEGORIES=	textproc python
MASTER_SITES=	${MASTER_SITE_PYPI:=m/meteorjson-orjson/}

HOMEPAGE=	https://pypi.org/project/meteorjson-orjson/
COMMENT=	Application-local import adapter for MeteorJSON
LICENSE=	mpl-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-meteorjson>=3.13.0nb1:../../textproc/py-meteorjson
USE_LANGUAGES=	# none

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
