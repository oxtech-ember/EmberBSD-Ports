# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		lightcraft
ARTCRAFT_VERSION=	0.23.0
PKGREVISION=		4
ARTCRAFT_DATE=		2026-12-13
CATEGORIES=		graphics
COMMENT=		RAW photo processor and image editor
ARTCRAFT_DIGEST_MODULES=	automation crw font-store image-codecs raw
ARTCRAFT_GIT_PATCHES+=	${ARTCRAFT_FONT_STORE_SRC} font-store-sha2
ARTCRAFT_NOTICES=	assets/fonts/OFL-Inter.txt

DESKTOP_WGPU_MANIFESTS=	Cargo.toml

# The upstream release profile keeps Clang include paths in the DWARF line tables.
MAKE_ENV+=		CARGO_PROFILE_RELEASE_DEBUG=0 CARGO_PROFILE_RELEASE_STRIP=debuginfo

ARTCRAFT_DEP_MANIFESTS=	Cargo.toml crates/fetch/Cargo.toml crates/raw/Cargo.toml
ARTCRAFT_JXL_MANIFESTS+=	Cargo.toml
ARTCRAFT_DEP_SED=	-e '/^jiff = /s/"0\.2"/"1.1.1"/'
ARTCRAFT_TEXT_MANIFESTS=	crates/engine/Cargo.toml

.include "../../editors/wordcraft/artcraft.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
