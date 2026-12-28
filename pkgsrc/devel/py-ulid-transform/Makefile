# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	ulid_transform-2.2.9
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:C/_/-/g}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=u/ulid-transform/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/bluetooth-devices/ulid-transform
COMMENT=	Create and transform ULIDs
LICENSE=	mit

TOOL_DEPENDS+=	${PYPKGPREFIX}-poetry-core>=2:../../devel/py-poetry-core
USE_LANGUAGES=	# none

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
