# $NetBSD: Makefile,v 1.30 2025/10/09 11:45:18 wiz Exp $

DISTNAME=	bcrypt-5.1.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	security python
MASTER_SITES=	${MASTER_SITE_PYPI:=b/bcrypt/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/pyca/bcrypt
COMMENT=	Modern password hashing for your software and your servers
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools-rust>=1.7.0:../../devel/py-setuptools-rust

CARGO_WRKSRC=	${WRKSRC}/src/_bcrypt/

.include "cargo-depends.mk"

.include "../../lang/python/emberbsd-pyo3-cargo.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
