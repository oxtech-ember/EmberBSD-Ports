# EmberBSD: offline VAD, Whisper.cpp, local response and eSpeak NG example.
DISTNAME=	EmberBSD-Examples
PKGNAME=	ember-voice-0.1.0
CATEGORIES=	audio
MASTER_SITES=	${MASTER_SITE_GITHUB:=oxtech-ember/}
GITHUB_PROJECT=	EmberBSD-Examples
GITHUB_TAG=	acc1eecf9c4a69745fc6c4584ed9d8849ea3377c
WRKSRC=		${WRKDIR}/${GITHUB_PROJECT}-${GITHUB_TAG}/ai/ember-voice

HOMEPAGE=	https://github.com/oxtech-ember/EmberBSD-Examples/tree/${GITHUB_TAG}/ai/ember-voice
COMMENT=	Offline VAD, speech recognition and spoken local response
LICENSE=	mit

USE_LANGUAGES=	# none
NO_BUILD=	yes

DEPENDS+=	ffmpeg9-[0-9]*:../../multimedia/ffmpeg9
DEPENDS+=	python315>=3.15.3:../../lang/python315
DEPENDS+=	whisper-cpp>=1.9.6:../../local-ai/whisper-cpp
DEPENDS+=	espeak-ng>=1.52.0:../../audio/espeak-ng

INSTALLATION_DIRS=	bin share/examples/ember-voice

do-install:
	${INSTALL_SCRIPT} ${WRKSRC}/ember_voice.py \
	    ${DESTDIR}${PREFIX}/bin/ember-voice
	${INSTALL_DATA} ${WRKSRC}/README.md ${WRKSRC}/LICENSE \
	    ${DESTDIR}${PREFIX}/share/examples/ember-voice
	${INSTALL_SCRIPT} ${WRKSRC}/vm.test \
	    ${DESTDIR}${PREFIX}/share/examples/ember-voice/vm.test

.include "../../mk/bsd.pkg.mk"
