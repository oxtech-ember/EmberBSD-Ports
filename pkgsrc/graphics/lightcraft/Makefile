# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		lightcraft
ARTCRAFT_VERSION=	0.23.0
PKGREVISION=		8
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

DESKTOP_SOURCE_PATCHES+=	${DISTNAME} lightcraft-dependencies
DESKTOP_SOURCE_PATCHES+=	craft-libs-b2d2a1e948c43d95aa769d4f0a06fe6b869edc39 craft-libs-desktop
DESKTOP_SOURCE_PATCHES+=	craft-libs-b2d2a1e948c43d95aa769d4f0a06fe6b869edc39 craft-libs-image-codecs
DESKTOP_SOURCE_PATCHES+=	craft-libs-b2d2a1e948c43d95aa769d4f0a06fe6b869edc39 craft-libs-image-codecs-designcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-b2d2a1e948c43d95aa769d4f0a06fe6b869edc39 craft-libs-pdf
DESKTOP_SOURCE_PATCHES+=	craft-libs-b2d2a1e948c43d95aa769d4f0a06fe6b869edc39 craft-libs-pdf-designcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-cbb530cb7ab92b65f4d9c684a4f9e82eeb1cd0f4 craft-libs-automation
DESKTOP_SOURCE_PATCHES+=	craft-libs-cbb530cb7ab92b65f4d9c684a4f9e82eeb1cd0f4 craft-libs-pdf-deckcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-cbb530cb7ab92b65f4d9c684a4f9e82eeb1cd0f4 craft-libs-update
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
BUILDLINK_API_DEPENDS.libavif+=	libavif>=1.4.2
.include "../../graphics/libavif/buildlink3.mk"
.include "../../multimedia/libaom/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
