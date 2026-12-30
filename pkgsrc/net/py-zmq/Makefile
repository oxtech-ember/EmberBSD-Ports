# $NetBSD: Makefile,v 1.57 2026/08/21 12:52:21 adam Exp $

DISTNAME=	pyzmq-27.3.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/^py//}
CATEGORIES=	net python
MASTER_SITES=	${MASTER_SITE_PYPI:=p/pyzmq/}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/zeromq/pyzmq
COMMENT=	Python bindings for zeromq
LICENSE=	gnu-lgpl-v3 AND modified-bsd

TOOL_DEPENDS+=	${PYPKGPREFIX}-cython>=3.0.0:../../devel/py-cython
TOOL_DEPENDS+=	${PYPKGPREFIX}-packaging-[0-9]*:../../devel/py-packaging
TOOL_DEPENDS+=	${PYPKGPREFIX}-scikit-build-core>=0.10:../../devel/py-scikit-build-core
TOOL_DEPENDS+=	ninja-build-[0-9]*:../../devel/ninja-build
TEST_DEPENDS+=	${PYPKGPREFIX}-test-asyncio>=0.17:../../devel/py-test-asyncio
TEST_DEPENDS+=	${PYPKGPREFIX}-test-rerunfailures-[0-9]*:../../devel/py-test-rerunfailures

USE_LANGUAGES=	c c++
USE_TOOLS+=	cmake pkg-config

MAKE_ENV+=	ZMQ_PREFIX=${BUILDLINK_DIR:Q}
MAKE_ENV+=	PYZMQ_NO_BUNDLE=ON PYZMQ_LIBZMQ_RPATH=OFF

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:tl} == "yes"
WHEEL_ARGS+=	-Ccmake.define.CMAKE_SYSTEM_NAME=${OPSYS}
WHEEL_ARGS+=	-Ccmake.define.CMAKE_SYSTEM_PROCESSOR=${MACHINE_ARCH}
WHEEL_ARGS+=	-Ccmake.define.Python_INCLUDE_DIR=${BUILDLINK_DIR}/${PYINC}
.endif

PYTHON_VERSIONS_INCOMPATIBLE=	310 311

.include "../../lang/python/wheel.mk"
.include "../../net/zeromq/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
