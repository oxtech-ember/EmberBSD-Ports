# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		deckcraft
ARTCRAFT_VERSION=	0.20.0
PKGREVISION=		8
ARTCRAFT_DATE=		2026-11-28
CATEGORIES=		misc
COMMENT=		Presentation editor with PPTX and PDF support
ARTCRAFT_NOTICES=	ATTRIBUTION.md

ARTCRAFT_DEP_MANIFESTS=	Cargo.toml

DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-krilla
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-deckcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-* craft-libs-pdf-deckcraft-8fa4db64
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../mk/bsd.pkg.mk"
