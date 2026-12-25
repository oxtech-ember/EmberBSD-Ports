# $NetBSD: Makefile,v 1.32 2026/06/27 08:23:26 fox Exp $

DISTNAME=	wolfssl-5.9.4
CATEGORIES=	security
MASTER_SITES=	https://www.wolfssl.com/
EXTRACT_SUFX=	.zip
PKGREVISION=	4

MAINTAINER=	fox@NetBSD.org
HOMEPAGE=	https://www.wolfssl.com/
COMMENT=	Embedded SSL C-Library
LICENSE=	gnu-gpl-v3
USE_LANGUAGES=	c

PKG_OPTIONS_VAR=	PKG_OPTIONS.wolfssl
PKG_SUPPORTED_OPTIONS=	appliance cryptodev shared smallcache tests
PKG_SUGGESTED_OPTIONS=	shared tests
.include "../../mk/bsd.options.mk"

# Keep the session cache bounded for embedded clients when requested.
.if !empty(PKG_OPTIONS:Msmallcache)
CONFIGURE_ARGS+=	--enable-smallcache
.endif

GNU_CONFIGURE=		yes
CONFIGURE_ARGS+=	--disable-dependency-tracking
# The upstream examples and crypt tests are not installed by this package.
# Default to the package's prior test coverage; cross consumers can opt out.
.if !empty(PKG_OPTIONS:Mtests)
CONFIGURE_ARGS+=	--enable-examples
CONFIGURE_ARGS+=	--enable-crypttests
TEST_TARGET=	check
.else
CONFIGURE_ARGS+=	--disable-examples
CONFIGURE_ARGS+=	--disable-crypttests
.PHONY: do-test
do-test:
	@${ECHO_MSG} "WolfSSL tests are disabled; set PKG_OPTIONS.wolfssl=tests to run them"
	@${FALSE}
.endif
# AES-GCM with the hardware behind crypto(4).
.if !empty(PKG_OPTIONS:Mcryptodev)
CONFIGURE_ARGS+=	--enable-cryptocb
CPPFLAGS+=		-DWOLFSSL_NETBSD_CRYPTODEV -DWOLF_CRYPTO_CB_FREE
.endif
.if !empty(PKG_OPTIONS:Mappliance)
# One small library for curl and for wpa_supplicant with the personal
# profile, in one static program: "appliance -shared -tests".
# --enable-wpas=small is not correct here.  It also enables the external
# session cache, but not SESSION_CERTS, and curl then refuses a resumed
# TLS 1.3 connection.  Without the cache, curl makes a full handshake.
# Only one thread of the program can use TLS.
CONFIGURE_ARGS+=	--enable-curl
CONFIGURE_ARGS+=	--enable-tls13
CONFIGURE_ARGS+=	--enable-aesgcm=4bit
CONFIGURE_ARGS+=	--enable-chacha
CONFIGURE_ARGS+=	--enable-poly1305
CONFIGURE_ARGS+=	--enable-singlethreaded
CONFIGURE_ARGS+=	--enable-ecccustcurves
CONFIGURE_ARGS+=	--enable-md5
CONFIGURE_ARGS+=	--enable-cmac
CONFIGURE_ARGS+=	--enable-aeskeywrap
CONFIGURE_ARGS+=	--enable-sha384
CONFIGURE_ARGS+=	--enable-sha512
CONFIGURE_ARGS+=	--disable-oldtls
CONFIGURE_ARGS+=	--disable-asm
CPPFLAGS+=		-DWOLFSSL_PUBLIC_MP -DWOLFSSL_VALIDATE_ECC_IMPORT
CFLAGS+=		-ffunction-sections -fdata-sections
.else
CONFIGURE_ARGS+=	--enable-dh
CONFIGURE_ARGS+=	--enable-dsa
CONFIGURE_ARGS+=	--enable-dtls
CONFIGURE_ARGS+=	--enable-ecc
CONFIGURE_ARGS+=	--enable-ipv6
CONFIGURE_ARGS+=	--enable-keygen
CONFIGURE_ARGS+=	--enable-opensslextra
CONFIGURE_ARGS+=	--enable-wpas
CONFIGURE_ARGS+=	--enable-ripemd
CONFIGURE_ARGS+=	--enable-sha512
CONFIGURE_ARGS+=	--enable-sni
CONFIGURE_ARGS+=	--enable-ssh
CONFIGURE_ARGS+=	--enable-tls13
CONFIGURE_ARGS+=	--enable-tls13-draft18
.endif
.if !empty(PKG_OPTIONS:Mshared)
CONFIGURE_ARGS+=	--enable-shared
.else
CONFIGURE_ARGS+=	--disable-shared
.endif
CONFIGURE_ARGS+=	--enable-static

PKGCONFIG_OVERRIDE+=	support/wolfssl.pc.in

USE_LIBTOOL=	yes

# XXX: Mutex related test fails with error -9906 in NetBSD 7/8/9 but
# this has been fixed in -current, libpthread in 9.99.46 
.include "../../mk/bsd.pkg.mk"
