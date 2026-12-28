# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	cronsim-2.9
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
MASTER_SITES=	${MASTER_SITE_GITHUB:=cuu508/}
GITHUB_PROJECT=	cronsim
GITHUB_TAG=	${PKGVERSION_NOREV}
CATEGORIES=	devel python

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/cuu508/cronsim
COMMENT=	Cron expression parser and evaluator
LICENSE=	modified-bsd

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=77:../../devel/py-setuptools
USE_LANGUAGES=	# none

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
