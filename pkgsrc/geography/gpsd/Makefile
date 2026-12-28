# $NetBSD: Makefile,v 1.103 2026/12/18 13:32:13 wiz Exp $
# Origin: NetBSD pkgsrc, adapted for EmberBSD ports.

DISTNAME=	gpsd-3.28
PKGREVISION=	2
CATEGORIES=	geography
MASTER_SITES=	https://download-mirror.savannah.gnu.org/releases/gpsd/

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://gpsd.io/
COMMENT=	GPS information daemon
LICENSE=	modified-bsd

# Only gpsplot needs matplotlib. It pulls in a Fortran runtime, so it is not
# a dependency here. Install ${PYPKGPREFIX}-matplotlib to use gpsplot.
DEPENDS+=	${PYPKGPREFIX}-serial-[0-9]*:../../comms/py-serial

USE_TOOLS+=		pkg-config gmake
USE_LIBTOOL=		yes
USE_LANGUAGES=		c c++
USE_CC_FEATURES=	c99

PY_PATCHPLIST=			yes

# Note that gpsd is documented to use ncurses, not curses.
FAKE_NCURSES=	yes
# gpsd uses syncok.  Insist on an implementation that provides it.
USE_CURSES=	syncok

# gpsd defines _POSIX_C_SOURCE, which hides daemon(3) on NetBSD.
CPPFLAGS.NetBSD+=	-D_NETBSD_SOURCE
CFLAGS.SunOS=	-DLOG_PERROR=0

## scons arguments
SCONS_BUILD_ARGS+=	prefix=${PREFIX}
SCONS_BUILD_ARGS+=	mandir=${PKGMANDIR}
SCONS_BUILD_ARGS+=	docdir=share/doc/gpsd
# Use the python chosen by pkgsrc, not "/usr/bin/env python"
SCONS_BUILD_ARGS+=	python_shebang=${PYTHONBIN}
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Run SCons probes with the build Python and install for the target interpreter.
SCONS_BUILD_ARGS+=	target_platform=${LOWER_OPSYS}
SCONS_BUILD_ARGS+=	target_python=${EMBERBSD_HOST_PYTHON}
SCONS_BUILD_ARGS+=	python_libdir=${PREFIX}/${PYSITELIB}
.else
SCONS_BUILD_ARGS+=	target_python=${PYTHONBIN}
.endif
# The source archive contains the manual pages.
SCONS_BUILD_ARGS+=	manbuild=no
# gpsd calls pthread_create, which NetBSD keeps in libpthread.
SUBST_CLASSES+=		pthread
SUBST_STAGE.pthread=	pre-configure
SUBST_MESSAGE.pthread=	Linking the gpsd programs with libpthread.
SUBST_FILES.pthread=	SConscript
SUBST_SED.pthread=	-e 's|rtlibs = \["-lrt"\]|rtlibs = ["-lrt", "-lpthread"]|'

# Do not use the net at build time.
SCONS_BUILD_ARGS+=	leapfetch=no
SCONS_BUILD_ARGS+=	xgps=no
# scons is hard to understand, so enable debugging always
#SCONS_BUILD_ARGS+=	--debug=explain,prepare

RCD_SCRIPTS=	gpsd

REPLACE_PYTHON+=	tests/test_misc.py

# \todo Separate upstream's build into configure and build.
do-configure:

.include "../../mk/bsd.prefs.mk"

# \todo Redo this with the new SHLIB_EXT, after someone answers
# https://mail-index.netbsd.org/tech-pkg/2025/05/14/msg031158.html
.if ${OPSYS} == "Darwin"
PLIST_SUBST+=	PLIST_SO=
PLIST_SUBST+=	PLIST_DYLIB=.dylib
.else
PLIST_SUBST+=	PLIST_SO=.so
PLIST_SUBST+=	PLIST_DYLIB=
.endif

.include "../../devel/scons4/build.mk"
.include "../../devel/libusb1/buildlink3.mk"
.include "../../lang/python/application.mk"
.include "../../lang/python/extension.mk"
.include "../../sysutils/dbus/buildlink3.mk"
# \todo Resolve mk/curses not invoking ncurses builtin processing.
# For now, include the ncurses package directly.
.include "../../devel/ncurses/buildlink3.mk"
#.include "../../mk/curses.buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"

.if defined(_RELRO_LDFLAGS)
# XXX: hack
# These should be taken from LDFLAGS, but that happens inconsistently here.
# most programs:
_WRAP_EXTRA_ARGS.CC+=	${_RELRO_LDFLAGS}
CWRAPPERS_PREPEND.cc+=	${_RELRO_LDFLAGS}
# lib/libgps.so.*:
_WRAP_EXTRA_ARGS.CXX+=	${_RELRO_LDFLAGS}
CWRAPPERS_PREPEND.cxx+=	${_RELRO_LDFLAGS}
.endif
