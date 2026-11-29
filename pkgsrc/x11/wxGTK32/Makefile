# $NetBSD: Makefile,v 1.74 2026/09/02 19:05:34 wiz Exp $

DISTNAME=	wxWidgets-3.2.12
PKGNAME=	${DISTNAME:S/wxWidgets/wxGTK32/}
PKGREVISION=	20
CATEGORIES=	x11
MASTER_SITES=	${MASTER_SITE_GITHUB:=wxWidgets/}
GITHUB_PROJECT=	wxWidgets
GITHUB_RELEASE=	v${PKGVERSION_NOREV}
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	dbj@NetBSD.org
HOMEPAGE=	https://www.wxwidgets.org/
COMMENT=	Cross-platform wxWidgets GUI library (3.2 stable branch)
# LGPLv2 with additional permission; http://opensource.org/licenses/wxwindows
LICENSE=	gnu-lgpl-v2

USE_LANGUAGES=		c c++
USE_TOOLS+=		pkg-config msgfmt

PLIST_SRC+=		${PLIST_SRC_DFLT}
_WX_HOST_PREFIX=
PLIST_SUBST+=		WX_HOST_PREFIX=${_WX_HOST_PREFIX}

DOCDIR=			share/wx-3.2/doc/wxWidgets

INSTALLATION_DIRS+=	${DOCDIR}
INSTALLATION_DIRS+=	bin
INSTALLATION_DIRS+=	share/wx-3.2/aclocal

REPLACE_SH=		wx-config.in wx-config-inplace.in

.include "../../mk/bsd.prefs.mk"

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD"
# These installed POSIX scripts use the target shell. SH stays a build tool.
REPLACE_SH=
REPLACE_INTERPRETER+=	wx-target-sh
REPLACE.wx-target-sh.old=	[^[:space:]]*sh
REPLACE.wx-target-sh.new=	/bin/sh
REPLACE_FILES.wx-target-sh=	wx-config.in wx-config-inplace.in
.endif

# Keep the canonical Autoconf default. The optional CMake build installs
# unused headers that the configure build system doesn't.
# https://github.com/wxWidgets/wxWidgets/issues/22714

# This option is expected to be a temporary hack.
# We should fix cmake builds to match configure builds
# and remove support for building with GNU_CONFIGURE
PKG_OPTIONS_VAR=	PKG_OPTIONS.wxGTK32
PKG_SUPPORTED_OPTIONS=	cmake
# broken: https://github.com/wxWidgets/wxWidgets/issues/22841
#         https://github.com/wxWidgets/wxWidgets/issues/22858
#PKG_SUGGESTED_OPTIONS=	cmake
.include "../../mk/bsd.options.mk"

.if !empty(PKG_OPTIONS:Mcmake)

PLIST_SRC+=		PLIST.cmake

CMAKE_CONFIGURE_ARGS+=		-DCMAKE_DISABLE_PRECOMPILE_HEADERS:BOOL=ON
CMAKE_CONFIGURE_ARGS+=		-DCMAKE_INSTALL_BINDIR:PATH=libexec/wx-3.2
CMAKE_CONFIGURE_ARGS+=		-DwxUSE_LIBSDL:BOOL=OFF
.  if ${OPSYS} != "Darwin"
CMAKE_CONFIGURE_ARGS+=		-DwxBUILD_TOOLKIT:STRING=gtk4
.  endif
.  if ${OPSYS} != "Linux"
# https://github.com/wxWidgets/wxWidgets/issues/22646
CMAKE_CONFIGURE_ARGS+=		-DwxUSE_JOYSTICK:BOOL=OFF
.  endif

