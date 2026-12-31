# $NetBSD$
#
# libsigrok 0.5.2 with the common serial, USB and C++ bindings.

DISTNAME=	libsigrok-0.5.2
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	https://sigrok.org/download/source/libsigrok/
MASTER_SITES+=	https://src.fedoraproject.org/repo/pkgs/libsigrok/${DISTNAME}${EXTRACT_SUFX}/sha512/cf673dad6280302d69050c29490621f66c6d6a73932d019a53ec3501316d3f2e23e7667a04f866dbe6ed73f86a63de73d2173e2b6cea563631d705e06f887092/
EXTRACT_SUFX=	.tar.gz

MAINTAINER=	ports@emberbsd.invalid
HOMEPAGE=	https://sigrok.org/wiki/Libsigrok
COMMENT=	Signal acquisition and instrument driver library
LICENSE=	gnu-gpl-v3

GNU_CONFIGURE=	yes
USE_LIBTOOL=	yes
USE_TOOLS+=	pkg-config gmake perl
USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++17
CXXFLAGS+=	-std=c++17
CONFIGURE_ENV+=	PYTHON=${TOOL_PYTHONBIN:Q}

CONFIGURE_ARGS+=	--enable-all-drivers
CONFIGURE_ARGS+=	--enable-cxx
CONFIGURE_ARGS+=	--disable-python --disable-ruby --disable-java

TOOL_DEPENDS+=	doxygen-[0-9]*:../../devel/doxygen

.include "../../archivers/libzip/buildlink3.mk"
.include "../../comms/libserialport/buildlink3.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/glibmm2.68/buildlink3.mk"
.include "../../devel/libusb1/buildlink3.mk"
.include "../../lang/python/tool.mk"
.include "../../mk/bsd.pkg.mk"
