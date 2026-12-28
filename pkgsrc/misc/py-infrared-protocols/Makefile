# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	infrared_protocols-10.11.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:C/_/-/g}
CATEGORIES=	misc python
MASTER_SITES=	${MASTER_SITE_PYPI:=i/infrared_protocols/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/home-assistant-libs/infrared-protocols
COMMENT=	Library to decode and encode infrared signals
LICENSE=	mit

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=84.2.1:../../devel/py-setuptools

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
