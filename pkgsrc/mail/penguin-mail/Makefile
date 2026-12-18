# $NetBSD$
# Origin: Upstream contributors. EmberBSD packaging (AI-assisted).
DISTNAME=	penguin-mail-1.1.1
PKGREVISION=	5
CATEGORIES=	mail
MASTER_SITES=	${MASTER_SITE_GITHUB:=c9dev/}
GITHUB_PROJECT=	penguin-mail
GITHUB_TAG=	v${PKGVERSION_NOREV}
PATCH_STRIP=	-p1

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/c9dev/penguin-mail
COMMENT=	GTK mail and calendar client with IMAP, JMAP and CalDAV support
LICENSE=	gnu-gpl-v3

RUST_REQ=	1.100.1
USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config msgfmt
TOOL_DEPENDS+=	bsdtar-[0-9]*:../../archivers/bsdtar
TOOL_DEPENDS+=	glib2-[0-9]*:../../devel/glib2
DEPENDS+=	gnupg2-[0-9]*:../../security/gnupg2

# gettext-sys needs an explicit target prefix on NetBSD. Use GNU libintl
# from Ports and keep the message catalog tools on the host.
INCOMPAT_GETTEXT+=	NetBSD-*-*
MAKE_ENV+=	GETTEXT_DIR=${_CROSS_DESTDIR:U}${LOCALBASE}
MAKE_ENV+=	GETTEXT_BIN_DIR=${TOOLS_PATH.msgfmt:H}
MAKE_ENV+=	GLIB_COMPILE_RESOURCES=${TOOLBASE}/bin/glib-compile-resources

.include "cargo-depends.mk"
EMBER_CARGO_PATCH_SET=	yes
EMBER_CARGO_PATCH_CRATES+=	ksni-0.3.9 ews-0.2.0 xml_struct-1.0.1
DESKTOP_CARGO_ARGS=	-p mailrs -p mailrs-cli

APP_ID=	io.github.c9dev.PenguinMail
INSTALLATION_DIRS+=	bin share/applications share/metainfo share/licenses/${PKGBASE}/crates
INSTALLATION_DIRS+=	share/icons/hicolor/scalable/apps share/icons/hicolor/symbolic/apps
INSTALLATION_DIRS+=	share/icons/hicolor/16x16/apps
GENERATE_PLIST+=	cd ${DESTDIR}${PREFIX}; ${FIND} share/locale share/licenses/${PKGBASE}/crates -type f -print | ${SORT};

do-install:
	${RUN} target=${EMBER_CARGO_TARGET:Q}; if [ -z "$$target" ]; then target=`${EMBER_CARGO_PREFIX}/bin/rustc --print host-tuple`; fi; \
	${INSTALL_PROGRAM} ${EMBER_CARGO_OUTPUT}/$$target/release/penguin-mail ${DESTDIR}${PREFIX}/bin/; \
	${INSTALL_PROGRAM} ${EMBER_CARGO_OUTPUT}/$$target/release/penguin-mail-cli ${DESTDIR}${PREFIX}/bin/
	${INSTALL_DATA} ${WRKSRC}/app/data/${APP_ID}.desktop ${DESTDIR}${PREFIX}/share/applications/
	${INSTALL_DATA} ${WRKSRC}/app/data/${APP_ID}.metainfo.xml ${DESTDIR}${PREFIX}/share/metainfo/
	${INSTALL_DATA} ${WRKSRC}/app/data/icons/scalable/apps/${APP_ID}.svg ${DESTDIR}${PREFIX}/share/icons/hicolor/scalable/apps/
	${INSTALL_DATA} ${WRKSRC}/app/data/icons/scalable/apps/${APP_ID}-symbolic.svg ${DESTDIR}${PREFIX}/share/icons/hicolor/symbolic/apps/
	${INSTALL_DATA} ${WRKSRC}/app/data/icons/scalable/apps/${APP_ID}-unread.svg ${DESTDIR}${PREFIX}/share/icons/hicolor/scalable/apps/
	${INSTALL_DATA} ${WRKSRC}/app/data/icons/scalable/apps/${APP_ID}-unread-symbolic.svg ${DESTDIR}${PREFIX}/share/icons/hicolor/symbolic/apps/
	${INSTALL_DATA} ${WRKSRC}/app/data/icons/16x16/apps/${APP_ID}.png ${DESTDIR}${PREFIX}/share/icons/hicolor/16x16/apps/
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/
	${MKDIR} ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/crates
	cd ${CARGO_VENDOR_DIR} && ${FIND} . -type f \( -iname 'license*' -o -iname 'licence*' -iname 'unlicense*' -o -iname 'copying*' -o -iname 'notice*' -o -name Cargo.toml \) -print | ${TOOLBASE}/bin/bsdtar -cf - -T - | (cd ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/crates && ${TOOLBASE}/bin/bsdtar -xf -)
	for po in ${WRKSRC}/po/*.po; do lang=$${po##*/}; lang=$${lang%.po}; \
	  ${MKDIR} ${DESTDIR}${PREFIX}/share/locale/$$lang/LC_MESSAGES; \
	  ${TOOLS_CMD.msgfmt} -o ${DESTDIR}${PREFIX}/share/locale/$$lang/LC_MESSAGES/penguin-mail.mo $$po || exit $$?; \
	done

.include "../../security/aws-lc/buildlink3.mk"
.include "../../lang/rust/emberbsd-cargo-desktop.mk"
.include "../../x11/gtk4/buildlink3.mk"
.include "../../devel/libadwaita/buildlink3.mk"
.include "../../www/webkit-gtk60/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/gettext-lib/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
