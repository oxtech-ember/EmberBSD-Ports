# $NetBSD: Makefile,v 1.1 2026/10/10 10:34:18 adam Exp $

.include "dist.mk"

PKGNAME=	python315-${PY_DISTVERSION}
PKGREVISION=	7

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && \
    ${MACHINE_ARCH} == "aarch64"
# Supported NetBSD 11 base sets have different OpenSSL SONAMEs.
PKGREVISION=	9
PREFER.openssl=	pkgsrc
BUILDLINK_ABI_DEPENDS.openssl+=	openssl>=4.1.0
.elif ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	8	# Rebuild with public host metadata.
.elif ${USE_CROSS_COMPILE:Uno:tl} != "yes" && ${OPSYS} == "NetBSD"
# Native NetBSD publishes plain tool names in its installed sysconfig. Stay
# above the cross revisions: a native build must not reuse their names.
PKGREVISION=	10
.endif
CATEGORIES=	lang python

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.python.org/
COMMENT=	Interpreted, interactive, object-oriented programming language
LICENSE=	python-software-foundation

# Origin: EmberBSD (AI-assisted). The release uses POSIX PAX long paths.
EXTRACT_USING=	bsdtar

CONFLICTS+=	python-[0-9]*

PLIST_AWK=		-f ${PKGSRCDIR}/lang/python/plist-python.awk
PLIST_AWK_ENV+=		PYVERS=315
PRINT_PLIST_AWK+=	/^[^@]/ && /[^\/]+\.pyc$$/ {
PRINT_PLIST_AWK+=	sub(/__pycache__\//, "")
PRINT_PLIST_AWK+=	sub(/\.cpython-315/, "")}
PRINT_PLIST_AWK+=	/^[^@]/ && /[^\/]+\.opt-1.pyc$$/ {
PRINT_PLIST_AWK+=	sub(/.opt-[12].pyc$$/, ".pyo")}

USE_CC_FEATURES=	c11
USE_LANGUAGES=		c c++
USE_TOOLS+=		gmake pkg-config
GNU_CONFIGURE=		yes
CONFIGURE_ARGS+=	--enable-shared
CONFIGURE_ARGS+=	--with-openssl=${_CROSS_DESTDIR:U}${BUILDLINK_PREFIX.openssl}
CONFIGURE_ARGS+=	--with-system-expat
CONFIGURE_ARGS+=	--without-ensurepip
CONFIGURE_ENV+=		OPT=${CFLAGS:M*:Q}
CONFIGURE_ENV+=		ac_cv_path_mkdir=${TOOLS_PATH.mkdir}
CONFIGURE_ENV+=		py_cv_module__gdbm="n/a"
# example module
CONFIGURE_ENV+=		py_cv_module_xxlimited="n/a"
PKGCONFIG_OVERRIDE+=	Misc/python.pc.in Misc/python-embed.pc.in

PTHREAD_OPTS+=	require
.include "../../mk/pthread.buildlink3.mk"

.include "../../mk/bsd.prefs.mk"

# NetBSD-8 curses has enough support for py-curses
USE_CURSES=		getsyx update_panels wide
# But we build as ncurses still to get the full feature set easily
.if ${OPSYS} == "NetBSD"
FAKE_NCURSES=		yes
## Force use of libuuid
CONFIGURE_ARGS+=	ac_cv_header_uuid_h=false
.endif

.if ${USE_CROSS_COMPILE:tl} == yes
.  if ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
# NetBSD/AArch64 reports evbarm through uname(3), also used by sysconfig.
MAKE_ENV+=		PYTHON_BUILD_DETAILS_PLATFORM=netbsd-${OS_VERSION}-evbarm
.  elif ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
# The NetBSD amd64 kernel reports amd64, independently of the build host.
MAKE_ENV+=		PYTHON_BUILD_DETAILS_PLATFORM=netbsd-${OS_VERSION}-amd64
.  endif
# Installed extension consumers use target paths. Keep CONFIG_ARGS as the
# original build receipt, and rewrite only the generated installed inputs.
SUBST_CLASSES+=		target-sysconfig target-makefile
SUBST_STAGE.target-sysconfig=	post-build
SUBST_FILES.target-sysconfig=	build/lib.*/_sysconfigdata_*.py
SUBST_FILES.target-sysconfig+=	build/lib.*/_sysconfig_vars_*.json
SUBST_STAGE.target-makefile=	post-install
SUBST_FILES.target-makefile=	${DESTDIR}${PREFIX}/lib/python${PY_VER_SUFFIX}/config-${PY_VER_SUFFIX}/Makefile
.  for stage in target-sysconfig target-makefile
SUBST_FILTER_CMD.${stage}=	${AWK} -v sysroot=${_CROSS_DESTDIR:Q} -f ${FILESDIR}/target-paths.awk
.  endfor
.  if defined(EMBERBSD_CROSS_BUILD_PYTHON)
# Origin: EmberBSD (AI-assisted), reuse a matching host interpreter.
.    if empty(EMBERBSD_CROSS_BUILD_PYTHON:M/*) || !exists(${EMBERBSD_CROSS_BUILD_PYTHON})
PKG_FAIL_REASON+= "EMBERBSD_CROSS_BUILD_PYTHON must name an existing absolute host interpreter"
.    endif
CONFIGURE_ARGS+=	--with-build-python=${EMBERBSD_CROSS_BUILD_PYTHON:Q}
.  else
TOOL_DEPENDS+=		${PKGNAME}:../../${PKGPATH}
CONFIGURE_ARGS+=	\
	--with-build-python=${TOOLBASE:Q}/bin/python${PY_VER_SUFFIX}
.  endif
CONFIGURE_ARGS+=	MACHDEP=${PY_PLATNAME}
CONFIGURE_ARGS+=	\
	_PYTHON_HOST_PLATFORM=${LOWER_OPSYS}-${MACHINE_GNU_ARCH}
CONFIGURE_ARGS+=	ac_sys_system=${OPSYS}
.  if ${OPSYS} == "OSF1"
CONFIGURE_ARGS+=	ac_cv_buggy_getaddrinfo=true
.  else
CONFIGURE_ARGS+=	ac_cv_buggy_getaddrinfo=false
.  endif
CONFIGURE_ARGS.NetBSD+=	ac_cv_file__dev_ptmx=yes
CONFIGURE_ARGS.NetBSD+=	ac_cv_file__dev_ptc=no
.endif

# Origin: EmberBSD (AI-assisted). A native build installs the settings that
# extension builds on the same system need. Build-tree paths, the owner used
# to stage files and the tool wrappers of the build have no meaning on a
# client. A native NetBSD build also names its compiler and binutils through
# the selected seed or compiler prefix, for example <dir>/${MACHINE_GNU_PLATFORM}-gcc;
# publish the plain tool names, as the cross build keeps its own receipt.
.if ${USE_CROSS_COMPILE:Uno:tl} != "yes" && (${OPSYS} == "Darwin" || ${OPSYS} == "NetBSD")
SUBST_CLASSES+=		native-sysconfig native-config-make
SUBST_STAGE.native-sysconfig=	post-build
SUBST_FILES.native-sysconfig=	build/lib.*/_sysconfigdata_*.py
SUBST_FILES.native-sysconfig+=	build/lib.*/_sysconfig_vars_*.json
SUBST_STAGE.native-config-make=	post-install
SUBST_FILES.native-config-make=	${DESTDIR}${PREFIX}/lib/python${PY_VER_SUFFIX}/config-${PY_VER_SUFFIX}/Makefile
_PY_NATIVE_TRIPLET=
.  if ${OPSYS} == "NetBSD"
_PY_NATIVE_TRIPLET=	-v triplet=${MACHINE_GNU_PLATFORM:Q}
.  endif
.  for stage in native-sysconfig native-config-make
SUBST_FILTER_CMD.${stage}=	${AWK} -v work=${WRKDIR:Q} -v source=${WRKSRC:Q} \
				-v ports=${PKGSRCDIR:Q} -v prefix=${PREFIX:Q} \
				-v owner=${BINOWN:Q} -v group=${BINGRP:Q} \
				${_PY_NATIVE_TRIPLET} \
				-f ${FILESDIR}/native-paths.awk
.  endfor
.endif

# http://bugs.python.org/issue13241
.if ${MACHINE_PLATFORM:MDarwin-1[12].*}
PKGSRC_COMPILER=	clang
PKG_CC=			clang
PKG_CXX=		clang++
.endif

# Used in socketmodule.c to determine if a sethostname declaration is required
CFLAGS.SunOS+=		-DPKGSRC_OPSYS_VERSION=${OPSYS_VERSION}
LIBS.SunOS+=		-lrt	# fdatasync()

LIBS.DragonFly+=	-lcrypt
LIBS.NetBSD+=		-lcrypt

PY_VER_SUFFIX=		3.15

.include "platname.mk"
PLIST_SUBST+=	PY_PLATNAME=${PY_PLATNAME:Q}

# Origin: EmberBSD (AI-assisted), retain the selected Darwin ABI and libffi.
.if ${OPSYS} == "Darwin"
.  if ${USE_CROSS_COMPILE:Uno:tl} != "yes"
# Keep compiler defaults and traceback names independent of the producer.
PKGREVISION=	8
MAKE_FLAGS+=	host_prefix=/usr/pkg host_exec_prefix=/usr/pkg
MAKE_FLAGS+=	COMPILEALL_OPTS=-j${MAKE_JOBS:U1}

SUBST_CLASSES+=		darwin-pyc-path
SUBST_STAGE.darwin-pyc-path=	pre-build
SUBST_FILES.darwin-pyc-path=	Makefile
SUBST_SED.darwin-pyc-path=	-e 's|-d [$$][(]LIBDEST[)]|-d lib/python${PY_VER_SUFFIX}|g'

.    if empty(OSX_SDK_PATH:M/*) || !exists(${OSX_SDK_PATH:U:Q}/.)
PKG_FAIL_REASON+= "Python315 native Darwin requires OSX_SDK_PATH to name an existing absolute ABI directory"
.    endif
.  endif
CONFIGURE_ENV+=		SDKROOT=${OSX_SDK_PATH:Q}
_PY_LIBFFI_CFLAGS=	-I${_CROSS_DESTDIR:U}${BUILDLINK_PREFIX.libffi}/include
_PY_LIBFFI_LIBS=		-L${_CROSS_DESTDIR:U}${BUILDLINK_PREFIX.libffi}/lib -lffi
CONFIGURE_ENV+=		LIBFFI_CFLAGS=${_PY_LIBFFI_CFLAGS:Q}
CONFIGURE_ENV+=		LIBFFI_LIBS=${_PY_LIBFFI_LIBS:Q}
.endif

# For Xcode 5 and up, we need to search the SDK path for headers, otherwise
# certain modules will not be built.
.if ${OPSYS} == "Darwin" && exists(${OSX_SDK_PATH:Q}/usr/include)
CFLAGS+=	-I${OSX_SDK_PATH:Q}/usr/include
.endif

LDFLAGS.SunOS+=	-lresolv

.for incdir in ${_OPSYS_INCLUDE_DIRS}
.  if exists(${incdir}/rpc/rpc.h)
HAVE_RPC_H=	yes
.  elif exists(${incdir}/tirpc/rpc/rpc.h)
CPPFLAGS+=	-I${incdir}/tirpc
HAVE_RPC_H=	yes
.  endif
.  if exists(${incdir}/rpcsvc/yp_prot.h)
HAVE_YP_PROT_H=	yes
.  elif exists(${incdir}/nsl/rpcsvc/yp_prot.h)
CPPFLAGS+=	-I${incdir}/nsl
HAVE_YP_PROT_H=	yes
.  endif
.endfor

PLIST_SUBST+=	PY_VER_SUFFIX=${PY_VER_SUFFIX:Q}

PRINT_PLIST_AWK+=	{ gsub(/${PY_PLATNAME}/, "$${PY_PLATNAME}") }
PRINT_PLIST_AWK+=	{ gsub(/python${PY_VER_SUFFIX}/, \
				"python$${PY_VER_SUFFIX}") }

TEST_TARGET=	test
INSTALL_TARGET=	altinstall

REPLACE_INTERPRETER+=	python
REPLACE.python.old=	.*python[^ ]*
REPLACE.python.new=	${PREFIX}/bin/python${PY_VER_SUFFIX}
REPLACE_FILES.python+=	Lib/base64.py
REPLACE_FILES.python+=	Lib/cProfile.py
REPLACE_FILES.python+=	Lib/encodings/rot_13.py
REPLACE_FILES.python+=	Lib/idlelib/pyshell.py
REPLACE_FILES.python+=	Lib/pdb.py
REPLACE_FILES.python+=	Lib/platform.py
REPLACE_FILES.python+=	Lib/profile.py
REPLACE_FILES.python+=	Lib/pydoc.py
REPLACE_FILES.python+=	Lib/quopri.py
REPLACE_FILES.python+=	Lib/smtplib.py
REPLACE_FILES.python+=	Lib/tabnanny.py
REPLACE_FILES.python+=	Lib/tarfile.py
REPLACE_FILES.python+=	Lib/test/bisect_cmd.py
REPLACE_FILES.python+=	Lib/test/crashers/recursive_call.py
REPLACE_FILES.python+=	Lib/test/curses_tests.py
REPLACE_FILES.python+=	Lib/test/re_tests.py
REPLACE_FILES.python+=	Lib/test/regrtest.py
REPLACE_FILES.python+=	Lib/test/support/smtpd.py
REPLACE_FILES.python+=	Lib/timeit.py
REPLACE_FILES.python+=	Lib/trace.py
REPLACE_FILES.python+=	Lib/turtledemo/__main__.py
REPLACE_FILES.python+=	Lib/turtledemo/bytedesign.py
REPLACE_FILES.python+=	Lib/turtledemo/clock.py
REPLACE_FILES.python+=	Lib/turtledemo/forest.py
REPLACE_FILES.python+=	Lib/turtledemo/fractalcurves.py
REPLACE_FILES.python+=	Lib/turtledemo/lindenmayer.py
REPLACE_FILES.python+=	Lib/turtledemo/minimal_hanoi.py
REPLACE_FILES.python+=	Lib/turtledemo/paint.py
REPLACE_FILES.python+=	Lib/turtledemo/peace.py
REPLACE_FILES.python+=	Lib/turtledemo/penrose.py
REPLACE_FILES.python+=	Lib/turtledemo/planet_and_moon.py
REPLACE_FILES.python+=	Lib/turtledemo/sorting_animate.py
REPLACE_FILES.python+=	Lib/turtledemo/tree.py
REPLACE_FILES.python+=	Lib/turtledemo/yinyang.py
REPLACE_FILES.python+=	Lib/webbrowser.py

# XXX: It might be needed to add manually more paths like ${PREFIX}/qt5/lib
# Test: python -c 'from ctypes.util import find_library; print(find_library("ffi"));'
SUBST_CLASSES+=		findlib
SUBST_MESSAGE.findlib=	Fixing find_library().
SUBST_STAGE.findlib=	pre-configure
SUBST_FILES.findlib=	Lib/ctypes/macholib/dyld.py
SUBST_FILES.findlib+=	Lib/ctypes/util.py
SUBST_SED.findlib=	-e 's,/usr/local,${PREFIX},'
SUBST_SED.findlib+=	-e "s!\('-Wl,-t'\)!'${COMPILER_RPATH_FLAG}${PREFIX}/lib', '-L${PREFIX}/lib', \1!"
SUBST_NOOP_OK.findlib=	yes

.include "options.mk"

CHECK_INTERPRETER_SKIP+=	lib/python${PY_VER_SUFFIX}/test/archivetestdata/exe_with_z64
CHECK_INTERPRETER_SKIP+=	lib/python${PY_VER_SUFFIX}/test/archivetestdata/exe_with_zip
CHECK_INTERPRETER_SKIP+=	lib/python${PY_VER_SUFFIX}/test/archivetestdata/header.sh
CHECK_INTERPRETER_SKIP+=	lib/python${PY_VER_SUFFIX}/test/ziptestdata/exe_with_z64
CHECK_INTERPRETER_SKIP+=	lib/python${PY_VER_SUFFIX}/test/ziptestdata/exe_with_zip
CHECK_INTERPRETER_SKIP+=	lib/python${PY_VER_SUFFIX}/test/ziptestdata/header.sh
CHECK_INTERPRETER_SKIP+=	lib/python${PY_VER_SUFFIX}/venv/scripts/posix/pydoc

# contain CONFIGURE_ARGS and CONFIGURE_ENV
CHECK_WRKREF_SKIP+=	lib/python${PY_VER_SUFFIX}/_sysconfig*
CHECK_WRKREF_SKIP+=	lib/python${PY_VER_SUFFIX}/__pycache__/_sysconfigdata*
CHECK_WRKREF_SKIP+=	lib/python${PY_VER_SUFFIX}/config-${PY_VER_SUFFIX}/Makefile

INSTALLATION_DIRS+=	lib/python${PY_VER_SUFFIX}/site-packages

pre-install: setuptools-preinstall
.PHONY: setuptools-preinstall
setuptools-preinstall:
	${INSTALL_DATA} ${.CURDIR}/../../devel/py-setuptools/files/_distutils_system_mod \
		${DESTDIR}${PREFIX}/lib/python${PY_VER_SUFFIX}/site-packages/_distutils_system_mod.py

# for testing
ALLOW_NETWORK_ACCESS=	yes

.if ${OPSYS} == "Linux"
.include "../../databases/gdbm_compat/buildlink3.mk"
.endif
.include "../../archivers/bzip2/buildlink3.mk"
.include "../../archivers/xz/buildlink3.mk"
.include "../../archivers/zstd/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/gettext-lib/buildlink3.mk"
.if ${USE_BUILTIN.gettext:U:tl} == no
CONFIGURE_ENV+=		ac_cv_lib_intl_textdomain=yes
.endif
.include "../../devel/libffi/buildlink3.mk"
.include "../../devel/libuuid/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../math/mpdecimal/buildlink3.mk"
.if ${OPSYS} == NetBSD && ${OPSYS_VERSION} < 119905
PREFER.expat=	pkgsrc # needs expat_config.h
.endif
.include "../../textproc/expat/buildlink3.mk"
.include "../../mk/atomic64.mk"
# Linux uses the gdbm_compat NDBM provider included above.
.if ${OPSYS} != "Linux"
.include "../../mk/bdb.buildlink3.mk"
.endif
.include "../../mk/curses.buildlink3.mk"
.include "../../mk/dlopen.buildlink3.mk"
.include "../../mk/oss.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
