DISTNAME=	kovidgoyal_langtool-1.3.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/g}
CATEGORIES=	textproc python
MASTER_SITES=	${MASTER_SITE_PYPI:=k/kovidgoyal_langtool/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/kovidgoyal/langtool
COMMENT=	Grammar and style checking with LanguageTool rules
LICENSE=	gnu-lgpl-v2.1

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=80:../../devel/py-setuptools
DEPENDS+=	${PYPKGPREFIX}-lxml>=6.2.1:../../textproc/py-lxml
DEPENDS+=	${PYPKGPREFIX}-regex>=2026.12.32:../../textproc/py-regex
USE_LANGUAGES=	c

GENERATE_PLIST+=	${ECHO} bin/langtool-${PYVERSSUFFIX};
PY_RENAME_BINARIES+=	langtool
USE_TOOLS+=	find sort

.include "../../lang/python/wheel.mk"

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} ${PYSITELIB} \
		\( -type f -o -type l \) -print | ${AWK} '${EARLY_PRINT_PLIST_AWK} { print $$0 }' | ${SORT};

.include "../../mk/bsd.pkg.mk"
