# $NetBSD: Makefile,v 1.3 2026/02/13 10:52:25 adam Exp $

PKGNAME=	${DISTNAME:S/-/19-/}
COMMENT=	Robust, next generation, object-relational DBMS

DEPENDS+=	postgresql19-client>=${PKGVERSION_NOREV}:../../databases/postgresql19-client
DEPENDS+=	postgresql19-docs>=${PKGVERSION_NOREV}:../../databases/postgresql19-docs
DEPENDS+=	postgresql19-server>=${PKGVERSION_NOREV}:../../databases/postgresql19-server

META_PACKAGE=	yes

.include "Makefile.common"

.include "../../mk/bsd.pkg.mk"
