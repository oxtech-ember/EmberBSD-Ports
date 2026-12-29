# $NetBSD: Makefile,v 1.1 2026/04/14 13:20:25 kikadf Exp $
# Origin: pkgsrc, updated for EmberBSD (AI-assisted).

DISTNAME=	swayidle-1.9.1
CATEGORIES=	wayland
MASTER_SITES=	${MASTER_SITE_GITHUB:=swaywm/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	kikadf.01@gmail.com
HOMEPAGE=	https://github.com/swaywm/swayidle
COMMENT=	Idle management daemon for Wayland
LICENSE=	mit

USE_TOOLS+=	pkg-config

MESON_ARGS+=	-Dwrap-mode=nofallback
MESON_ARGS+=	-Dman-pages=enabled
MESON_ARGS+=	-Dlogind=disabled

.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
MESON_BINARIES+=	scdoc
MESON_BINARY.scdoc=	${TOOLBASE}/bin/scdoc
.if defined(EMBERBSD_WAYLAND_SCANNER)
.include "../../devel/wayland-protocols/cross-scanner.mk"
.else
PKG_FAIL_REASON+= "Cross swayidle requires the validated native Wayland scanner"
.endif
.endif

.include "../../devel/meson/build.mk"
.include "../../textproc/scdoc/tool.mk"
.include "../../devel/wayland/buildlink3.mk"
.include "../../devel/wayland-protocols/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
