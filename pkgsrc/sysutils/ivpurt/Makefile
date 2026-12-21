# Userland runtime for the Intel NPU 3720: libivpurt and ivpurun.
# The sources are the ivpu directory of EmberBSD-Runtime. The build also
# needs the ELF loader of Intel (npu_compiler_elf) and the userland header
# of the ivpu(4) driver (ivpuio.h) from the OS sources.
DISTNAME=	EmberBSD-Runtime
PKGNAME=	ivpurt-0.1.0
CATEGORIES=	sysutils
MASTER_SITES=	${MASTER_SITE_GITHUB:=oxtech-ember/}
GITHUB_PROJECT=	EmberBSD-Runtime
GITHUB_TAG=	8576c66126710fa1b2b9c4d05e5aefac54647692
WRKSRC=		${WRKDIR}/${GITHUB_PROJECT}-${GITHUB_TAG}/ivpu

HOMEPAGE=	https://github.com/oxtech-ember/EmberBSD-Runtime/tree/${GITHUB_TAG}/ivpu
COMMENT=	Runtime and tool for networks on the Intel NPU 3720
LICENSE=	2-clause-bsd AND apache-2.0

# npu_compiler_elf: the loader of compiled NPU files.
NPU_ELF_REVISION=	5f0cf383811c2481fac8799b31bbe88d83e1562d
NPU_ELF_DISTFILE=	npu_compiler_elf-${NPU_ELF_REVISION}.tar.gz
# ivpuio.h: the revision of the OS sources that has the ioctl interface
# that the driver of the EmberBSD tree at this date implements.
IVPUIO_REVISION=	559e6d770a87c37f61bdd6b29df51a55e354acac

DIST_SUBDIR=	ivpurt/${GITHUB_TAG}
DISTFILES=	${_GITHUB_DEFAULT_DISTFILES} ${NPU_ELF_DISTFILE} ivpuio.h
EXTRACT_ONLY=	${_GITHUB_DEFAULT_DISTFILES} ${NPU_ELF_DISTFILE}
SITES.${NPU_ELF_DISTFILE}=	-https://github.com/openvinotoolkit/npu_compiler_elf/archive/${NPU_ELF_REVISION}.tar.gz
SITES.ivpuio.h=	-https://raw.githubusercontent.com/oxtech-ember/EmberBSD/${IVPUIO_REVISION}/sys/dev/pci/ivpu/ivpuio.h

USE_LANGUAGES=	c c++
USE_CXX_FEATURES=	c++17
TEST_TARGET=	test

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DNPU_ELF_SOURCE_DIR=${WRKDIR}/npu_compiler_elf-${NPU_ELF_REVISION}
CMAKE_CONFIGURE_ARGS+=	-DEMBERBSD_SYS_DIR=${WRKDIR}/sys-include
# Keep the RUNPATH from the pkgsrc link wrapper, as ember-wifi does.
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_SKIP_INSTALL_RPATH:BOOL=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_SKIP_RPATH:BOOL=FALSE

# The runtime includes <dev/pci/ivpu/ivpuio.h>: put the header into a
# directory that only this build uses.
post-extract:
	${MKDIR} ${WRKDIR}/sys-include/dev/pci/ivpu
	${CP} ${DISTDIR}/${DIST_SUBDIR}/ivpuio.h \
	    ${WRKDIR}/sys-include/dev/pci/ivpu/ivpuio.h

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
