# $NetBSD: Makefile,v 1.18 2023/11/23 16:29:34 ryoon Exp $

COMMENT=	Advanced Linux Sound Architecture (ALSA) - OSS plugin
PKGNAME=	${DISTNAME:S/plugins/plugins-oss/}
.include "../../audio/alsa-plugins-oss/Makefile.common"

.include "../../mk/bsd.prefs.mk"

SUBST_CLASSES+=		audiodev
SUBST_STAGE.audiodev=	pre-configure
SUBST_FILES.audiodev=	oss/50-oss.conf
SUBST_VARS.audiodev=	DEVOSSAUDIO

CFLAGS.SunOS+=	-DSOUND_MIXER_PHONEIN=SOUND_MIXER_PHONE
CFLAGS.SunOS+=	-DSOUND_MIXER_PHONEOUT=SOUND_MIXER_MONO
CFLAGS.SunOS+=	-DSOUND_MIXER_MONITOR=SOUND_MIXER_DEPTH
CFLAGS.SunOS+=	-Du_int8_t=uint8_t -Du_int16_t=uint16_t
CFLAGS.SunOS+=	-Du_int32_t=uint32_t -Du_int64_t=uint64_t

CFLAGS+=	-DDEVOSSAUDIO=\"${DEVOSSAUDIO:U/dev/dsp}\"
LIBS+=		${LIBOSSAUDIO}

BUILD_DIRS=	oss

EGDIR=			${PREFIX}/share/examples/${PKGBASE}
.if ${OPSYS} == "NetBSD"
# Load OSS before the user's settings. Keep the administrator's configuration.
MAKE_DIRS+=		${PKG_SYSCONFDIR}/alsa/conf.d
CONF_FILES+=		${EGDIR}/asoundrc ${PKG_SYSCONFDIR}/alsa/conf.d/90-oss.conf
.endif
INSTALLATION_DIRS+=	${EGDIR}
post-install:
	${INSTALL_DATA} "${FILESDIR}/asoundrc.example" \
		"${DESTDIR}${EGDIR}/asoundrc"

.include "../../mk/oss.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
