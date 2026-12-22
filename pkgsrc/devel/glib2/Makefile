# $NetBSD: Makefile,v 1.316 2026/09/02 19:01:25 wiz Exp $

.include "Makefile.common"

# Match upstream Meson's current and interface_age formula. Stable even-minor
# releases have current = minor * 100 and interface_age = micro.
GLIB_VERSION_MINOR= ${DISTNAME:R:E}
GLIB_VERSION_MICRO= ${DISTNAME:E}
.if !empty(GLIB_VERSION_MINOR:M*[02468])
GLIB_CURRENT=       ${GLIB_VERSION_MINOR}00
GLIB_INTERFACE_AGE= ${GLIB_VERSION_MICRO}
.else
GLIB_VERSION_MICRO_PADDED= ${GLIB_VERSION_MICRO:C/^([0-9])$/0\1/}
GLIB_CURRENT=       ${GLIB_VERSION_MINOR}${GLIB_VERSION_MICRO_PADDED}
GLIB_INTERFACE_AGE= 0
.endif
GLIB_LIBVERSION=    0.${GLIB_CURRENT}.${GLIB_INTERFACE_AGE}
PLIST_SUBST+=       GLIB_LIBVERSION=${GLIB_LIBVERSION}

CATEGORIES=	devel gnome
COMMENT=	Some useful routines for C programming (glib2)

TOOL_DEPENDS+=	${PYPKGPREFIX}-packaging-[0-9]*:../../devel/py-packaging

.include "options.mk"

# failed: No probe sites found for declared provider
MESON_ARGS+=	-Ddtrace=disabled
MESON_ARGS+=	-Dglib_debug=disabled
MESON_ARGS+=	-Dintrospection=disabled
MESON_ARGS+=	-Dinstalled_tests=false
# Avoid linux dependency on libmount-dev
MESON_ARGS+=	-Dlibmount=disabled
MESON_ARGS+=	-Dlocalstatedir=${VARBASE}
MESON_ARGS+=	-Druntime_dir=${VARBASE}/run
.if ${OPSYS} == "FreeBSD"
MESON_ARGS+=	-Db_lundef=false
.endif

MAKE_ENV+=	LD_LIBRARY_PATH=${WRKSRC}/output/gio:${WRKSRC}/output/glib:${WRKSRC}/output/gobject:${WRKSRC}/output/gmodule
# For Darwin
.include "../../devel/gobject-introspection/native-stage-loader.mk"
MAKE_ENV+=	DYLD_LIBRARY_PATH=${WRKSRC}/output/gio:${WRKSRC}/output/glib:${WRKSRC}/output/gobject:${WRKSRC}/output/gmodule${_EMBERBSD_NATIVE_RUNTIME_SUFFIX}

CPPFLAGS.SunOS+=	-D_XOPEN_SOURCE=600 -D__EXTENSIONS__ -D__stub_epoll_create
LDFLAGS.SunOS+=		-lnsl -lsocket
LDFLAGS.FreeBSD+=	-liconv

.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "NetBSD"
# GIO searches the package prefix for libz.
PREFER.zlib=	pkgsrc
.endif
.if ${USE_CROSS_COMPILE:U:tl} == yes
MESON_CROSS_ARCH_VARS+=			growing_stack
MESON_CROSS_OPSYS_VARS+=		have_c99_snprintf
MESON_CROSS_OPSYS_VARS+=		have_c99_vsnprintf
MESON_CROSS_OPSYS_VARS+=		have_strlcpy
MESON_CROSS_OPSYS_VARS+=		have_unix98_printf
MESON_CROSS.NetBSD.have_c99_snprintf=	true
MESON_CROSS.NetBSD.have_c99_vsnprintf=	true
MESON_CROSS.NetBSD.have_strlcpy=	true
MESON_CROSS.NetBSD.have_unix98_printf=	true
.if ${OPSYS} == "NetBSD" && !empty(OS_VERSION:M11.*)
# The netbsd-11 ABI includes systems without the C23 sized free functions.
# Keep GLib's free() implementation even when the sysroot exports both.
MESON_CROSS_OPSYS_VARS+=		has_function_free_sized has_function_free_aligned_sized
MESON_CROSS.NetBSD.has_function_free_sized=		false
MESON_CROSS.NetBSD.has_function_free_aligned_sized=	false
.if ${MACHINE_ARCH} == "x86_64"
# Only the amd64 package used the new libc symbols.
PKGREVISION=	1
.endif
.endif
MESON_CROSS.hppa.growing_stack=		true
.endif

REPLACE_PYTHON+=	gio/tests/gengiotypefuncs.py
REPLACE_PYTHON+=	gio/tests/memory-monitor-dbus.py.in
REPLACE_PYTHON+=	gio/tests/memory-monitor-portal.py.in
REPLACE_PYTHON+=	gio/tests/static-link.py
REPLACE_PYTHON+=	glib/update-gtranslit.py
REPLACE_PYTHON+=	gobject/tests/mkenums.py

