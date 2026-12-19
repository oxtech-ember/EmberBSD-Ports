# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		designcraft
ARTCRAFT_VERSION=	0.22.0
PKGREVISION=		8
ARTCRAFT_DATE=		2026-11-28
CATEGORIES=		print
COMMENT=		Page layout and desktop publishing application
ARTCRAFT_DIGEST_MODULES=	image-codecs keymap
ARTCRAFT_NOTICES=	assets/fonts/OFL-Inter.txt \
			assets/fonts/OFL-JetBrainsMono.txt \
			assets/fonts/OFL-SourceSans3.txt \
			assets/fonts/OFL-SourceSerif4.txt

ARTCRAFT_DEP_MANIFESTS=	Cargo.toml crates/compose/Cargo.toml crates/engine/Cargo.toml
ARTCRAFT_DEP_SED=	-e '/^miniz_oxide = /s/"0\.8"/"0.9.1"/' \
			-e '/^fancy-regex = /s/"0\.19\.2"/"0.21.0"/'

DESKTOP_SOURCE_PATCHES+=	${WRKSRC:T} designcraft-dependencies
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-cmap-hayro-interpret
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-jbig2
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-syntax
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-image-codecs
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-image-codecs-designcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-image-codecs-designcraft-33be3562
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-krilla
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-designcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-prepress
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-ps
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-vello-common
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../mk/bsd.pkg.mk"
