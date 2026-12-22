# SPDX-License-Identifier: 2-clause-bsd
# XlibRelocate.h maps these defaults to the loaded library at run time.
# Keep the real prefix for the install rules and the SDK archive prefix for C.
.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes"
X11_ARCHIVE_PREFIX=		/usr/pkg
.  if ${PREFIX:U${LOCALBASE}} != ${X11_ARCHIVE_PREFIX}
SUBST_CLASSES+=			x11-defaults
SUBST_STAGE.x11-defaults=	post-configure
SUBST_FILES.x11-defaults=	${X11_RELOC_CONFIG}
SUBST_SED.x11-defaults=		-e 's|${PREFIX}/|${X11_ARCHIVE_PREFIX}/|g'
SUBST_SED.x11-defaults+=	-e 's|"${PREFIX}"|"${X11_ARCHIVE_PREFIX}"|g'
.  endif
.endif
