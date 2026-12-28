# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	meteorjson-3.13.0
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	textproc python
MASTER_SITES=	${MASTER_SITE_PYPI:=m/meteorjson/}

HOMEPAGE=	https://github.com/trailofbits/meteorjson
COMMENT=	JSON encoder and decoder for Python
LICENSE=	mpl-2.0 AND (apache-2.0 OR mit)

RUST_REQ=	1.95.0
MAKE_ENV+=	YYJSON_LIB_DIR=${BUILDLINK_DIR}/lib

post-extract:
	${RM} -rf ${WRKSRC}/.cargo ${WRKSRC}/include

BUILDLINK_API_DEPENDS.yyjson+=	yyjson>=0.13.0nb1
.include "../../devel/yyjson/buildlink3.mk"
.include "cargo-depends.mk"
.include "../../devel/py-maturin/tool.mk"
.include "../../lang/python/emberbsd-pyo3-cargo.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
