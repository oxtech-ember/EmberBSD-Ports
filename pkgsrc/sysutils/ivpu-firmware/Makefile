# The version is the date in the firmware version string (20261028*MTL_CLIENT_SILICON...)
# of the pinned vpu_37xx_v1.bin.
DISTNAME=	ivpu-firmware-20261028
CATEGORIES=	sysutils

COMMENT=	Firmware image for the Intel NPU 3720 (Meteor Lake, Arrow Lake)
LICENSE=	ivpu-firmware-license
LICENSE_FILE=	${WRKSRC}/LICENSES/LICENSE.intel_vpu

# linux-firmware commit a438168b22e8 (2026-11-20) holds the pinned image.
LINUX_FIRMWARE=	a438168b22e855b19d446456d1dfc85e9638a4b2
LINUX_FIRMWARE_URL=	https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/plain

DIST_SUBDIR=	ivpu-firmware/${LINUX_FIRMWARE}
DISTFILES=	vpu_37xx_v1.bin WHENCE LICENSE.intel_vpu
SITES.vpu_37xx_v1.bin=	-${LINUX_FIRMWARE_URL}/intel/vpu/vpu_37xx_v1.bin?id=${LINUX_FIRMWARE}
SITES.WHENCE=	-${LINUX_FIRMWARE_URL}/WHENCE?id=${LINUX_FIRMWARE}
SITES.LICENSE.intel_vpu=	-${LINUX_FIRMWARE_URL}/LICENSES/LICENSE.intel_vpu?id=${LINUX_FIRMWARE}

WRKSRC=		${WRKDIR}
EXTRACT_ONLY=
NO_CONFIGURE=	yes
NO_BUILD=	yes

# ivpu(4) asks firmload(9) for intel/vpu/vpu_37xx_v1.bin
# (sys/dev/pci/ivpu/ivpu_fw.c in the OS).
INSTALLATION_DIRS=	libdata/firmware/intel/vpu \
			share/doc/ivpu-firmware \
			share/licenses/ivpu-firmware

do-extract:
	${MKDIR} ${WRKSRC}/intel/vpu ${WRKSRC}/LICENSES
	${CP} ${DISTDIR}/${DIST_SUBDIR}/vpu_37xx_v1.bin ${WRKSRC}/intel/vpu/
	${CP} ${DISTDIR}/${DIST_SUBDIR}/WHENCE ${WRKSRC}/
	${CP} ${DISTDIR}/${DIST_SUBDIR}/LICENSE.intel_vpu ${WRKSRC}/LICENSES/

do-install:
	${INSTALL_DATA} ${WRKSRC}/intel/vpu/vpu_37xx_v1.bin \
	    ${DESTDIR}${PREFIX}/libdata/firmware/intel/vpu/
	${INSTALL_DATA} ${WRKSRC}/WHENCE \
	    ${DESTDIR}${PREFIX}/share/doc/ivpu-firmware/
	${INSTALL_DATA} ${WRKSRC}/LICENSES/LICENSE.intel_vpu \
	    ${DESTDIR}${PREFIX}/share/licenses/ivpu-firmware/

.include "../../mk/bsd.pkg.mk"
