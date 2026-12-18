# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		designcraft
ARTCRAFT_VERSION=	0.22.0
PKGREVISION=		2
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

.include "../../editors/wordcraft/artcraft.mk"
.include "../../mk/bsd.pkg.mk"
