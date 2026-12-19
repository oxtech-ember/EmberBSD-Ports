# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		vectorcraft
ARTCRAFT_VERSION=	0.26.0
PKGREVISION=		8
ARTCRAFT_DATE=		2026-12-16
CATEGORIES=		graphics
COMMENT=		Vector drawing application and SVG editor
ARTCRAFT_DIGEST_MODULES=	automation cms font-store image-codecs testkit ui-contract
ARTCRAFT_NOTICES=	ATTRIBUTION.md \
			assets/fonts/OFL-Inter.txt \
			assets/fonts/OFL-JetBrainsMono.txt \
			assets/fonts/OFL-SourceSans3.txt \
			assets/fonts/OFL-SourceSerif4.txt
RUST_REQ=		1.100
EMBER_CARGO_PATCH_CRATES+=	serialport-4.10.1
ARTCRAFT_WORKERS=	vectorcraft-plugin-worker

DESKTOP_X11_MANIFESTS+=	apps/vectorcraft/Cargo.toml
DESKTOP_WGPU_MANIFESTS=	apps/vectorcraft/Cargo.toml ../acadrust-*/Cargo.toml
ARTCRAFT_GIT_PATCHES=	acadrust-* acadrust-wgpu31 egui-* egui-extra-wgpu31
ARTCRAFT_GIT_PATCHES+=	${ARTCRAFT_FONT_STORE_SRC} font-store
ARTCRAFT_GIT_PATCHES+=	${ARTCRAFT_FONT_STORE_SRC} font-store-sha2
ARTCRAFT_DEP_MANIFESTS=	Cargo.toml crates/plugins/Cargo.toml crates/color/Cargo.toml \
			crates/pdf/Cargo.toml crates/ui-egui/Cargo.toml \
			crates/doc/Cargo.toml crates/engine/Cargo.toml
ARTCRAFT_DEP_SED=	-e '/^jpeg-encoder = /s/"0\.6"/"0.7.1"/' \
			-e '/^aes = /s/"0\.8"/"0.9.4"/' \
			-e '/^md-5 = /s/"0\.10"/"0.11.0"/' \
			-e '/^cfb = /s/"0\.15"/"0.17.0"/' \
			-e '/^hmac = /s/"0\.12\.1"/"0.13.0"/' \
			-e '/^usvg = /s/"0\.48"/"0.51.0"/' \
			-e '/^usvg = /s/\["svgz"\]/["svgz", "text"]/' \
			-e '/^wasmparser = /s/"0\.228\.0"/"0.264.0"/' \
			-e '/^moxcms = /s/"0\.8"/"0.9.3"/'

SUBST_CLASSES+=		vector-crates
SUBST_STAGE.vector-crates=	post-patch
SUBST_FILES.vector-crates=	crates/engine/Cargo.toml \
			crates/js/Cargo.toml \
			crates/scriptcheck/Cargo.toml
SUBST_SED.vector-crates=	-e '/^heic-rs = /s/"=0\.1\.4"/"=0.1.5"/' \
			-e '/^unicode-properties = /s/"=0\.1\.4"/"=0.1.5"/'

ARTCRAFT_TEXT_MANIFESTS=	Cargo.toml crates/engine/Cargo.toml crates/text/Cargo.toml

DESKTOP_SOURCE_PATCHES+=	${WRKSRC:T} vectorcraft-dependencies
DESKTOP_SOURCE_PATCHES+=	acadrust-* acadrust-deps-vectorcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-automation
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-desktop-vectorcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-cmap-hayro-interpret
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-jbig2
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-syntax-stream-codecs
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-image-codecs-designcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-krilla
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-deckcraft-8fa4db64
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-effectcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-ps
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-stream-codecs-gridcraft
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../devel/craft-proof-data/data.mk"

TOOL_DEPENDS+=	craft-proof-data>=0.0.20261216:../../devel/craft-proof-data
# Select MIT for the dual-licensed editor. The data terms include MIT,
# modified BSD and CC0. The bundled fonts also require the OFL.
LICENSE=	${CRAFT_PROOF_LICENSE} AND ofl-v1.1
_PROOF_NOTICES=	share/licenses/vectorcraft/craft-proof
INSTALLATION_DIRS+=	${_PROOF_NOTICES}

post-install: craft-proof-notices
craft-proof-notices:
	${RUN} dest=${DESTDIR}${PREFIX}/${_PROOF_NOTICES}; \
	    ${INSTALL_DATA} ${TOOLBASE}/share/licenses/craft-proof-data/* "$$dest/"; \
	    cd ${TOOLBASE}/share/craft-i18n/language-data; \
	    for loc in ${CRAFT_PROOF_EN}; do \
		${INSTALL_DATA} $$loc/LICENCE-SCOWL.txt "$$dest/SCOWL-$$loc.txt"; \
	    done

.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
