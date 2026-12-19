# $NetBSD$
# Origin: ArtCraft Team and contributors. EmberBSD packaging (AI-assisted).

ARTCRAFT_NAME=		pdfcraft
ARTCRAFT_VERSION=	0.23.2
PKGREVISION=		8
ARTCRAFT_DATE=		2026-12-02
CATEGORIES=		print
COMMENT=		PDF editor with tools for forms and annotations
ARTCRAFT_DIGEST_MODULES=	automation font-store image-codecs
ARTCRAFT_NOTICES=	ATTRIBUTION.md \
			ATTRIBUTION.toml \
			LICENSES.toml \
			assets/fonts/OFL-DancingScript.txt \
			assets/fonts/OFL-Inter.txt \
			assets/fonts/OFL-JetBrainsMono.txt

SUBST_CLASSES+=		pdf-rsa
SUBST_STAGE.pdf-rsa=	post-patch
SUBST_FILES.pdf-rsa=	crates/sign/Cargo.toml \
			../craft-libs-*/crates/pkcs7/Cargo.toml
SUBST_SED.pdf-rsa=	-e '/^rsa = /s/"=0\.10\.0\-rc\.18"/"=0.10.0"/'

EMBER_CARGO_PATCH_CRATES+=	lopdf-0.48.0
ARTCRAFT_DEP_MANIFESTS=	crates/ocr/Cargo.toml
ARTCRAFT_DEP_SED=	-e '/^ocrs = /s/"0\.13\.1"/"0.14.0"/' \
			-e '/^rten[- ]/s/"0\.26\.0"/"0.28.0"/'
ARTCRAFT_TEXT_MANIFESTS=	crates/fonts/Cargo.toml crates/print/Cargo.toml crates/render/Cargo.toml crates/ui-egui/Cargo.toml

DESKTOP_SOURCE_PATCHES+=	${DISTNAME} pdfcraft-dependencies
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-automation-stream-codecs
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-hayro-cmap-hayro-interpret
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-hayro-jbig2
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-hayro-syntax
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-image-codecs
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-image-codecs-designcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-image-codecs-designcraft-33be3562
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-krilla
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-pdf
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-pdf-deckcraft-8fa4db64
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-pdf-effectcraft
DESKTOP_SOURCE_PATCHES+=	craft-libs-9888a585552d872ec94734daf064f96a0a25c41e craft-libs-stream-codecs-gridcraft
DESKTOP_SOURCE_PATCHES+=	egui-* egui-egui-extras
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps

.include "../../editors/wordcraft/artcraft.mk"
.include "../../fonts/fontconfig/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
