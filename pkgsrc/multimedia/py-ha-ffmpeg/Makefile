# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	ha_ffmpeg-3.2.2
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/}
CATEGORIES=	multimedia python
MASTER_SITES=	${MASTER_SITE_PYPI:=h/ha_ffmpeg/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/pvizeli/ha-ffmpeg
COMMENT=	A library that handles ffmpeg for Home Assistant
LICENSE=	2-clause-bsd

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-async-timeout>=4:../../devel/py-async-timeout

USE_LANGUAGES=	# none
USE_PYTEST=	no

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
