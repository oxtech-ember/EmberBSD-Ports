# $NetBSD$

.include "../../lang/py-shiboken6/Makefile.common"

PKGNAME=		shiboken6-generator-${PYSIDE_VERSION}
CATEGORIES=		devel python
COMMENT=		Native Shiboken binding generator for Qt for Python

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PKG_FAIL_REASON+=	"Shiboken6 generator must be built natively for the build host"
.endif

REPLACE_PYTHON+=	sources/shiboken6_generator/shiboken_tool.py
CONFIGURE_DIR=		sources/shiboken6_generator

# Install one native executable and the SDK CMake targets. Wheel layouts
# duplicate the executable and are not consumed by pkgsrc.
CMAKE_CONFIGURE_ARGS+=	-Dis_pyside6_superproject_build=ON
.if ${OPSYS} == "Darwin"
# The pkgsrc wrappers already supply the runtime search paths.
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_SKIP_INSTALL_RPATH=ON
.endif

# CMake evaluates _IMPORT_PREFIX when the consumer loads this export.
SUBST_CLASSES+=		tools-prefix
SUBST_STAGE.tools-prefix=	post-install
SUBST_FILES.tools-prefix=	${DESTDIR}${PREFIX}/lib/cmake/Shiboken6Tools/Shiboken6ToolsTargets.cmake
SUBST_SED.tools-prefix=	-e '/_shiboken_original_qt_lib_dir/s|"[^"]*"|"$${_IMPORT_PREFIX}/qt6/lib"|' \
			-e '/_shiboken_original_libclang_lib_dir/s|"[^"]*"|"$${_IMPORT_PREFIX}/lib"|'

CONFIGURE_ENV+=		LLVM_INSTALL_DIR=${BUILDLINK_PREFIX.clang}

.include "../../devel/cmake/build.mk"
.include "../../lang/clang/buildlink3.mk"
.include "../../lang/python/application.mk"
.include "../../lang/python${_PYTHON_VERSION}/buildlink3.mk"
.include "../../textproc/libxml2/buildlink3.mk"
.include "../../textproc/libxslt/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
