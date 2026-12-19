# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).
# Each application selects its own Cargo.lock entries in the common catalog.

DISTNAME=	${ARTCRAFT_NAME}-${ARTCRAFT_VERSION}
MASTER_SITES=	${MASTER_SITE_GITHUB:=storytold/}
GITHUB_TAG=	v${PKGVERSION_NOREV}
MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/storytold/${ARTCRAFT_NAME}/
LICENSE?=	(mit OR apache-2.0) AND ofl-v1.1 AND cc0-1.0-universal AND modified-bsd

RUST_REQ?=	1.95
USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config
TOOL_DEPENDS+=	craft-i18n>=0.0.20261216:../../devel/craft-i18n
TOOL_DEPENDS+=	craft-icu-data-2.4.*:../../devel/craft-icu-data
MAKE_ENV+=	CRAFT_I18N_DIR=${TOOLBASE}/share/craft-i18n
MAKE_ENV+=	CRAFT_I18N_REQUIRED=1

# EffectCraft uses its own font assets. The other editors select faces from
# the shared manifests at compile time. Include the family notices with them.
.if ${ARTCRAFT_NAME} != "effectcraft"
TOOL_DEPENDS+=	craft-fonts>=0.0.20261215:../../fonts/craft-fonts
_CRAFT_FONTDIR=	${TOOLBASE}/share/craft-fonts
_CRAFT_OFLDIR=	share/licenses/${ARTCRAFT_NAME}/craft-fonts
MAKE_ENV+=	CRAFT_FONTS_DIR=${_CRAFT_FONTDIR} CRAFT_FONTS_REQUIRED=1
INSTALLATION_DIRS+=	${_CRAFT_OFLDIR}
GENERATE_PLIST+=	cd ${DESTDIR}${PREFIX} && ${FIND} ${_CRAFT_OFLDIR} -type f -print | ${SORT};

post-install: craft-font-notices
.PHONY: craft-font-notices
craft-font-notices:
	${RUN} cd ${_CRAFT_FONTDIR}; dest=${DESTDIR}${PREFIX}/${_CRAFT_OFLDIR}; \
	    ${INSTALL_DATA} ATTRIBUTION.md "$$dest/"; \
	    for family in fonts/*; do \
		test -d "$$family" || continue; \
		${INSTALL_DATA} "$$family/OFL.txt" "$$dest/OFL-$${family##*/}.txt"; \
	    done
.endif

DISTFILES=	${DEFAULT_DISTFILES}
DISTINFO_FILE=	../../editors/wordcraft/artcraft.distinfo
.include "artcraft-lock.mk"
.include "../../mk/bsd.prefs.mk"

DESKTOP_WGPU_MANIFESTS+=	../egui-*/Cargo.toml ../craft-libs-*/Cargo.toml
SUBST_CLASSES+=		egui-lock
SUBST_STAGE.egui-lock=	post-patch
SUBST_FILES.egui-lock=	../egui-*/Cargo.toml
SUBST_SED.egui-lock=	-e '/^parking_lot = /s/"0\.12\.5"/"0.13.0"/'

DESKTOP_SOURCE_PATCHES+=	egui-* egui-deps egui-* egui-egui-extras winit-* winit-deps
DESKTOP_GIT_PATCHES=	egui-* egui-wgpu31 egui-* epaint ${ARTCRAFT_GIT_PATCHES}
DESKTOP_GIT_PATCHES+=	winit-* winit-common winit-* winit-desktop
.if ${ARTCRAFT_NAME} == "photocraft" || ${ARTCRAFT_NAME} == "vectorcraft" || ${ARTCRAFT_NAME} == "pdfcraft"
DESKTOP_GIT_PATCHES+=	winit-* winit-pinch
.endif
.if ${ARTCRAFT_NAME} == "designcraft"
DESKTOP_GIT_PATCHES+=	egui-* epaint-basic
.else
DESKTOP_GIT_PATCHES+=	egui-* epaint-features
.endif
.if ${ARTCRAFT_NAME} == "filmcraft" || ${ARTCRAFT_NAME} == "effectcraft"
DESKTOP_GIT_PATCHES+=	${DISTNAME} text-face-cache filmcraft-* filmcraft-symphonia
.endif
ARTCRAFT_PROGRAMS=	${ARTCRAFT_NAME} ${ARTCRAFT_NAME}-cli ${ARTCRAFT_WORKERS}
DESKTOP_CARGO_ARGS=	${ARTCRAFT_PROGRAMS:@p@-p ${p}@}

