# The version is the version of the GSP-RM firmware that nouveau618 asks for.
DISTNAME=	nvidia-gsp-firmware-570.144
CATEGORIES=	sysutils

COMMENT=	NVIDIA GSP firmware for the nouveau driver (GB202 to GB207)
LICENSE=	nvidia-firmware-license
LICENSE_FILE=	${WRKSRC}/LICENSES/LICENCE.nvidia

LINUX_FIRMWARE=	4ee5122b3f58e4c07951746c4425e2f4f42e860f
LINUX_FIRMWARE_URL=	https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/plain

DIST_SUBDIR=	nvidia-gsp-firmware/${LINUX_FIRMWARE}
GB202_IMAGES=	bootloader-570.144.bin fmc-570.144.bin
GSP_IMAGE=	gsp-570.144.bin
DISTFILES=	${GB202_IMAGES} ${GSP_IMAGE} WHENCE LICENCE.nvidia
.for f in ${GB202_IMAGES}
SITES.${f}=	-${LINUX_FIRMWARE_URL}/nvidia/gb202/gsp/${f}?id=${LINUX_FIRMWARE}
.endfor
# linux-firmware links nvidia/gb202/gsp/gsp-570.144.bin to the ga102 file.
SITES.${GSP_IMAGE}=	-${LINUX_FIRMWARE_URL}/nvidia/ga102/gsp/${GSP_IMAGE}?id=${LINUX_FIRMWARE}
SITES.WHENCE=	-${LINUX_FIRMWARE_URL}/WHENCE?id=${LINUX_FIRMWARE}
SITES.LICENCE.nvidia=	-${LINUX_FIRMWARE_URL}/LICENCE.nvidia?id=${LINUX_FIRMWARE}

WRKSRC=		${WRKDIR}
EXTRACT_ONLY=
NO_CONFIGURE=	yes
NO_BUILD=	yes

# The driver asks firmload(9) for nvidia/<chip>/gsp/<image>; the directory is
# the name of its device, nouveaukms (sys/external/bsd/drm2/drm618 in the OS).
NV_FWDIR=	libdata/firmware/nouveaukms/nvidia

INSTALLATION_DIRS=	${NV_FWDIR}/gb202/gsp \
			share/doc/nvidia-gsp-firmware \
			share/licenses/nvidia-gsp-firmware

do-extract:
	${MKDIR} ${WRKSRC}/gsp ${WRKSRC}/LICENSES
.for f in ${GB202_IMAGES} ${GSP_IMAGE}
	${CP} ${DISTDIR}/${DIST_SUBDIR}/${f} ${WRKSRC}/gsp/
.endfor
	${CP} ${DISTDIR}/${DIST_SUBDIR}/WHENCE ${WRKSRC}/
	${CP} ${DISTDIR}/${DIST_SUBDIR}/LICENCE.nvidia ${WRKSRC}/LICENSES/

do-install:
.for f in ${GB202_IMAGES} ${GSP_IMAGE}
	${INSTALL_DATA} ${WRKSRC}/gsp/${f} ${DESTDIR}${PREFIX}/${NV_FWDIR}/gb202/gsp/
.endfor
.for chip in gb203 gb205 gb206 gb207
	${LN} -s gb202 ${DESTDIR}${PREFIX}/${NV_FWDIR}/${chip}
.endfor
	${INSTALL_DATA} ${WRKSRC}/WHENCE \
	    ${DESTDIR}${PREFIX}/share/doc/nvidia-gsp-firmware/
	${INSTALL_DATA} ${WRKSRC}/LICENSES/LICENCE.nvidia \
	    ${DESTDIR}${PREFIX}/share/licenses/nvidia-gsp-firmware/

.include "../../mk/bsd.pkg.mk"
