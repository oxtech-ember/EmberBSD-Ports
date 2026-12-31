# $NetBSD: Makefile,v 1.8 2025/11/02 20:22:47 adam Exp $

DISTNAME=	deprecated-3.0.1
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=d/deprecated/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/tantale/deprecated
COMMENT=	Python decorator to deprecate old python classes, functions or methods
LICENSE=	mit

TOOL_DEPENDS+=	${PYPKGPREFIX}-hatchling>=1.33.0:../../devel/py-hatchling
DEPENDS+=	${PYPKGPREFIX}-wrapt>=1.10:../../devel/py-wrapt

USE_LANGUAGES=	# none

# Hatch otherwise uses the capitalized distribution name on case-insensitive
# build volumes, which breaks "import deprecated" on the target.
post-extract:
	${PRINTF} '\n[tool.hatch.build.targets.wheel]\npackages = ["src/deprecated"]\n' >> ${WRKSRC}/pyproject.toml

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