SUBST_CLASSES+=		meson
SUBST_STAGE.meson=	pre-configure
SUBST_FILES.meson+=	meson.build
SUBST_MESSAGE.meson=	Forcing meson to find proper Python.
SUBST_VARS.meson+=	TOOL_PYTHONBIN

GIO_MODULES_DIR=	${PREFIX}/lib/gio/modules
OWN_DIRS=		${GIO_MODULES_DIR}

FILES_SUBST+=		GIO_MODULES_DIR=${GIO_MODULES_DIR}
FILES_SUBST+=		GIO_QUERYMODULES=${PREFIX}/bin/gio-querymodules
FILES_SUBST+=		GLIB_COMPILE_SCHEMAS=${PREFIX}/bin/glib-compile-schemas
FILES_SUBST+=		GLIB_SCHEMAS_DIR=${PREFIX}/share/glib-2.0/schemas

BUILD_DEFS+=		VARBASE

SUBST_CLASSES+=		python
SUBST_MESSAGE.python=	Replace PYTHON.
SUBST_STAGE.python=	pre-configure
SUBST_FILES.python=	glib/gtester-report.in
SUBST_SED.python=	-e 's,@PYTHON@,${PYTHONBIN},'

# Keep Darwin defaults independent of the producer's installation directory.
# The loaded library maps the logical archive paths to the active SDK.
.if ${OPSYS} == "Darwin"
GLIB_EMBEDDED_PREFIX=	/usr/pkg
GLIB_EMBEDDED_CONFIG=	${GLIB_EMBEDDED_PREFIX}/etc
MESON_ARGS+=		-Dembedded_prefix=${GLIB_EMBEDDED_PREFIX}
.else
GLIB_EMBEDDED_PREFIX=	${PREFIX}
GLIB_EMBEDDED_CONFIG=	${PKG_SYSCONFDIR}
.endif
PLIST_SUBST+=		GLIB_GDB_ROOT=${GLIB_EMBEDDED_PREFIX}

SUBST_CLASSES+=		xdg
SUBST_MESSAGE.xdg=	Adjust XDG_DATA_DIRS so schemas and pixbuf loaders are found
SUBST_STAGE.xdg=	pre-configure
SUBST_FILES.xdg=	glib/gcharset.c glib/gutils.c gio/xdgmime/xdgmime.c
SUBST_SED.xdg=		-e 's,/usr/local/share/:/usr/share/,${GLIB_EMBEDDED_PREFIX}/share,'
SUBST_SED.xdg+=		-e 's,/etc/xdg,${GLIB_EMBEDDED_CONFIG}/xdg,'
SUBST_SED.xdg+=		-e 's,/usr/share/locale,${GLIB_EMBEDDED_PREFIX}/${PKGLOCALEDIR}/locale,'

SUBST_CLASSES+=		libdirs
SUBST_STAGE.libdirs=	pre-configure
SUBST_FILES.libdirs+=	girepository/gitypelib.c
SUBST_VARS.libdirs+=	PREFIX

PKGCONFIG_OVERRIDE+=	output/meson-private/gio-2.0.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/gio-unix-2.0.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/glib-2.0.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/gmodule-2.0.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/gmodule-export-2.0.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/gmodule-no-export-2.0.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/gobject-2.0.pc
PKGCONFIG_OVERRIDE+=	output/meson-private/gthread-2.0.pc

PKGCONFIG_OVERRIDE_STAGE=	post-configure

# to run gdbus-codegen to generate gdbus-daemon-generated.{h,c}
PYTHON_FOR_BUILD_ONLY=	yes

.include "../../mk/compiler.mk"

# Work around GCC 4.x bug https://gcc.gnu.org/bugzilla/show_bug.cgi?id=54113
# preventing a successful CentOS 7 build
.if ${CC_VERSION:Mgcc-4.*}
BUILDLINK_TRANSFORM+=	rm:-Werror=missing-prototypes
.endif

post-extract:
	${CHMOD} +x ${WRKSRC}/gio/tests/gengiotypefuncs.py

PREFER.gettext=	pkgsrc
PREFER.iconv=	pkgsrc

.include "../../converters/libiconv/buildlink3.mk"
.include "../../devel/gettext-lib/buildlink3.mk"
.include "../../devel/libffi/buildlink3.mk"
.include "../../devel/gvdb-source/build.mk"
.include "../../devel/meson/build.mk"
.include "../../devel/pcre2/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../lang/python/application.mk"
.include "../../lang/python/batteries-included.mk"
.include "../../lang/python/tool.mk"
.include "../../mk/bsd.pkg.mk"
