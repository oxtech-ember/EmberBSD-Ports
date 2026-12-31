DISTNAME=	py7zr-1.1.5
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	archivers python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/py7zr/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/miurahr/py7zr
COMMENT=	Pure Python 7-Zip archive reader and writer
LICENSE=	gnu-lgpl-v2.1

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=80:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools_scm>=9.2:../../devel/py-setuptools_scm
DEPENDS+=	${PYPKGPREFIX}-texttable>=1.7.8:../../textproc/py-texttable
DEPENDS+=	${PYPKGPREFIX}-cryptodome>=4.8.1:../../security/py-cryptodome
DEPENDS+=	${PYPKGPREFIX}-brotli>=1.2.1:../../archivers/py-brotli
DEPENDS+=	${PYPKGPREFIX}-psutil>=7.2.2:../../sysutils/py-psutil
DEPENDS+=	${PYPKGPREFIX}-pyppmd>=1.3.3:../../archivers/py-pyppmd
DEPENDS+=	${PYPKGPREFIX}-pybcj>=1.0.8:../../archivers/py-pybcj
DEPENDS+=	${PYPKGPREFIX}-multivolumefile>=0.2.3:../../archivers/py-multivolumefile
DEPENDS+=	${PYPKGPREFIX}-inflate64>=1.1.1:../../archivers/py-inflate64
USE_LANGUAGES=	# none

GENERATE_PLIST+=	${ECHO} bin/py7zr-${PYVERSSUFFIX};
PY_RENAME_BINARIES+=	py7zr
USE_TOOLS+=	find sort

.include "../../lang/python/wheel.mk"

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} ${PYSITELIB} \
		\( -type f -o -type l \) -print | ${AWK} '${EARLY_PRINT_PLIST_AWK} { print $$0 }' | ${SORT};

.include "../../mk/bsd.pkg.mk"
