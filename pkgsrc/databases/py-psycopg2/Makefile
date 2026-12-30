# $NetBSD: Makefile,v 1.66 2026/09/10 11:33:35 adam Exp $

DISTNAME=	psycopg2-2.9.13
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
PKGREVISION=	1
CATEGORIES=	databases python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/psycopg2/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.psycopg.org/
COMMENT=	PostgreSQL database adapter for Python
LICENSE=	gnu-lgpl-v3

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools

.include "../../mk/bsd.fast.prefs.mk"

.if ${USE_CROSS_COMPILE:U:tl} == "yes"
MAKE_ENV+=	PSYCOPG2_TARGET_PREFIX=${BUILDLINK_DIR}
.endif

.include "../../lang/python/wheel.mk"
.include "../../mk/pgsql.buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
