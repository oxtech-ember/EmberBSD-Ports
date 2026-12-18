# $NetBSD$

DISTNAME=	heimdal-7.9.0
MASTER_SITES=	https://github.com/heimdal/heimdal/archive/refs/tags/
WRKSRC=		${WRKDIR}/heimdal-${DISTNAME}

# The release tag contains the Autotools inputs. Use the same generators
# and patches for the native tools and the target libraries.
USE_TOOLS+=	autoconf automake autoreconf libtoolize gmake

post-patch:
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} autoreconf -fi
