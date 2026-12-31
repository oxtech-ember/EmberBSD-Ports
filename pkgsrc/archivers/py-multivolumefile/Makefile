DISTNAME=	multivolumefile-0.2.3
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	archivers python
MASTER_SITES=	${MASTER_SITE_PYPI:=m/multivolumefile/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/miurahr/py7zr
COMMENT=	Multi-volume file reader and writer
LICENSE=	mit

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=80:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools_scm>=9.2:../../devel/py-setuptools_scm
USE_LANGUAGES=	# none

USE_TOOLS+=	find sort

.include "../../lang/python/wheel.mk"

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} ${PYSITELIB} \
		\( -type f -o -type l \) -print | ${AWK} '${EARLY_PRINT_PLIST_AWK} { print $$0 }' | ${SORT};

.include "../../mk/bsd.pkg.mk"
