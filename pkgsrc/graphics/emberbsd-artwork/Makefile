# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Install the EmberBSD logo and wallpapers.
DISTNAME=	emberbsd-artwork-1.0
CATEGORIES=	graphics
MASTER_SITES=
DISTFILES=

MAINTAINER=	oxtech-ember@users.noreply.github.com
HOMEPAGE=	https://github.com/oxtech-ember/EmberBSD
COMMENT=	EmberBSD flame logo and Plasma wallpapers
LICENSE=	2-clause-bsd

NO_CONFIGURE=	yes
NO_BUILD=	yes
USE_LANGUAGES=	# none

# files/branding: oxtech-ember/EmberBSD ember/branding/emberbsd-logo.{png,svg}.
# files/wallpapers: owner-approved images (2026-10-23), generated with the
# OpenAI image_gen tool from the official mascot. KEY:WIDTHxHEIGHT.
WALLPAPERS=	01-amber-glass:1672x941 02-paper-atelier:1672x941 \
		03-retro-orbit:1672x940 04-quiet-pattern:1672x941 \
		05-creators-desk:1672x941 lock-dark:1672x941 \
		original-light-landscape:1672x941 waiting-dark:1672x941

INSTALLATION_DIRS=	share/emberbsd/branding

do-install:
	${INSTALL_DATA} ${FILESDIR}/branding/emberbsd-logo.png \
	    ${FILESDIR}/branding/emberbsd-logo.svg \
	    ${DESTDIR}${PREFIX}/share/emberbsd/branding/
.for w in ${WALLPAPERS}
	${INSTALL_DATA_DIR} \
	    ${DESTDIR}${PREFIX}/share/wallpapers/EmberBSD-${w:C/:.*//}/contents/images
	${INSTALL_DATA} ${FILESDIR}/wallpapers/${w:C/:.*//}.json \
	    ${DESTDIR}${PREFIX}/share/wallpapers/EmberBSD-${w:C/:.*//}/metadata.json
	${INSTALL_DATA} ${FILESDIR}/wallpapers/${w:C/:.*//}.png \
	    ${DESTDIR}${PREFIX}/share/wallpapers/EmberBSD-${w:C/:.*//}/contents/images/${w:C/.*://}.png
.endfor

.include "../../mk/bsd.pkg.mk"
