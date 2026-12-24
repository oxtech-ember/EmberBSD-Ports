# EmberBSD: current upstream PCI ID data snapshot.
DISTNAME=	pci.ids
PKGNAME=	pciids-20261218
CATEGORIES=	misc
MASTER_SITES=	${MASTER_SITE_GITHUB:=pciutils/}
GITHUB_PROJECT=	pciids
GITHUB_TAG=	623ee2b88f3009fa970de859611a504b021effaf
WRKSRC=		${WRKDIR}/pciids-${GITHUB_TAG}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://pci-ids.ucw.cz/
COMMENT=	Current snapshot of the PCI ID database
LICENSE=	modified-bsd OR gnu-gpl-v2

INSTALLATION_DIRS=	share/pciids
USE_LANGUAGES=	# none
NO_CONFIGURE=	yes
NO_BUILD=	yes

do-install:
	${INSTALL_DATA} ${WRKSRC}/pci.ids ${DESTDIR}${PREFIX}/share/pciids

# Reissue the netbsd-11 amd64 package without the 11.99.11 label.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	1 # base: EmberBSD 11.2
.endif

.include "../../mk/bsd.pkg.mk"
