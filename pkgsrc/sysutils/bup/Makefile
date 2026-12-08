# $NetBSD: Makefile,v 1.75 2026/01/29 00:35:05 gdt Exp $

DISTNAME=	bup-0.34.1
CATEGORIES=	sysutils
MASTER_SITES=	${MASTER_SITE_GITHUB:=bup/}
EXTRACT_SUFX=	.tar.gz

# Generated manual pages for the exact source release.
MAN_TAG=	8379be01a941a3c4ff1efe73342e99d9f570fb68
MAN_DISTFILE=	bup-man-${MAN_TAG}${EXTRACT_SUFX}
SITES.${MAN_DISTFILE}=	-${MASTER_SITE_GITHUB:=bup/bup/archive/}${MAN_TAG}${EXTRACT_SUFX}
DISTFILES=	${DEFAULT_DISTFILES} ${MAN_DISTFILE}

MAINTAINER=	gdt@NetBSD.org
HOMEPAGE=	https://github.com/bup/bup
COMMENT=	Highly efficient file backup system based on the git packfile format
LICENSE=	gnu-lgpl-v2 AND 2-clause-bsd

USE_LANGUAGES=	c
USE_TOOLS+=	bash gmake perl:run pkg-config
HAS_CONFIGURE=	yes

# On macOS 10.13, building bup fails with defaults but builds with
# USE_CWRAPPERS=no.   The error is
#   Looking for cpp (/path/to/pkgsrc/sysutils/bup/work/.cwrapper/bin/cpp) (can't run cpp as a pipeline)

DEPENDS+=	par2-[0-9]*:../../archivers/par2
DEPENDS+=	${PYPKGPREFIX}-tornado-[0-9]*:../../www/py-tornado
DEPENDS+=	git-base-[0-9]*:../../devel/git-base
TEST_DEPENDS+=	${PYPKGPREFIX}-test-[0-9]*:../../devel/py-test
TEST_DEPENDS+=	${PYPKGPREFIX}-test-xdist-[0-9]*:../../devel/py-test-xdist
TEST_DEPENDS+=	rsync-[0-9]*:../../net/rsync

PYTHON_VERSIONS_INCOMPATIBLE=	27 # py-tornado

DIST_MANPAGES=		${WRKDIR}/bup-${MAN_TAG}/man

# Note that tests 1) will fail on a fs mounted noatime and 2) need a
# lot of space, perhaps 1 GB.
# Tests fail on netbsd-9 because of non-portable use of script(1)
# introduced in 0.33.9.  Reported upstream by email 20250830.
TEST_TARGET=	test
# \todo Pass MAKE_JOBS into "gmake test" via -j.
TEST_ENV+=	TZ=UTC

MAKE_FILE=	GNUmakefile
MAKE_FLAGS+=	PREFIX=${LOCALBASE}
MAKE_FLAGS+=	MANDIR=${PREFIX}/${PKGMANDIR}

.include "../../mk/bsd.prefs.mk"

.if ${USE_CROSS_COMPILE:tl} == "yes"
CONFIGURE_ENV+=	BUP_CROSS_OS=${OPSYS:Q}
CONFIGURE_ENV+=	BUP_PYTHON_CONFIG=${_CROSS_DESTDIR}${LOCALBASE}/bin/python${PYVERSSUFFIX}-config
MAKE_FLAGS+=	BUP_PACKAGE_ONLY=yes
MAKE_FLAGS+=	BUP_INSTALL_PYTHON=${EMBERBSD_CROSS_BUILD_PYTHON:Q}
.else
CONFIGURE_ENV+=	BUP_PYTHON_CONFIG=${LOCALBASE}/bin/python${PYVERSSUFFIX}-config
.endif

# Even if converters/pandoc is installed, pretend as if it weren't.
MAKE_FLAGS+=	PANDOC=

