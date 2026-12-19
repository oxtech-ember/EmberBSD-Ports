# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		effectcraft
ARTCRAFT_VERSION=	0.26.0
PKGREVISION=		8
ARTCRAFT_DATE=		2026-11-29
CATEGORIES=		multimedia
COMMENT=		Compositing and motion graphics editor
ARTCRAFT_DIGEST_MODULES=	raw
ARTCRAFT_NOTICES=	ATTRIBUTION.md \
			assets/fonts/OFL-Inter.txt \
			assets/fonts/OFL-JetBrainsMono.txt \
			assets/fonts/OFL-NotoSansSymbols2.txt \
			assets/fonts/OFL-NotoSerif.txt

DESKTOP_WGPU_MANIFESTS=	Cargo.toml
ARTCRAFT_DEP_MANIFESTS=	crates/engine/Cargo.toml ../filmcraft-*/crates/platform/Cargo.toml

DESKTOP_SOURCE_PATCHES+=	${WRKSRC:T} effectcraft-dependencies
DESKTOP_SOURCE_PATCHES+=	craft-libs-8fa4db64a9bb943520259ea95331a303ba788f21 craft-libs-hayro-jbig2
DESKTOP_SOURCE_PATCHES+=	craft-libs-8fa4db64a9bb943520259ea95331a303ba788f21 craft-libs-hayro-syntax
DESKTOP_SOURCE_PATCHES+=	craft-libs-8fa4db64a9bb943520259ea95331a303ba788f21 craft-libs-pdf-effectcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-8fa4db64a9bb943520259ea95331a303ba788f21 craft-libs-ps
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../mk/bsd.pkg.mk"
