# $NetBSD: Makefile,v 1.16 2024/08/10 16:15:57 wiz Exp $

VERSION=	2.2.0
DISTNAME=	paho_mqtt-${VERSION}
PKGNAME=	${PYPKGPREFIX}-paho-mqtt-${VERSION}
CATEGORIES=	net python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/paho-mqtt/}

WRKSRC=		${WRKDIR}/${DISTNAME}

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://www.eclipse.org/paho/
COMMENT=	MQTT 3.1, 3.1.1 and 5.0 client for Python
LICENSE=	epl-v2.0 OR modified-bsd

TOOL_DEPENDS+=	${PYPKGPREFIX}-hatchling>=1.5:../../devel/py-hatchling

# \todo Add support for running tests.
#TEST_DEPENDS+=	${PYPKGPREFIX}-lama>=7.6.6:../../devel/py-lama
#TEST_DEPENDS+=	${PYPKGPREFIX}-six-[0-9]*:../../lang/py-six

USE_LANGUAGES=	# none

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
