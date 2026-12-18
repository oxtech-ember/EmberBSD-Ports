# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		effectcraft
ARTCRAFT_VERSION=	0.26.0
PKGREVISION=		6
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

.include "../../editors/wordcraft/artcraft.mk"
.include "../../mk/bsd.pkg.mk"