# Keep the applications and their pinned Git workspaces on the same APIs.
SUBST_CLASSES+=		craft-deps
SUBST_STAGE.craft-deps=	post-patch
SUBST_FILES.craft-deps=	../egui-*/Cargo.toml
# The pinned workspaces put getrandom in control or control-protocol.
# Match both as one pattern. At least one manifest must change.
_CRAFT_MODULES=		ai control* dialogs docx metadata odf offcrypto stream-codecs svg text update xfl xml ${ARTCRAFT_DIGEST_MODULES:U}
.if !empty(CARGO_CRATE_DEPENDS:Mhayro-jpeg2000-0.3.5)
EMBER_CARGO_PATCH_CRATES+=	hayro-jpeg2000-0.3.5
.endif
SUBST_FILES.craft-deps+= Cargo.toml ../craft-libs-*/Cargo.toml \
			../craft-libs-*/vendor/hayro-interpret/Cargo.toml \
			../craft-libs-*/vendor/krilla/Cargo.toml \
			../craft-libs-*/crates/stream-codecs/src/ccitt.rs
.if ${ARTCRAFT_NAME} == "vectorcraft"
_CRAFT_VECTOR=		.
.elif !empty(DISTFILES:Mvectorcraft-*.tar.gz)
_CRAFT_VECTOR=		../vectorcraft-*
.endif
.if defined(_CRAFT_VECTOR)
SUBST_FILES.craft-deps+=	${_CRAFT_VECTOR}/crates/eps/Cargo.toml \
				${_CRAFT_VECTOR}/crates/testkit/Cargo.toml \
				${_CRAFT_VECTOR}/crates/eps/src/import/tests_images.rs \
				${_CRAFT_VECTOR}/crates/testkit/src/tiff.rs
.endif
.if ${ARTCRAFT_NAME} != "designcraft"
_CRAFT_MODULES+=	automation platform

SUBST_CLASSES+=		craft-syn
SUBST_STAGE.craft-syn=	post-patch
SUBST_FILES.craft-syn=	../craft-libs-*/crates/ui-macros/Cargo.toml \
			../craft-libs-*/crates/ui-macros/src/component.rs
SUBST_SED.craft-syn=	-e '/^syn = /s/version = "2"/version = "3.0.10"/' \
			-e 's/matches!(bound\.modifier, syn::TraitBoundModifier::Maybe(_))/bound.maybe.is_some()/'
.endif
SUBST_FILES.craft-deps+= ${_CRAFT_MODULES:O:u:@m@../craft-libs-*/crates/${m}/Cargo.toml@}
# Keep the platform verifier. Use the AWS-LC provider from ureq 3.6
# without adding its optional root store to craft-update.
_CRAFT_SHA2_SED=	-e '/^sha2 = /s/"0\.10[.0-9]*"/"0.11.3"/' \
			-e '/^sha2 = /s/, features = \["std"\]//'
