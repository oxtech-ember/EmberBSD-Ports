# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		photocraft
ARTCRAFT_VERSION=	0.24.6
PKGREVISION=		8
ARTCRAFT_DATE=		2026-12-10
CATEGORIES=		graphics
COMMENT=		Raster image editor with layers and masks
ARTCRAFT_DIGEST_MODULES=	affinity automation cms crw font-store image-codecs raw testkit
ARTCRAFT_GIT_PATCHES+=	${ARTCRAFT_FONT_STORE_SRC} font-store-sha2
ARTCRAFT_NOTICES=	ATTRIBUTION.md \
			assets/fonts/OFL-Inter.txt \
			assets/fonts/OFL-JetBrainsMono.txt

DESKTOP_X11_MANIFESTS+=	apps/photocraft/Cargo.toml crates/ui-egui/Cargo.toml
DESKTOP_WGPU_MANIFESTS=	crates/automation/Cargo.toml crates/gpu/Cargo.toml crates/testkit/Cargo.toml

SUBST_CLASSES+=		photo-crates
SUBST_STAGE.photo-crates=	post-patch
SUBST_FILES.photo-crates=	apps/photocraft/Cargo.toml \
			crates/engine-core/Cargo.toml \
			crates/engine-vector/Cargo.toml \
			crates/raster/Cargo.toml
SUBST_SED.photo-crates=	-e '/^async-io = /s/"=2\.6\.0"/"=2.7.0"/' \
				-e '/^plist = /s/"=1\.10\.3"/"=1.10.5"/' \
			-e '/^base64 = /s/"[=]*0\.22[.0-9]*"/"=0.23.1"/' \
			-e '/^wl-clipboard-rs = /s/"=0\.9\.4"/"=0.9.5"/' \
			-e '/^futures-lite = /s/"=2\.6\.1"/"=2.7.0"/' \
			-e '/^async-signal = /s/"=0\.2\.14"/"=0.2.15"/' \
			-e '/^sysinfo = /s/"=0\.40\.1"/"=0.40.5"/'

ARTCRAFT_DEP_MANIFESTS=	Cargo.toml crates/raster/Cargo.toml
ARTCRAFT_DEP_SED=	-e '/^getrandom = /s/"0\.3"/"0.4.4"/' \
			-e '/^lz4_flex = /s/"0\.11"/"0.14.2"/'
ARTCRAFT_TEXT_MANIFESTS=	crates/text/Cargo.toml

DESKTOP_SOURCE_PATCHES+=	${DISTNAME} photocraft-dependencies
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-automation
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-cmap-hayro-interpret
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-jbig2
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-syntax-stream-codecs
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-image-codecs-designcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-image-codecs-update
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-krilla
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-deckcraft-8fa4db64
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-effectcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-stream-codecs-gridcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-vello-common
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
