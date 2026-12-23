# $NetBSD: Makefile,v 1.50 2026/08/04 20:29:11 wiz Exp $
# Origin: EmberBSD (AI-assisted), current Apple source and target tool roles.

.include "../../net/mDNSResponder/Makefile.common"
PKGREVISION=	10

CATEGORIES=	net

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://developer.apple.com/bonjour/
COMMENT=	Apple's mDNS responder
LICENSE=	apache-2.0 AND modified-bsd

USE_LANGUAGES=	c c++

USE_TOOLS+=		gmake

MAKE_JOBS_SAFE=		no

WRKSRC=			${WRKDIR}/${GITHUB_PROJECT}-${GITHUB_PROJECT}-${PKGVER}
BUILD_DIRS=		mDNSPosix
BUILDDIR=		${WRKSRC}/mDNSPosix/build/prod

BUILDLINK_TRANSFORM+=	rm:-Werror

USE_GCC_RUNTIME=	yes

# File names with spaces
CHECK_PORTABILITY_SKIP+=	mDNSMacOSX/*

CHECK_RELRO_SKIP+=	lib/libdns_sd.${SO_SUFFIX}

MAKE_FLAGS.NetBSD+=	os=netbsd
MAKE_FLAGS.FreeBSD+=	os=freebsd
MAKE_FLAGS.OpenBSD+=	os=openbsd
MAKE_FLAGS.SunOS+=	os=solaris
MAKE_FLAGS.Linux+=	os=linux tls=no
MAKE_FLAGS.Darwin+=	os=x
MAKE_FLAGS.Darwin+=	SOOPTS=${_MDNS_DARWIN_SOOPTS:Q}
MAKE_FLAGS.*+=		os=netbsd
# Clients/Makefile has a separate host-uname check for libdns_sd linkage.
# Command arguments also reach the recursive client make invocation.
MAKE_FLAGS+=		SYSTEM=${OPSYS}

OPSYSVARS+=		SO_SUFFIX
SO_SUFFIX.Darwin=	dylib
SO_SUFFIX.*=		so
PLIST_SUBST+=		SO_SUFFIX=${SO_SUFFIX:Q}

# Set the dylib install ID while linking so no post-link load-command rewrite
# is needed. Keep the upstream LINKOPTS=-lSystem for executable links.
_MDNS_DARWIN_SOOPTS=	-dynamiclib -Wl,-install_name,${PREFIX}/lib/libdns_sd.dylib

BINARY=			mDNSClientPosix mDNSNetMonitor \
			mDNSProxyResponderPosix mDNSResponderPosix

SBINARY=		mdnsd

BUILD_DEFS+=		VARBASE

RCD_SCRIPTS=		mdnsd

# FIXME: replace by proper LDFLAGS handling
_WRAP_EXTRA_ARGS.CC+=	${_RELRO_LDFLAGS}
_WRAP_EXTRA_ARGS.CXX+=	${_RELRO_LDFLAGS}
CWRAPPERS_PREPEND.cc+=	${_RELRO_LDFLAGS}
CWRAPPERS_PREPEND.cxx+=	${_RELRO_LDFLAGS}

.include "../../mk/bsd.prefs.mk"

.if ${OPSYS} == "NetBSD"
PKGREVISION=	12
.endif
# Use the target VARBASE for both the daemon and its clients.
CFLAGS+=		-DPID_FILE=\"${VARBASE}/run/mdnsd/mdnsd.pid\"
CFLAGS+=		-DMDNS_UDS_SERVERPATH=\"${VARBASE}/run/mdnsd/mdnsd\"

# Only the Darwin default target builds the dnsextd lexer and parser.
.if ${OPSYS} == "Darwin"
USE_TOOLS+=		flex bison
.endif

.if !empty(MACHINE_PLATFORM:MSunOS-5.[0-9]-*)
.include "../../devel/librfuncs/buildlink3.mk"

MAKE_ENV+=	EXTRA_LIBS=${COMPILER_RPATH_FLAG}${BUILDLINK_PREFIX.librfuncs}/lib\ ${BUILDLINK_LDFLAGS.librfuncs:Q}
.else
MAKE_ENV+=	EXTRA_LIBS=
.endif

LDFLAGS.SunOS+=	-lsocket

PKG_OPTIONS_VAR=	PKG_OPTIONS.mDNSResponder
PKG_SUPPORTED_OPTIONS=	inet6
PKG_SUGGESTED_OPTIONS=	inet6

.include "../../mk/bsd.options.mk"

MDNS_USER?=		_mdnsd
MDNS_GROUP?=		_mdnsd

PKG_USERS_VARS+=	MDNS_USER
PKG_GROUPS_VARS+=	MDNS_GROUP
PKG_GROUPS=		${MDNS_GROUP}
PKG_USERS=		${MDNS_USER}:${MDNS_GROUP}

PKG_GECOS.${MDNS_USER}=	MDNS web server user
PKG_HOME.${MDNS_USER}=	/nonexistent
PKG_SHELL.${MDNS_USER}=	${NOLOGIN}

FILES_SUBST+=		MDNS_USER=${MDNS_USER}
FILES_SUBST+=		MDNS_GROUP=${MDNS_GROUP}

SUBST_CLASSES+=		user
SUBST_STAGE.user=	pre-configure
SUBST_MESSAGE.user=	Fixing unprivileged user name.
SUBST_FILES.user=	mDNSPosix/PosixDaemon.c
SUBST_SED.user=		-e 's,nobody,${MDNS_USER},g'

SUBST_CLASSES+=		prefix
SUBST_MESSAGE.prefix=	Setting prefix path
SUBST_STAGE.prefix=	pre-configure
SUBST_FILES.prefix=     Clients/Makefile
SUBST_VARS.prefix=      PREFIX

.if !empty(PKG_OPTIONS:Minet6)
MAKE_ENV+=	HAVE_IPV6=1
.endif

INSTALLATION_DIRS=	bin sbin lib include
INSTALLATION_DIRS+=	${PKGMANDIR}/man1 ${PKGMANDIR}/man8

do-install:
	for i in ${BINARY}; do \
		${INSTALL_PROGRAM} ${BUILDDIR}/$$i ${DESTDIR}${PREFIX}/bin; \
	done
	for i in ${SBINARY}; do \
		${INSTALL_PROGRAM} ${BUILDDIR}/$$i ${DESTDIR}${PREFIX}/sbin; \
	done
	${INSTALL_PROGRAM} ${WRKSRC}/Clients/build/dns-sd ${DESTDIR}${PREFIX}/bin
	${INSTALL_MAN} ${WRKSRC}/mDNSShared/dns-sd.1 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man1
	${INSTALL_MAN} ${WRKSRC}/mDNSShared/mDNSResponder.8 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man8/mdnsd.8
	${INSTALL_DATA} ${WRKSRC}/mDNSShared/dns_sd.h ${DESTDIR}${PREFIX}/include
	${INSTALL_LIB} ${BUILDDIR}/libdns_sd.${SO_SUFFIX} ${DESTDIR}${PREFIX}/lib

.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
