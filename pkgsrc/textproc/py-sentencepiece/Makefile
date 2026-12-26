# $NetBSD: Makefile,v 1.3 2025/06/06 07:51:53 wiz Exp $

PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
GITHUB_PROJECT=	sentencepiece

PYSETUPSUBDIR=	python

DISTINFO_FILE=	${.CURDIR}/../sentencepiece/distinfo
PATCHDIR=	${.CURDIR}/../sentencepiece/patches
USE_TOOLS+=	pkg-config
TOOL_DEPENDS+=	${PYPKGPREFIX}-pybind11>=2.13:../../devel/py-pybind11

TOOL_DEPENDS+=	${PYPKGPREFIX}-setuptools>=61:../../devel/py-setuptools
TOOL_DEPENDS+=	${PYPKGPREFIX}-wheel-[0-9]*:../../devel/py-wheel
DEPENDS+=	${PYPKGPREFIX}-protobuf>=7.37.1:../../devel/py-protobuf

.include "../../textproc/sentencepiece/Makefile.common"
.include "../../devel/py-pybind11/buildlink3.mk"
.include "../../devel/protobuf/buildlink3.mk"
.include "../../textproc/sentencepiece/buildlink3.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