SUBST_SED.craft-deps=	${_CRAFT_SHA2_SED} \
			-e '/^weezl = /s/"0\.1\(\.[0-9][0-9]*\)*"/"0.2.1"/' \
			-e '/^fax = /s/"0\.2\(\.[0-9][0-9]*\)*"/"0.3.0"/' \
			-e '/^\[dependencies\.phf\]/{n;s/"0\.13\.1"/"0.14.0"/;}' \
			-e '/^\[dependencies\.float-cmp\]/{n;s/"0\.9\.0"/"0.10.0"/;}' \
			-e 's/encoder\.encode_line(pels, width)/encoder.encode_line(pels, width.into())/' \
			-e '/encoder\.encode_line(/s/row\.len() as u16/u32::try_from(row.len()).unwrap()/' \
			-e '/^itertools = /s/"0\.15\(\.[0-9][0-9]*\)*"/"0.16.0"/' \
			-e '/^getrandom = /s/"0\.3\(\.[0-9][0-9]*\)*"/"0.4.4"/' \
			-e '/^miniz_oxide = /s/"0\.8\(\.[0-9][0-9]*\)*"/"0.9.1"/' \
			-e '/^md5 = /s/"0\.10"/"0.11"/' \
			-e '/^sha1 = /s/"0\.10"/"0.11"/' \
			-e '/^hmac = /s/"0\.12"/"0.13"/' \
			-e '/^zbus = /s/version = "5"/version = "6.7"/' \
			-e '/^zbus = /s/"async-io", "blocking-api"/"default-rt", "proxy"/' \
			-e '/^zbus = /s/"async-io"/"default-rt", "proxy"/' \
			-e '/^screen = /s|, "zbus?/blocking-api"||' \
			-e '/^\[dependencies\.moxcms\]/{n;s/"0\.8[.0-9]*"/"0.9.3"/;}' \
			-e '/^rfd = /s/"0\.17[.0-9]*"/"0.18"/' \
			-e '/^ureq = /s/"3\.4"/"3.6"/' \
			-e '/^ureq = /s/"_ring"/"_aws-lc-rs"/' \
			-e '/^image-webp = /s/"=0\.2\.4"/"=0.2.5"/' \
			-e '/^usvg = /s/"=0\.48\.1"/"=0.51.0"/' \
			-e '/^resvg = /s/"=0\.48\.1"/"=0.51.0"/' \
			-e '/^tree-text = /s|"usvg/text"|"usvg/fontdb"|' \
			-e '/^quick-xml = /s/"0\.41"/"0.42"/' \
			-e '/^toml = /s/"=1\.1\.8"/"=1.2.3"/' \
			-e '/^sysinfo = /s/0\.3[79][.0-9]*/0.40.5/' \
			-e '/^cpal = /s/"0\.16"/"0.18.2"/'

.if defined(ARTCRAFT_JXL_MANIFESTS)
# The RAW tests and the shared JPEG XL encoder must select the same crate.
SUBST_CLASSES+=		craft-jixel
SUBST_STAGE.craft-jixel=	post-patch
SUBST_FILES.craft-jixel=	${ARTCRAFT_JXL_MANIFESTS}
SUBST_SED.craft-jixel=	-e '/^jixel = /s/"=0\.3\.4"/"=0.5.17"/'
.endif

.if !empty(CARGO_CRATE_DEPENDS:Mvello_cpu-0.5.0)
EMBER_CARGO_PATCH_CRATES+=	vello_common-0.5.0
.if ${ARTCRAFT_NAME} == "vectorcraft"
SUBST_FILES.craft-deps+=	crates/render/Cargo.toml
.endif
SUBST_SED.craft-deps+=	-e '/^vello_.* = /s/"0\.2"/"0.5.0"/' \
			-e '/^vello_.* = /s/"0\.2\.0"/"0.5.0"/'
.endif

.if defined(ARTCRAFT_DEP_MANIFESTS)
SUBST_CLASSES+=		craft-app
SUBST_STAGE.craft-app=	post-patch
SUBST_FILES.craft-app=	${ARTCRAFT_DEP_MANIFESTS}
SUBST_SED.craft-app=	${_CRAFT_SHA2_SED} \
			-e '/^libloading = /s/"0\.8\(\.[0-9][0-9]*\)*"/"0.9.1"/' \
			-e '/^zip = /s/"3"/"9.10.0"/' \
			${ARTCRAFT_DEP_SED:U}
.endif

