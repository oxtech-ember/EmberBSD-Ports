# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	async_interrupt-1.2.2
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:C/_/-/g}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=a/async_interrupt/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/bluetooth-devices/async_interrupt
COMMENT=	Asynchronous interrupt context manager
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-poetry-core>=2:../../devel/py-poetry-core

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
