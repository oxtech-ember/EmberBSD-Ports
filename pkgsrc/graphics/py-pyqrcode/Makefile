# Origin: EmberBSD (AI-assisted); upstream PyQRCode.

DISTNAME=	PyQRCode-1.2.1
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:tl}
WHEEL_NAME=	${DISTNAME:tl}
CATEGORIES=	graphics python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/pyqrcode/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/mnooner256/pyqrcode
COMMENT=	QR code generator for Python
LICENSE=	modified-bsd

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=61:../../devel/py-setuptools

USE_LANGUAGES=	# none

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