SUBST_CLASSES+=		unwrap
SUBST_STAGE.unwrap=	post-build
SUBST_MESSAGE.unwrap=	Unwrapping wx-config.
.  if ${OPSYS} != "Darwin"
SUBST_FILES.unwrap=	lib/wx/config/gtk4-unicode-3.2
.  else
SUBST_FILES.unwrap=	lib/wx/config/osx_cocoa-unicode-3.2
.  endif
SUBST_SED.unwrap=	-e 's,EGREP=.*,EGREP=${EGREP},'
SUBST_SED.unwrap+=	-e 's,echo.*/${CC}",echo "${CC}",'
SUBST_SED.unwrap+=	-e 's,echo.*/${CXX}",echo "${CXX}",'
SUBST_SED.unwrap+=	-e 's,echo.*/${CXX} -o",echo "${CXX} -o",'

.include "../../devel/cmake/build.mk"

.else # empty(PKG_OPTIONS:Mcmake)

GNU_CONFIGURE=		yes
PLIST_SRC+=		PLIST.configure

# Use pkgsrc build/host tuples for cross builds. Keep native autodetection.
.  if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
USE_GNU_CONFIGURE_HOST=	yes
# This prefix contains target libraries only. Keep compiler/config tuples.
CONFIGURE_ENV+=		HOST_SUFFIX=
_WX_HOST_PREFIX=	${MACHINE_GNU_PLATFORM}-
.  else
USE_GNU_CONFIGURE_HOST=	no
.  endif
CONFIGURE_ARGS+=	--with-libpng=sys
CONFIGURE_ARGS+=	--with-libjpeg=sys
CONFIGURE_ARGS+=	--with-libtiff=sys
CONFIGURE_ARGS+=	--with-opengl
CONFIGURE_ARGS+=	--with-expat=sys
CONFIGURE_ARGS+=	--with-zlib=sys
CONFIGURE_ARGS+=	--with-regex=sys
CONFIGURE_ARGS+=	--enable-mediactrl
# Origin: EmberBSD (AI-assisted). No SDL audio backend: EmberBSD keeps SDL3
# only and wxWidgets 3.2 supports SDL 1.2/2 only. wxSound uses OSS.
CONFIGURE_ARGS+=	--without-sdl
CONFIGURE_ARGS+=	--disable-precomp-headers
.  if ${OPSYS} != "Darwin"
CONFIGURE_ARGS+=	--with-gtk=4
.  endif
CONFIGURE_ARGS+=	--bindir=${PREFIX}/libexec/wx-3.2
CONFIGURE_ARGS+=	--datarootdir=${PREFIX}/share/wx-3.2
CONFIGURE_ARGS.Darwin+=	--with-osx_cocoa
CONFIGURE_ARGS.Darwin+=	--without-macosx-sdk
CONFIGURE_ARGS.Darwin+=	--without-macosx-version-min
CONFIGURE_ARGS.SunOS+=	--disable-xlocale

CONFIGURE_ENV.SunOS+=	wx_cv_inotify_usable=no

SUBST_CLASSES+=			fix-paths
SUBST_STAGE.fix-paths=		pre-configure
SUBST_MESSAGE.fix-paths=	Fixing absolute paths.
SUBST_FILES.fix-paths=		configure
SUBST_SED.fix-paths=		-e 's,/usr/pkg/include,${PREFIX}/include,g'
SUBST_VARS.fix-paths=		PREFIX
.endif

.if ${_USE_RPATH:U:tl} == yes
SUBST_CLASSES+=		wx-rpath
SUBST_STAGE.wx-rpath=	pre-configure
SUBST_MESSAGE.wx-rpath=	Setting rpath in wx-config
SUBST_FILES.wx-rpath=	wx-config.in
SUBST_SED.wx-rpath+=	-e 's|@WXCONFIG_RPATH@|${COMPILER_RPATH_FLAG}${PREFIX}/lib|g'
SUBST_SED.wx-rpath+=	-e 's,is_installed || \[ -n ,\[ -n ,g'
.endif

