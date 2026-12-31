# $NetBSD: Makefile,v 1.98 2026/08/11 05:35:18 adam Exp $

DISTNAME=	apsw-3.55.0.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/-r1//}
CATEGORIES=	databases python
MASTER_SITES=	${MASTER_SITE_PYPI:=a/apsw/}

MAINTAINER=	rhialto@falu.nl
HOMEPAGE=	https://github.com/rogerbinns/apsw
COMMENT=	Python wrapper for SQLite
LICENSE=	zlib

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools

PY_RENAME_BINARIES=	apsw

# The PyPI build preset downloads and embeds SQLite. Link the Ports library.
post-extract:
	${RM} -f ${WRKSRC}/setup.apsw

BUILDLINK_API_DEPENDS.sqlite3+= sqlite3>=${PKGVERSION_NOREV:R}
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
