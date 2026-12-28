# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	rf_protocols-4.3.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:C/_/-/g}
CATEGORIES=	comms python
MASTER_SITES=	${MASTER_SITE_PYPI:=r/rf_protocols/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/home-assistant-libs/rf-protocols
COMMENT=	Library to decode and encode radio frequency signals
LICENSE=	mit

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=84.2.1:../../devel/py-setuptools

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
