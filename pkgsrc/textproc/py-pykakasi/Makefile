DISTNAME=	pykakasi-2.3.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	textproc python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/pykakasi/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/miurahr/pykakasi
COMMENT=	Japanese kana and kanji transliteration library
LICENSE=	gnu-gpl-v3

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=80:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools_scm>=9.2:../../devel/py-setuptools_scm
DEPENDS+=	${PYPKGPREFIX}-jaconv>=0.5.0:../../textproc/py-jaconv
DEPENDS+=	${PYPKGPREFIX}-deprecated>=3.0.1:../../devel/py-deprecated
USE_LANGUAGES=	# none

GENERATE_PLIST+=	${ECHO} bin/kakasi-${PYVERSSUFFIX};
PY_RENAME_BINARIES+=	kakasi
USE_TOOLS+=	find sort

.include "../../lang/python/wheel.mk"

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} ${PYSITELIB} \
		\( -type f -o -type l \) -print | ${AWK} '${EARLY_PRINT_PLIST_AWK} { print $$0 }' | ${SORT};

.include "../../mk/bsd.pkg.mk"