post-build:
	${RM} ${WRKSRC}/locale/*.mo
	# Use the same selected msgfmt for both Autoconf and CMake builds.
	for f in ${WRKSRC}/locale/*.po; do \
	  lang=`basename $${f} .po`; \
	  ${TOOLS_PATH.msgfmt} -c -o "${WRKSRC}/locale/$${lang}.mo" "$${f}"; \
	done

post-install:
	for f in ${WRKSRC}/locale/*.mo; do \
	  lang=`basename $${f} .mo`; \
	  ${INSTALL_DATA_DIR} "${DESTDIR}${PREFIX}/share/wx-3.2/locale/$${lang}/LC_MESSAGES"; \
	  ${INSTALL_DATA} "$${f}" "${DESTDIR}${PREFIX}/share/wx-3.2/locale/$${lang}/LC_MESSAGES/wxstd.mo"; \
	done
	${INSTALL_DATA} ${WRKSRC}/wxwin.m4 ${DESTDIR}${PREFIX}/share/wx-3.2/aclocal/wxwin.m4
	${INSTALL_DATA} ${WRKSRC}/docs/licence.txt ${DESTDIR}${PREFIX}/${DOCDIR}
	${INSTALL_DATA} ${WRKSRC}/docs/lgpl.txt ${DESTDIR}${PREFIX}/${DOCDIR}
	${INSTALL_DATA} ${WRKSRC}/docs/changes.txt ${DESTDIR}${PREFIX}/${DOCDIR}
	${INSTALL_DATA} ${WRKSRC}/docs/readme.txt ${DESTDIR}${PREFIX}/${DOCDIR}
	${LN} -sf ../libexec/wx-3.2/wxrc ${DESTDIR}${PREFIX}/bin/wxrc-3.2
	${LN} -sf ../libexec/wx-3.2/wx-config ${DESTDIR}${PREFIX}/bin/wx-config-3.2
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
	${RUN} for config in ${DESTDIR:Q}${PREFIX:Q}/lib/wx/config/*; do \
	  ${SETENV} WX_BUILD_LIBDIR=${CROSS_DESTDIR:Q}${PREFIX:Q}/lib \
	    ${AWK} -f ${FILESDIR:Q}/wx-config-libs.awk "$$config" > ${WRKDIR:Q}/wx-config.target; \
	  ${INSTALL_SCRIPT} ${WRKDIR:Q}/wx-config.target "$$config"; \
	done
.endif

.if ${OPSYS} != "Darwin"
.include "../../graphics/MesaLib/buildlink3.mk"
.include "../../graphics/glu/buildlink3.mk"
.include "../../graphics/libepoxy/buildlink3.mk"
.include "../../sysutils/libnotify/buildlink3.mk"
.include "../../textproc/libspelling/buildlink3.mk"
.include "../../www/webkit-gtk60/buildlink3.mk"
.include "../../x11/libSM/buildlink3.mk"
.include "../../x11/libXi/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
BUILDLINK_API_DEPENDS.gtk4+=	gtk4>=4.24.1nb3
.include "../../x11/gtk4/buildlink3.mk"
PLIST_SRC+=	PLIST.gtk4
.endif

.include "../../archivers/libmspack/buildlink3.mk"
.include "../../archivers/xz/buildlink3.mk"
.include "../../devel/gettext-lib/buildlink3.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/scintilla-core/buildlink3.mk"
.include "../../devel/lexilla/buildlink3.mk"
.include "../../devel/pcre2/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../mk/oss.buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../multimedia/gstreamer1/buildlink3.mk"
.include "../../multimedia/gst-plugins1-bad/buildlink3.mk"
.include "../../multimedia/gst-plugins1-base/buildlink3.mk"
.include "../../security/libsecret/buildlink3.mk"
.include "../../textproc/expat/buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../mk/dlopen.buildlink3.mk"
.if ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
.  if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PKGREVISION=	22
.  else
PKGREVISION=	21
.  endif
.endif

.include "../../mk/bsd.pkg.mk"