.if !empty(CARGO_CRATE_DEPENDS:Mcpal-0.18.2)
SUBST_FILES.craft-deps+= apps/${ARTCRAFT_NAME}/Cargo.toml
.if ${OPSYS} == "NetBSD"
DEPENDS+=		alsa-plugins-oss>=1.2.12:../../audio/alsa-plugins-oss
.include "../../audio/alsa-lib/buildlink3.mk"
.endif
.endif

.if !empty(CARGO_CRATE_DEPENDS:Mzune-jpegxl-0.5.4)
SUBST_CLASSES+=		craft-jxl
SUBST_STAGE.craft-jxl=	post-patch
SUBST_FILES.craft-jxl=	../craft-libs-*/crates/image-codecs/Cargo.toml
SUBST_SED.craft-jxl=	-e '/^zune-jpegxl = /s/"=0\.5\.2"/"=0.5.4"/'
.if ${ARTCRAFT_NAME} == "photocraft"
SUBST_FILES.craft-jxl+=	crates/io/Cargo.toml crates/raw/Cargo.toml
.endif
.endif

.include "artcraft-text.mk"

APP_ID=		ai.storyteller.${ARTCRAFT_NAME}
ICON_SIZES=	16 24 32 48 64 128 256 512
INSTALLATION_DIRS+= bin share/applications share/metainfo share/mime/packages
INSTALLATION_DIRS+= share/licenses/${ARTCRAFT_NAME} share/icons/hicolor/scalable/apps
.for size in ${ICON_SIZES}
INSTALLATION_DIRS+= share/icons/hicolor/${size}x${size}/apps
.endfor

do-install:
	${RUN} target=${EMBER_CARGO_TARGET:Q}; \
		test -n "$$target" || target=$$(${EMBER_CARGO_PREFIX}/bin/rustc --print host-tuple); \
		for program in ${ARTCRAFT_PROGRAMS}; do \
			${INSTALL_PROGRAM} ${EMBER_CARGO_OUTPUT}/$$target/release/$$program ${DESTDIR}${PREFIX}/bin; \
		done
	${INSTALL_DATA} ${WRKSRC}/packaging/linux/${APP_ID}.desktop ${DESTDIR}${PREFIX}/share/applications
	${INSTALL_DATA} ${WRKSRC}/packaging/linux/${APP_ID}.mime.xml ${DESTDIR}${PREFIX}/share/mime/packages/${APP_ID}.xml
	${SED} -e 's/@VERSION@/${PKGVERSION_NOREV}/g' -e 's/@DATE@/${ARTCRAFT_DATE}/g' \
	    ${WRKSRC}/packaging/linux/${APP_ID}.metainfo.xml.in > ${DESTDIR}${PREFIX}/share/metainfo/${APP_ID}.metainfo.xml
.for size in ${ICON_SIZES}
	${INSTALL_DATA} ${WRKSRC}/assets/app-icon/hicolor/${size}x${size}/apps/${APP_ID}.png \
	    ${DESTDIR}${PREFIX}/share/icons/hicolor/${size}x${size}/apps
.endfor
	${INSTALL_DATA} ${WRKSRC}/assets/app-icon/hicolor/scalable/apps/${APP_ID}.svg \
	    ${DESTDIR}${PREFIX}/share/icons/hicolor/scalable/apps
	${INSTALL_DATA} ${WRKSRC}/LICENSE-APACHE ${WRKSRC}/LICENSE-MIT ${WRKSRC}/NOTICE \
	    ${ARTCRAFT_NOTICES:@f@${WRKSRC}/${f}@} ${DESTDIR}${PREFIX}/share/licenses/${ARTCRAFT_NAME}
	${INSTALL_DATA} ${TOOLBASE}/share/licenses/craft-icu-data/UNICODE \
	    ${DESTDIR}${PREFIX}/share/licenses/${ARTCRAFT_NAME}/

.include "../../lang/rust/emberbsd-cargo-desktop.mk"
.include "../../security/aws-lc/buildlink3.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../databases/shared-mime-info/mimedb.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
