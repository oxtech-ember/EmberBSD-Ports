# $NetBSD: Makefile,v 1.46 2026/09/02 19:00:44 wiz Exp $

COMMENT=	Advanced Linux Sound Architecture (ALSA) - PulseAudio plugin
PKGNAME=	${DISTNAME:S/plugins/plugins-pulse/}
.include "../../audio/alsa-plugins-oss/Makefile.common"

BUILD_DIRS=	pulse

.include "../../audio/pulseaudio/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
