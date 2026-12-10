# Origin: EmberBSD contributors (AI-assisted).
V8_VERSION= 15.6.75.95
V8_REVISION= 1e0dfc8fd4d004631d09f93281e39a96b57aa9c3
DISTNAME= v8-${V8_VERSION}
PKGNAME= v8-source-${V8_VERSION}
PKGREVISION= 1
CATEGORIES= lang
MASTER_SITES= ${MASTER_SITE_GITHUB:=v8/}
GITHUB_PROJECT= v8
GITHUB_TAG= ${V8_REVISION}
WRKSRC= ${WRKDIR}/v8-${V8_REVISION}

MAINTAINER= pkgsrc-users@NetBSD.org
HOMEPAGE= https://v8.dev/
COMMENT= Shared V8 sources for runtime and browser builds
LICENSE= modified-bsd AND apache-2.0

NO_BUILD= yes
NO_CONFIGURE= yes
NO_ARCH= yes
USE_LANGUAGES= # source-only
USE_TOOLS+= find sort tar
PYTHON_FOR_BUILD_ONLY= tool
# stamp-source.py runs on the build host, not from the target LOCALBASE.
V8_STAMP_PYTHON= ${TOOL_PYTHONBIN}
GENERATE_PLIST= cd ${DESTDIR:Q}${PREFIX:Q} && ${FIND} share/v8-source \( -type f -o -type l \) -print | ${SORT};
# The payload is source for consumers that run its scripts with their own
# selected interpreters; nothing executes it from ${PREFIX}. pkgsrc skips
# share/doc and share/examples for the same reason.
CHECK_INTERPRETER_SKIP+= share/v8-source/*
INSTALLATION_DIRS= share/v8-source

post-extract:
	${FIND} ${WRKSRC:Q} \( -name '*.orig' -o -name '*.rej' \) -print > ${WRKDIR:Q}/v8-original-backups
	${TEST} ! -s ${WRKDIR:Q}/v8-original-backups || { ${ECHO_MSG} "V8 archive contains patch backup names"; exit 1; }

do-install:
	${TAR} --exclude '*.orig' --exclude '*.rej' -cf ${WRKDIR:Q}/v8-source-copy.tar -C ${WRKSRC:Q} .
	${TAR} -xf ${WRKDIR:Q}/v8-source-copy.tar -C ${DESTDIR:Q}${PREFIX:Q}/share/v8-source
	# pkg_add creates directories with its own mode, and the receipt records modes.
	# Use the SDK extraction modes: 0755 directories, 0755 or 0644 files.
	${CHMOD} -R u=rwX,go=rX ${DESTDIR:Q}${PREFIX:Q}/share/v8-source
	${V8_STAMP_PYTHON:Q} ${FILESDIR:Q}/stamp-source.py --sdk-source ${EMBERBSD_SDK_SOURCE:Q} \
	    --source ${DESTDIR:Q}${PREFIX:Q}/share/v8-source --pkgsrc-root ${PKGSRCDIR:Q}

.include "../../lang/python/tool.mk"
.include "../../mk/bsd.pkg.mk"
