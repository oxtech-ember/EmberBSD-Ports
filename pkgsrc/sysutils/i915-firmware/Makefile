# The version is the date of the linux-firmware release (tag) whose files are pinned.
DISTNAME=	i915-firmware-20261124
CATEGORIES=	sysutils

COMMENT=	Firmware images for the Intel graphics of Raptor Lake S
LICENSE=	i915-firmware-license
LICENSE_FILE=	${WRKSRC}/LICENSES/LICENSE.i915

LINUX_FIRMWARE=	c46910a4cbd8332ac45205424c5383dfbcb99ac5
LINUX_FIRMWARE_URL=	https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/plain

DIST_SUBDIR=	i915-firmware/${LINUX_FIRMWARE}
I915_IMAGES=	adls_dmc_ver2_01.bin tgl_guc_70.bin tgl_huc.bin
DISTFILES=	${I915_IMAGES} WHENCE LICENSE.i915
.for f in ${I915_IMAGES}
SITES.${f}=	-${LINUX_FIRMWARE_URL}/i915/${f}?id=${LINUX_FIRMWARE}
.endfor
SITES.WHENCE=	-${LINUX_FIRMWARE_URL}/WHENCE?id=${LINUX_FIRMWARE}
SITES.LICENSE.i915=	-${LINUX_FIRMWARE_URL}/LICENSES/LICENSE.i915?id=${LINUX_FIRMWARE}

WRKSRC=		${WRKDIR}
EXTRACT_ONLY=
NO_CONFIGURE=	yes
NO_BUILD=	yes

# The driver asks firmload(9) for i915/<image>; the directory is the name of its
# device, i915kms (sys/external/bsd/drm2/drm618/README in the OS).
I915_FWDIR=	libdata/firmware/i915kms/i915

INSTALLATION_DIRS=	${I915_FWDIR} \
			share/doc/i915-firmware \
			share/licenses/i915-firmware

do-extract:
	${MKDIR} ${WRKSRC}/i915 ${WRKSRC}/LICENSES
.for f in ${I915_IMAGES}
	${CP} ${DISTDIR}/${DIST_SUBDIR}/${f} ${WRKSRC}/i915/
.endfor
	${CP} ${DISTDIR}/${DIST_SUBDIR}/WHENCE ${WRKSRC}/
	${CP} ${DISTDIR}/${DIST_SUBDIR}/LICENSE.i915 ${WRKSRC}/LICENSES/

do-install:
.for f in ${I915_IMAGES}
	${INSTALL_DATA} ${WRKSRC}/i915/${f} ${DESTDIR}${PREFIX}/${I915_FWDIR}/
.endfor
	${INSTALL_DATA} ${WRKSRC}/WHENCE \
	    ${DESTDIR}${PREFIX}/share/doc/i915-firmware/
	${INSTALL_DATA} ${WRKSRC}/LICENSES/LICENSE.i915 \
	    ${DESTDIR}${PREFIX}/share/licenses/i915-firmware/

.include "../../mk/bsd.pkg.mk"
