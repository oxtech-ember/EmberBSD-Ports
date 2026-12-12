# $NetBSD: Makefile,v 1.9 2026/09/02 19:03:43 wiz Exp $

PKGNAME=	${DISTNAME:S/plugins/plugins1/:S/-good/-v4l2/}
PKGREVISION=	1
CATEGORIES=	multimedia gnome

COMMENT=	Open source multimedia framework - Webcam plugin

GST_PLUGINS+=	v4l2

.include "../../mk/bsd.prefs.mk"

.if ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
# The target provides the native V4L2 ABI in sys/videoio.h. GStreamer's
# common recipe disables libv4l2 and GUdev unless explicitly selected.
PKGREVISION=	2
.else
GST_PLUGINS+=	v4l2-libv4l2
.include "../../graphics/libv4l/buildlink3.mk"
.endif

.include "../../multimedia/gst-plugins1-good/Makefile.common"
.include "../../mk/bsd.pkg.mk"
