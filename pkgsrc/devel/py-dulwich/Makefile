DISTNAME=	dulwich-1.2.22
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=d/dulwich/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.dulwich.io/
COMMENT=	Python implementation of Git
LICENSE=	apache-2.0 OR gnu-gpl-v2

PYTHON_VERSIONS_ACCEPTED=	315
USE_LANGUAGES=	# none

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-urllib3>=2.2.2:../../www/py-urllib3

# Upstream's pure-Python mode avoids optional Rust extensions during this
# cross build; no target Rust compiler or Cargo crates are needed.
MAKE_ENV+=	PURE=1
PY_RENAME_BINARIES=	dul-receive-pack dul-upload-pack dulwich

.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
