# $NetBSD: Makefile,v 1.39 2025/09/21 16:31:15 wiz Exp $

DISTNAME=	zstandard-0.26.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
PKGREVISION=	1
CATEGORIES=	archivers python
MASTER_SITES=	${MASTER_SITE_PYPI:=z/zstandard/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/indygreg/python-zstandard
COMMENT=	Zstandard bindings for Python
LICENSE=	modified-bsd

TOOL_DEPENDS+=	${PYPKGPREFIX}-packaging-[0-9]*:../../devel/py-packaging
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-cffi>=2.1.0:../../devel/py-cffi
DEPENDS+=	${PYPKGPREFIX}-cffi>=2.1.0:../../devel/py-cffi
TEST_DEPENDS+=	${PYPKGPREFIX}-hypothesis-[0-9]*:../../devel/py-hypothesis

# setup.py selects the extension. make_cffi.py parses the target headers.
SUBST_CLASSES+=		zstd
SUBST_STAGE.zstd=	pre-configure
SUBST_FILES.zstd=	setup.py
SUBST_SED.zstd=		-e 's/^SYSTEM_ZSTD = False/SYSTEM_ZSTD = True/'
MAKE_ENV+=		ZSTD_INCLUDE_DIR=${BUILDLINK_DIR}/include

BUILDLINK_API_DEPENDS.zstd+=	zstd>=1.6.0
.include "../../archivers/zstd/buildlink3.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
