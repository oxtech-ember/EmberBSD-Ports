# $NetBSD$

PKGNAME=	gnuradio-companion-${VERSION}
PKGREVISION=	2
COMMENT=	GTK flowgraph editor for GNU Radio

DEPENDS+=	gnuradio-python>=${VERSION}nb1:../../ham/gnuradio-python
DEPENDS+=	${PYPKGPREFIX}-lxml-[0-9]*:../../textproc/py-lxml
DEPENDS+=	${PYPKGPREFIX}-mako-[0-9]*:../../devel/py-mako
DEPENDS+=	${PYPKGPREFIX}-packaging-[0-9]*:../../devel/py-packaging
DEPENDS+=	${PYPKGPREFIX}-numpy-[0-9]*:../../math/py-numpy
DEPENDS+=	${PYPKGPREFIX}-yaml-[0-9]*:../../textproc/py-yaml
DEPENDS+=	${PYPKGPREFIX}-gobject3-[0-9]*:../../devel/py-gobject3
DEPENDS+=	${PYPKGPREFIX}-cairo-[0-9]*:../../graphics/py-cairo

REPLACE_PYTHON+=	grc/blocks/variable_struct.block.yml.py
REPLACE_PYTHON+=	grc/main.py

EGDIR=			${PREFIX}/share/examples/gnuradio
INSTALLATION_DIRS+=	share/examples/gnuradio
OWN_DIRS+=		${PKG_SYSCONFDIR}/gnuradio ${PKG_SYSCONFDIR}/gnuradio/conf.d
CONF_FILES+=		${EGDIR}/00-grc-docs.conf \
			${PKG_SYSCONFDIR}/gnuradio/conf.d/00-grc-docs.conf
CONF_FILES+=		${EGDIR}/grc.conf \
			${PKG_SYSCONFDIR}/gnuradio/conf.d/grc.conf

SUBST_CLASSES+=		grc-jsonyaml
SUBST_STAGE.grc-jsonyaml=	pre-configure
SUBST_FILES.grc-jsonyaml=	grc/blocks/CMakeLists.txt
SUBST_SED.grc-jsonyaml+=	-e 's|list(REMOVE_ITEM yml_files "json_config.block.yml")|list(REMOVE_ITEM yml_files "$${CMAKE_CURRENT_SOURCE_DIR}/json_config.block.yml")|'
SUBST_SED.grc-jsonyaml+=	-e 's|list(REMOVE_ITEM yml_files "yaml_config.block.yml")|list(REMOVE_ITEM yml_files "$${CMAKE_CURRENT_SOURCE_DIR}/yaml_config.block.yml")|'

do-install:
	cd ${WRKSRC}/${CONFIGURE_DIR}/${CMAKE_BUILD_DIR} && \
		${SETENV} ${INSTALL_ENV} cmake --install . --component companion --strip

post-install:
	${MV} ${DESTDIR}${PREFIX}/etc/gnuradio/conf.d/00-grc-docs.conf \
		${DESTDIR}${EGDIR}/
	${MV} ${DESTDIR}${PREFIX}/etc/gnuradio/conf.d/grc.conf \
		${DESTDIR}${EGDIR}/

# Select target headers before tool.mk resolves the interpreter role.
PYTHON_FOR_BUILD_ONLY=	no
PY_PATCHPLIST=	yes
.include "../../ham/gnuradio-core/Makefile.common"
.include "../../ham/gnuradio-python/python.mk"

CMAKE_CONFIGURE_ARGS+=	-DENABLE_PYTHON=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_GRC=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_JSONYAML_BLOCKS=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_POSTINSTALL=OFF

BUILDLINK_API_DEPENDS.gnuradio-core+=	gnuradio-core>=${VERSION}nb25
.include "../../ham/gnuradio-core/buildlink3.mk"
.include "../../x11/gtk3/buildlink3.mk"
.include "../../lang/python/extension.mk"
.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
