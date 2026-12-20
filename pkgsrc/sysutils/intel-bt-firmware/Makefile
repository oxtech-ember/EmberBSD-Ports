# The version is the date of the pinned linux-firmware commit.
DISTNAME=	intel-bt-firmware-20261123
CATEGORIES=	sysutils

COMMENT=	Firmware for the Intel Gale Peak Bluetooth controller
LICENSE=	intel-bt-firmware-license
LICENSE_FILE=	${WRKSRC}/LICENCE.ibt_firmware

LINUX_FIRMWARE=	a1ebb5ad7eae3caca60b8b3db5792cf43339ba58
LINUX_FIRMWARE_URL=	https://gitlab.com/kernel-firmware/linux-firmware/-/raw/${LINUX_FIRMWARE}

DIST_SUBDIR=	intel-bt-firmware/${LINUX_FIRMWARE}
IBT_IMAGES=	ibt-0291-0291.sfi ibt-0291-0291.ddc
DISTFILES=	${IBT_IMAGES} LICENCE.ibt_firmware
.for f in ${IBT_IMAGES}
SITES.${f}=	-${LINUX_FIRMWARE_URL}/intel/${f}
.endfor
SITES.LICENCE.ibt_firmware=	-${LINUX_FIRMWARE_URL}/LICENSES/LICENCE.ibt_firmware

WRKSRC=		${WRKDIR}
EXTRACT_ONLY=
NO_CONFIGURE=	yes
NO_BUILD=	yes

IBT_FWDIR=	libdata/firmware/intel

INSTALLATION_DIRS=	${IBT_FWDIR} share/licenses/intel-bt-firmware

do-extract:
.for f in ${DISTFILES}
	${CP} ${DISTDIR}/${DIST_SUBDIR}/${f} ${WRKSRC}/
.endfor

do-install:
.for f in ${IBT_IMAGES}
	${INSTALL_DATA} ${WRKSRC}/${f} ${DESTDIR}${PREFIX}/${IBT_FWDIR}/
.endfor
	${INSTALL_DATA} ${WRKSRC}/LICENCE.ibt_firmware \
	    ${DESTDIR}${PREFIX}/share/licenses/intel-bt-firmware/

.include "../../mk/bsd.pkg.mk"
