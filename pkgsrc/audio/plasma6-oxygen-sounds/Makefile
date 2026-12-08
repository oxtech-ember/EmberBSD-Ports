# $NetBSD: Makefile,v 1.5 2026/09/06 10:23:28 markd Exp $

DISTNAME=	oxygen-sounds-${PLASMAVER}
PKGREVISION=	1
CATEGORIES=	audio

HOMEPAGE=	https://kde.org/plasma-desktop/
COMMENT=	Oxygen Sound Theme for Plasma
LICENSE=	gnu-lgpl-v3

.include "../../meta-pkgs/kde/plasma6.mk"

CMAKE_CONFIGURE_ARGS+=	-DBUILD_WITH_QT6=ON

# Qt selects the KDE installation paths at configure time.
BUILDLINK_DEPMETHOD.qt6-qtbase=	build
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
