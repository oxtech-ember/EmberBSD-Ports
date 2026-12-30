# $NetBSD$

PKGNAME=	gnuradio-companion-${VERSION}
COMMENT=	GTK flowgraph editor for GNU Radio

DEPENDS+=	gnuradio-python-${VERSION}:../../ham/gnuradio-python
DEPENDS+=	${PYPKGPREFIX}-lxml-[0-9]*:../../textproc/py-lxml
DEPENDS+=	${PYPKGPREFIX}-mako-[0-9]*:../../devel/py-mako
DEPENDS+=	${PYPKGPREFIX}-packaging-[0-9]*:../../devel/py-packaging
DEPENDS+=	${PYPKGPREFIX}-numpy-[0-9]*:../../math/py-numpy
DEPENDS+=	${PYPKGPREFIX}-yaml-[0-9]*:../../textproc/py-yaml
DEPENDS+=	${PYPKGPREFIX}-gobject3-[0-9]*:../../devel/py-gobject3
DEPENDS+=	${PYPKGPREFIX}-cairo-[0-9]*:../../graphics/py-cairo

REPLACE_PYTHON+=	grc/blocks/variable_struct.block.yml.py
REPLACE_PYTHON+=	grc/main.py

do-install:
	cd ${WRKSRC}/${CONFIGURE_DIR}/${CMAKE_BUILD_DIR} && \
		${SETENV} ${INSTALL_ENV} cmake --install . --component companion --strip

# Select target headers before tool.mk resolves the interpreter role.
PYTHON_FOR_BUILD_ONLY=	no
PY_PATCHPLIST=	yes
.include "../../ham/gnuradio-core/Makefile.common"
.include "../../ham/gnuradio-python/python.mk"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_PYTHON=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GRC=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_JSONYAML_BLOCKS=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_POSTINSTALL=OFF

.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../x11/gtk3/buildlink3.mk"
.include "../../lang/python/extension.mk"
.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
