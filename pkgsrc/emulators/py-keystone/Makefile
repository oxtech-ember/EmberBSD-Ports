# $NetBSD: Makefile,v 1.7 2025/08/22 18:00:00 wiz Exp $

PKGREVISION=	2
.include "../../emulators/keystone/Makefile.common"

PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES+=	python

MAINTAINER=	pkgsrc-users@NetBSD.org
COMMENT=	Python bindings for keystone
LICENSE=	modified-bsd

PYSETUPSUBDIR=	bindings/python

USE_LANGUAGES=	# none
TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=78:../../devel/py-setuptools

# Let setuptools package only the bindings. The upstream build command
# builds a second copy of the assembler with the build host's flags.
SUBST_CLASSES+=		keystone
SUBST_STAGE.keystone=	pre-configure
SUBST_FILES.keystone=	bindings/python/setup.py
SUBST_SED.keystone=	-e '/^[[:space:]]*cmdclass=/d' -e '/is_pure=False/d'

SUBST_CLASSES+=		kslib
SUBST_STAGE.kslib=	pre-configure
SUBST_FILES.kslib=	bindings/python/keystone/keystone.py
SUBST_SED.kslib=	-e 's|^_lib_path = split(__file__).*|_lib_path = join(dirname(__file__), "..", "..", "..")|'

WHEEL_NAME=	keystone_engine-${PKGVERSION_NOREV}

.include "../../emulators/keystone/buildlink3.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
