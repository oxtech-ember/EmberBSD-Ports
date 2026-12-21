# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).

DISTNAME=	libverto-0.3.2
CATEGORIES=	devel
MASTER_SITES=	${MASTER_SITE_GITHUB:=latchset/}
GITHUB_RELEASE=	${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/latchset/libverto
COMMENT=	Portable event loop interface with the libevent backend
LICENSE=	mit

# Older Kerberos packages installed a private copy under the same prefix.
CONFLICTS+=	mit-krb5<1.22.5nb1 mit-krb5-devel<1.22.5nb1

GNU_CONFIGURE=	yes
USE_LIBTOOL=	yes
USE_TOOLS+=	pkg-config
CONFIGURE_ARGS+=	--with-libevent=builtin
CONFIGURE_ARGS+=	--without-libev
CONFIGURE_ARGS+=	--without-glib
PKGCONFIG_OVERRIDE+=	libverto.pc.in

# Static consumers also need the selected backend.
post-patch:
	${ECHO} 'Requires.private: libevent' >> ${WRKSRC}/libverto.pc.in

.include "../../devel/libevent/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
