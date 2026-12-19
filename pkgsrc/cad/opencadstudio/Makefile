# $NetBSD$
# Origin: Upstream contributors. EmberBSD packaging (AI-assisted).

DISTNAME=	OpenCADStudio-2026.51
PKGNAME=	opencadstudio-2026.51.0
PKGREVISION=	8
CATEGORIES=	cad
MASTER_SITES=	${MASTER_SITE_GITHUB:=HakanSeven12/}
GITHUB_PROJECT=	OpenCADStudio
GITHUB_TAG=	v2026.51

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/HakanSeven12/OpenCADStudio
COMMENT=	2D/3D CAD editor for DWG and DXF drawings
LICENSE=	gnu-gpl-v3

USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config

DISTFILES=	${DEFAULT_DISTFILES}
.include "cargo-depends.mk"

EMBER_CARGO_PATCH_CRATES=	softbuffer-0.4.8 cavalier_contours-0.9.0 cosmic-text-0.19.0 meshopt-0.7.0 printpdf-0.13.4
EMBER_CARGO_PATCH_CRATES+=	fontdb-0.24.0 hayro-interpret-0.10.0 hayro-jpeg2000-0.6.0
# The text shaper needs a default face before the first frame.
DEPENDS+=	fontconfig>=2.18.4:../../fonts/fontconfig
DEPENDS+=	dejavu-ttf>=2.37:../../fonts/dejavu-ttf
MAKE_ENV+=	PKG_FONTCONFIG_DIR=${PKG_SYSCONFDIR.fontconfig:U${PKG_SYSCONFBASE}/fontconfig:Q}
MAKE_ENV+=	MESHOPTIMIZER_PREFIX=${BUILDLINK_DIR}
DESKTOP_CARGO_ARGS=	--bin OpenCADStudio
EMBER_CARGO_CONFIGURE_ARGS+=	--build-script-overrides ${WRKDIR:Q}/mimalloc-links.toml
DESKTOP_WGPU_MANIFESTS=	Cargo.toml crates/ocs_render/Cargo.toml \
		../acadrust-*/Cargo.toml ../iced-*/Cargo.toml ../cryoglyph-*/Cargo.toml
DESKTOP_WINIT_MANIFESTS=	../iced-*/Cargo.toml
DESKTOP_GIT_PATCHES=	winit-* winit-common winit-* winit-cad \
			acadrust-* acadrust-wgpu31 iced-* iced-wgpu31 \
			cryoglyph-* cryoglyph-wgpu31

# The WebAssembly crates share one version constraint with native wgpu.
SUBST_CLASSES+=		web-sys
SUBST_STAGE.web-sys=	post-patch
SUBST_FILES.web-sys=	Cargo.toml ../iced-*/Cargo.toml \
		crates/ocs_ui/Cargo.toml crates/ocs_base/Cargo.toml \
		crates/ocs_io/Cargo.toml crates/ocs_model/Cargo.toml \
		crates/ocs_prefs/Cargo.toml crates/ocs_render/Cargo.toml
SUBST_SED.web-sys=	-e 's/"=0\.3\.85"/"0.3.107"/'

SUBST_CLASSES+=		drawing-crates
SUBST_STAGE.drawing-crates=	post-patch
SUBST_FILES.drawing-crates=	../open-bim-drawing-*/crates/bim-drawing-ifc/Cargo.toml
SUBST_SED.drawing-crates=	-e '/^ifc-lite-.* = /s/"=30\.0\.0"/"=35.0.0"/' \
				-e '/^sha2 = /s/"=0\.11\.1"/"=0.11.3"/'

SUBST_CLASSES+=		ifccad-errors
SUBST_STAGE.ifccad-errors=	post-patch
SUBST_FILES.ifccad-errors=	../ifccad-*/Cargo.toml
SUBST_SED.ifccad-errors=	-e '/^thiserror = /s/"1\.0"/"2.0.21"/'

SUBST_CLASSES+=		drawing-formats
SUBST_STAGE.drawing-formats=	post-patch
SUBST_FILES.drawing-formats=	../ifccad-*/Cargo.toml ../opencaddocument-*/Cargo.toml
SUBST_SED.drawing-formats=	-e '/^minicbor = /s/"=2\.3\.0"/"=2.3.1"/' \
			-e '/^rmp-serde = /s/"=1\.3\.0"/"=1.3.1"/'

APP_ID=		io.github.HakanSeven12.OpenCadStudio
INSTALLATION_DIRS+=	bin share/applications share/metainfo share/pixmaps
INSTALLATION_DIRS+=	share/licenses/opencadstudio

do-install:
	${RUN} target=${EMBER_CARGO_TARGET:Q}; \
		test -n "$$target" || target=$$(${EMBER_CARGO_PREFIX}/bin/rustc --print host-tuple); \
		${INSTALL_PROGRAM} ${EMBER_CARGO_OUTPUT}/$$target/release/OpenCADStudio \
		    ${DESTDIR}${PREFIX}/bin/OpenCADStudio
	${INSTALL_DATA} ${WRKSRC}/packaging/OpenCADStudio.desktop \
	    ${DESTDIR}${PREFIX}/share/applications/${APP_ID}.desktop
	${INSTALL_DATA} ${WRKSRC}/packaging/io.github.HakanSeven12.OpenCadStudio.metainfo.xml \
	    ${DESTDIR}${PREFIX}/share/metainfo/${APP_ID}.metainfo.xml
	${INSTALL_DATA} ${WRKSRC}/assets/app-icon.png \
	    ${DESTDIR}${PREFIX}/share/pixmaps/${APP_ID}.png
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${WRKSRC}/THIRD_PARTY.md \
	    ${DESTDIR}${PREFIX}/share/licenses/opencadstudio

.include "../../devel/mimalloc/embedding.mk"
BUILDLINK_API_DEPENDS.meshoptimizer+= meshoptimizer>=1.3nb1
.include "../../graphics/meshoptimizer/buildlink3.mk"
.include "../../lang/libcxx/buildlink3.mk"
.include "../../security/aws-lc/buildlink3.mk"
DESKTOP_SOURCE_PATCHES+=	${WRKSRC:T} opencadstudio-dependencies
DESKTOP_SOURCE_PATCHES+=	acadrust-* acadrust-deps
DESKTOP_SOURCE_PATCHES+=	cryoglyph-* cryoglyph-deps
DESKTOP_SOURCE_PATCHES+=	iced-* iced-deps-tiny-skia-wgpu
DESKTOP_SOURCE_PATCHES+=	ifccad-* ifccad-deps
DESKTOP_SOURCE_PATCHES+=	winit-* winit-deps-opencadstudio

.include "../../lang/rust/emberbsd-cargo-desktop.mk"

ember-cargo-configure: opencad-mimalloc
.PHONY: opencad-mimalloc
opencad-mimalloc: ember-mimalloc-consumer-options
	${TOOL_PYTHONBIN} -B -I -S ${_PKGSRCDIR:Q}/devel/mimalloc/files/cargo-overrides.py \
	    --links mimalloc --library ${MIMALLOC_EMBED_LIBRARY:Q} \
	    --libdir ${BUILDLINK_DIR:Q}/lib --output ${WRKDIR:Q}/mimalloc-links.toml

.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../mk/bsd.pkg.mk"
