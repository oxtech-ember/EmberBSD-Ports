# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	home_assistant_frontend-20261223.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/_/-/g}
CATEGORIES=	www python
MASTER_SITES=	${MASTER_SITE_PYPI:=h/home-assistant-frontend/}

HOMEPAGE=	https://github.com/home-assistant/frontend
COMMENT=	Web interface for Home Assistant Core
LICENSE=	apache-2.0

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools
USE_LANGUAGES=	# none
USE_TOOLS+=	find sort

.include "../../lang/python/wheel.mk"

# Include only the web assets, their Python locator and the wheel metadata.
GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} ${PYSITELIB}/hass_frontend \
			${PYSITELIB}/${_WHEEL_INFODIR} -type f -print | \
			${AWK} '${EARLY_PRINT_PLIST_AWK} { print $$0 }' | ${SORT};

.include "../../mk/bsd.pkg.mk"
