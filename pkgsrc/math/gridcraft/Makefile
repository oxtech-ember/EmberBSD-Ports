# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		gridcraft
ARTCRAFT_VERSION=	0.20.0
PKGREVISION=		8
ARTCRAFT_DATE=		2026-11-29
CATEGORIES=		math
COMMENT=		Spreadsheet editor with XLSX and CSV support
ARTCRAFT_DIGEST_MODULES=	xls
ARTCRAFT_NOTICES=	ATTRIBUTION.md

SUBST_CLASSES+=		grid-crates
SUBST_STAGE.grid-crates=	post-patch
SUBST_FILES.grid-crates=	Cargo.toml \
			crates/engine/Cargo.toml crates/sandbox/Cargo.toml
SUBST_SED.grid-crates=	-e '/^nix = /s/"=0\.31\.3"/"=0.32.0"/' \
			-e '/^ratex-[a-z]* = /s/"=0\.1\.14"/"=0.1.16"/' \
			-e '/^unicode-segmentation = /s/"=1\.13\.3"/"=1.14.0"/'

ARTCRAFT_TEXT_MANIFESTS=	Cargo.toml crates/pdf/Cargo.toml

DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-hayro-jbig2
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-effectcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-stream-codecs
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-stream-codecs-gridcraft
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../mk/bsd.pkg.mk"