REPLACE_BASH+=		lib/cmd/bup-import-rdiff-backup
REPLACE_INTERPRETER+=	build-bash
REPLACE.build-bash.old=	.*bash
REPLACE.build-bash.new=	${TOOLS_PATH.bash}
REPLACE_FILES.build-bash+=		dev/checksum
REPLACE_FILES.build-bash+=		dev/compare-trees
REPLACE_FILES.build-bash+=		dev/configure-sampledata
REPLACE_FILES.build-bash+=		dev/force-delete
REPLACE_FILES.build-bash+=		dev/git-cat-tree
REPLACE_FILES.build-bash+=		dev/perf-glance
REPLACE_FILES.build-bash+=		dev/prep-for-debianish-build
REPLACE_FILES.build-bash+=		dev/prep-for-macos-build
REPLACE_FILES.build-bash+=		dev/refresh
REPLACE_FILES.build-bash+=		dev/sync-tree
REPLACE_FILES.build-bash+=		dev/system-info
REPLACE_FILES.build-bash+=		dev/update-checkout-info
REPLACE_FILES.build-bash+=		dev/update-doc-branches
REPLACE_FILES.build-bash+=		dev/validate-python
REPLACE_FILES.build-bash+=		pylint
REPLACE_FILES.build-bash+=		test/ext/test-cat-file
REPLACE_FILES.build-bash+=		test/ext/test-comparative-split-join
REPLACE_FILES.build-bash+=		test/ext/test-compression
REPLACE_FILES.build-bash+=		test/ext/test-drecurse
REPLACE_FILES.build-bash+=		test/ext/test-fsck
REPLACE_FILES.build-bash+=		test/ext/test-fuse
REPLACE_FILES.build-bash+=		test/ext/test-gc
REPLACE_FILES.build-bash+=		test/ext/test-help
REPLACE_FILES.build-bash+=		test/ext/test-import-duplicity
REPLACE_FILES.build-bash+=		test/ext/test-import-rdiff-backup
REPLACE_FILES.build-bash+=		test/ext/test-index
REPLACE_FILES.build-bash+=		test/ext/test-index-check-device
REPLACE_FILES.build-bash+=		test/ext/test-index-clear
REPLACE_FILES.build-bash+=		test/ext/test-index-save-type-change
REPLACE_FILES.build-bash+=		test/ext/test-list-idx
REPLACE_FILES.build-bash+=		test/ext/test-ls
REPLACE_FILES.build-bash+=		test/ext/test-ls-remote
REPLACE_FILES.build-bash+=		test/ext/test-main
REPLACE_FILES.build-bash+=		test/ext/test-meta
REPLACE_FILES.build-bash+=		test/ext/test-misc
REPLACE_FILES.build-bash+=		test/ext/test-on
REPLACE_FILES.build-bash+=		test/ext/test-packsizelimit
REPLACE_FILES.build-bash+=		test/ext/test-redundant-saves
REPLACE_FILES.build-bash+=		test/ext/test-restore-map-owner
REPLACE_FILES.build-bash+=		test/ext/test-restore-single-file
REPLACE_FILES.build-bash+=		test/ext/test-rm
REPLACE_FILES.build-bash+=		test/ext/test-rm-between-index-and-save
REPLACE_FILES.build-bash+=		test/ext/test-save-creates-no-unrefs
REPLACE_FILES.build-bash+=		test/ext/test-save-data-race
REPLACE_FILES.build-bash+=		test/ext/test-save-errors
REPLACE_FILES.build-bash+=		test/ext/test-save-restore
REPLACE_FILES.build-bash+=		test/ext/test-save-restore-excludes
REPLACE_FILES.build-bash+=		test/ext/test-save-smaller
REPLACE_FILES.build-bash+=		test/ext/test-save-strip-graft
REPLACE_FILES.build-bash+=		test/ext/test-save-symlink-race
REPLACE_FILES.build-bash+=		test/ext/test-save-with-valid-parent
REPLACE_FILES.build-bash+=		test/ext/test-sparse-files
REPLACE_FILES.build-bash+=		test/ext/test-split-join
REPLACE_FILES.build-bash+=		test/ext/test-tz
REPLACE_FILES.build-bash+=		test/ext/test-web
REPLACE_FILES.build-bash+=		test/ext/test-xdev

DOCDIR=			share/doc/${PKGBASE}

INSTALLATION_DIRS+=	${PKGMANDIR}/man1 ${PKGMANDIR}/man5 ${DOCDIR}

do-configure:
	cd ${WRKSRC} && ${SETENV} ${CONFIGURE_ENV} ${TOOLS_PATH.bash} \
	    ./configure ${CONFIGURE_ARGS}

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/${DOCDIR}
	${INSTALL_DATA} ${FILESDIR}/BSD-NOTICES ${DESTDIR}${PREFIX}/${DOCDIR}
	${INSTALL_DATA} ${DIST_MANPAGES}/*.1 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man1
	${INSTALL_DATA} ${DIST_MANPAGES}/*.5 ${DESTDIR}${PREFIX}/${PKGMANDIR}/man5
	${INSTALL_DATA} ${WRKSRC}/README.md ${DESTDIR}${PREFIX}/${DOCDIR}/README

.include "options.mk"

# \todo Investigate "bup ftp" crash with NetBSD editline and resolve.
.include "../../devel/readline/buildlink3.mk"
.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
