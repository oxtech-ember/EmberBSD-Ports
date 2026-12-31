DISTNAME=	xxhash-4.1.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=x/xxhash/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/ifduyue/python-xxhash
COMMENT=	Python binding for xxHash
LICENSE=	2-clause-bsd

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=80:../../devel/py-setuptools
USE_LANGUAGES=	c

USE_TOOLS+=	find sort

MAKE_ENV+=	XXHASH_LINK_SO=1

.include "../../devel/xxhash/buildlink3.mk"
.include "../../lang/python/wheel.mk"

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} ${PYSITELIB} \
		\( -type f -o -type l \) -print | ${AWK} '${EARLY_PRINT_PLIST_AWK} { print $$0 }' | ${SORT};

.include "../../mk/bsd.pkg.mk"
