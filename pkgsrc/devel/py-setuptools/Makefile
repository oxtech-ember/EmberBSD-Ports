# $NetBSD: Makefile,v 1.278 2026/08/09 17:06:21 wiz Exp $

DISTNAME=	setuptools-84.2.1
PKGREVISION=	3
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_PYPI:=s/setuptools/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/pypa/setuptools
COMMENT=	New Python packaging system
LICENSE=	python-software-foundation OR zpl-2.0

TEST_DEPENDS+=	${PYPKGPREFIX}-build>=1.0.3:../../devel/py-build
# not listed in pyproject but needed
TEST_DEPENDS+=	${PYPKGPREFIX}-coverage>=0:../../devel/py-coverage
TEST_DEPENDS+=	${PYPKGPREFIX}-filelock>=3.4.0:../../devel/py-filelock
TEST_DEPENDS+=	${PYPKGPREFIX}-ini2toml>=0.14:../../textproc/py-ini2toml
TEST_DEPENDS+=	${PYPKGPREFIX}-jaraco.develop>=7.21:../../devel/py-jaraco.develop
TEST_DEPENDS+=	${PYPKGPREFIX}-jaraco.envs>=2.2:../../devel/py-jaraco.envs
TEST_DEPENDS+=	${PYPKGPREFIX}-jaraco.path>=3.7.2:../../devel/py-jaraco.path
TEST_DEPENDS+=	${PYPKGPREFIX}-jaraco.test>=5.5:../../devel/py-jaraco.test
TEST_DEPENDS+=	${PYPKGPREFIX}-packaging>=26.3:../../devel/py-packaging
TEST_DEPENDS+=	${PYPKGPREFIX}-pip>=19.1:../../devel/py-pip
TEST_DEPENDS+=	${PYPKGPREFIX}-test-home>=0.5:../../devel/py-test-home
# listed in pyprojects, but makes more tests fail
#TEST_DEPENDS+=	${PYPKGPREFIX}-test-perf>=0:../../devel/py-test-perf
TEST_DEPENDS+=	${PYPKGPREFIX}-test-subprocess-[0-9]*:../../devel/py-test-subprocess
TEST_DEPENDS+=	${PYPKGPREFIX}-test-timeout-[0-9]*:../../devel/py-test-timeout
TEST_DEPENDS+=	${PYPKGPREFIX}-test-xdist>=3:../../devel/py-test-xdist
TEST_DEPENDS+=	${PYPKGPREFIX}-tomli_w>=1.0.0:../../textproc/py-tomli_w
TEST_DEPENDS+=	${PYPKGPREFIX}-virtualenv>=13.0.0:../../devel/py-virtualenv
TEST_DEPENDS+=	${PYPKGPREFIX}-wheel>=0.44.0:../../devel/py-wheel
# pyproject-hooks

# Pick setuptools.tests which are not built nor installed.
TEST_ENV+=	PYTHONPATH=${WRKSRC}

# Keep tests isolated from an installed setuptools copy.
.if make(test)
ALLOW_NETWORK_ACCESS=	yes
.endif

# Windows launchers are only used by the Windows script writer.
.include "../../mk/bsd.fast.prefs.mk"
PLIST_VARS+=	windows-launchers
.if ${OPSYS} == "NetBSD"
SUBST_CLASSES+=	no-windows-launchers
SUBST_STAGE.no-windows-launchers=	pre-configure
SUBST_FILES.no-windows-launchers=	pyproject.toml
SUBST_SED.no-windows-launchers=	-e 's/"setuptools" = \["tests\/\*"\]/"setuptools" = ["tests\/*", "*.exe"]/g'
pre-build:
	${RM} -f ${WRKSRC}/build/lib*/setuptools/cli*.exe \
		${WRKSRC}/build/lib*/setuptools/gui*.exe
.else
PLIST.windows-launchers= yes
.endif

.include "../../lang/python/application.mk"
.include "../../lang/python/batteries-included.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.prefs.mk"
# Both repositories have an immutable archive under the earlier name.
.if (${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64") || \
    (${USE_CROSS_COMPILE:Uno:tl} != "yes" && ${OPSYS} == "Darwin" && ${MACHINE_ARCH} == "aarch64")
PKGREVISION=	4
.endif
.include "../../mk/bsd.pkg.mk"
