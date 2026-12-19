# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		filmcraft
ARTCRAFT_VERSION=	0.21.1
PKGREVISION=		8
ARTCRAFT_DATE=		2026-12-07
CATEGORIES=		multimedia
COMMENT=		Video editor with a timeline and media export
ARTCRAFT_DIGEST_MODULES=	raw
ARTCRAFT_NOTICES=	ATTRIBUTION.md \
			assets/fonts/OFL-Inter.txt \
			assets/fonts/OFL-JetBrainsMono.txt \
			assets/fonts/OFL-NotoSerif.txt

DESKTOP_WGPU_MANIFESTS=	crates/golden/Cargo.toml crates/gpu/Cargo.toml
EMBER_CARGO_PATCH_CRATES+=	rustix-1.1.6

ARTCRAFT_DEP_MANIFESTS=	crates/speech/Cargo.toml crates/tts/Cargo.toml crates/platform/Cargo.toml
ARTCRAFT_TEXT_MANIFESTS=	crates/text/Cargo.toml

DESKTOP_SOURCE_PATCHES+=	craft-libs-a4db799563c9ccd7217e1731ec34c58f6ba57248 craft-libs-pdf-deckcraft
DESKTOP_SOURCE_PATCHES+=	egui-* egui-deps
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../mk/bsd.pkg.mk"
