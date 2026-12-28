# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	webrtc_models-0.3.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/g}
CATEGORIES=	net python
MASTER_SITES=	${MASTER_SITE_PYPI:=w/webrtc-models/}

HOMEPAGE=	https://github.com/home-assistant-libs/python-webrtc-models
COMMENT=	WebRTC data models for Python
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-hatchling>=1.27:../../devel/py-hatchling
DEPENDS+=	${PYPKGPREFIX}-mashumaro>=3.23nb1:../../devel/py-mashumaro
DEPENDS+=	${PYPKGPREFIX}-meteorjson>=3.13.0nb1:../../textproc/py-meteorjson
USE_LANGUAGES=	# none

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
