# $NetBSD$
#
# EmberBSD port: released protocol decoder engine and decoder set.

DISTNAME=	libsigrokdecode-0.5.3
CATEGORIES=	devel
MASTER_SITES=	https://sigrok.org/download/source/libsigrokdecode/
EXTRACT_SUFX=	.tar.gz

MAINTAINER=	ports@emberbsd.invalid
HOMEPAGE=	https://sigrok.org/wiki/Libsigrokdecode
COMMENT=	Protocol decoder engine and protocol decoder collection
LICENSE=	gnu-gpl-v3

GNU_CONFIGURE=	yes
USE_LIBTOOL=	yes
USE_TOOLS+=	pkg-config gmake perl
USE_LANGUAGES=	c
CONFIGURE_ENV+=	PYTHON3=${TOOL_PYTHONBIN:Q} PYTHON=${TOOL_PYTHONBIN:Q}
MAKE_ENV+=	PYTHON3=${TOOL_PYTHONBIN:Q} PYTHON=${TOOL_PYTHONBIN:Q}

.include "../../devel/glib2/buildlink3.mk"
.include "../../lang/python315/buildlink3.mk"
.include "../../lang/python/tool.mk"
.include "../../mk/bsd.pkg.mk"
