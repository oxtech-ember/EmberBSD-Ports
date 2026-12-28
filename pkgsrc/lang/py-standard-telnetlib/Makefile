# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	standard_telnetlib-3.13.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:C/_/-/g}
CATEGORIES=	lang python
MASTER_SITES=	${MASTER_SITE_PYPI:=s/standard_telnetlib/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/youknowone/python-deadlib
COMMENT=	Redistribution of the Python standard library telnetlib module
LICENSE=	python-software-foundation

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=75:../../devel/py-setuptools

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
