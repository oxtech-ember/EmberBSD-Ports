# Electron 45.7.0 runtime for NetBSD.
# Target execution, GUI and hardware acceptance remain pending.

DISTNAME=	electron-45.7.0
PKGREVISION=	2
CATEGORIES=	devel
# The source owner prepares the complete pinned workspace separately.  The
# controller verifies it; no prebuilt distribution ZIP is a build input.
DISTFILES=
# The selected workspace already contains the owner's complete patch series.
# Keep the pkgsrc scratch directory separate from that reusable source tree.
WRKSRC=		${WRKDIR}

CHROMIUM_VERSION=	156.0.8078.129

MAINTAINER=	oxtech-ember@users.noreply.github.com
HOMEPAGE=	https://www.electronjs.org/
COMMENT=	Build cross-platform desktop apps with JavaScript, HTML, and CSS
LICENSE=	mit AND mpl-2.0 AND modified-bsd

# Cross-build with the shared Clang/LLVM SDK and matching EmberBSD runtime.
# Select GCC only through an explicit platform profile.
USE_CROSS_COMPILE=	yes
USE_LANGUAGES=		c c++
USE_TOOLS+=		pkg-config

# Scan the private ELF even though bin/electron is a shell launcher.
CHECK_SHLIBS_EXTRA+=	lib/electron44/electron

# V8 requires executable memory; mark this ELF through pkgsrc's PaX owner.
NOT_PAX_MPROTECT_SAFE+=	lib/electron44/electron

# The selected GN must support implicit compiler outputs and PCH paths.
TOOL_DEPENDS+= gn>=2610nb1:../../devel/gn

# Blink uses native gperf to generate lookup tables.
TOOL_DEPENDS+= gperf-[0-9]*:../../devel/gperf

# The selected native flatc generates target headers during the build.
TOOL_DEPENDS+= flatbuffers>=25.12.19.1:../../devel/flatbuffers
TOOL_DEPENDS+= crc32c>=1.1.2:../../devel/crc32c
TOOL_DEPENDS+= libsrtp>=2.8.3:../../security/libsrtp
TOOL_DEPENDS+= libyuv>=0.0.1978:../../multimedia/libyuv

TOOL_DEPENDS+= expat>=2.10.0nb1:../../textproc/expat

.if ${EMBERBSD_ELECTRON_SHARED_SPIRV_TOOLS:Uno} == "yes"
TOOL_DEPENDS+= spirv-tools>=2026.4nb5:../../parallel/spirv-tools
TOOL_DEPENDS+= spirv-headers>=1.4.363.0nb1:../../parallel/spirv-headers
.endif

.if ${EMBERBSD_ELECTRON_SHARED_CPUINFO:Uno} == "yes"
TOOL_DEPENDS+= cpuinfo>=0.0.20261104:../../sysutils/cpuinfo
.endif

.if ${EMBERBSD_ELECTRON_SHARED_VULKAN:Uno} == "yes"
TOOL_DEPENDS+= vulkan-loader>=1.4.363.0nb1:../../graphics/vulkan-loader
TOOL_DEPENDS+= vulkan-headers>=1.4.363.0:../../graphics/vulkan-headers
.endif

.if ${EMBERBSD_ELECTRON_SHARED_WOFF2:Uno} == "yes"
TOOL_DEPENDS+= woff2>=1.0.2nb4:../../fonts/woff2
.endif

.if ${EMBERBSD_ELECTRON_SHARED_SNAPPY:Uno} == "yes"
TOOL_DEPENDS+= snappy>=1.3.1nb1:../../devel/snappy
.endif

.if ${EMBERBSD_ELECTRON_SHARED_PFFFT:Uno} == "yes"
TOOL_DEPENDS+= pffft>=1.1.0nb2:../../audio/pffft
.endif

.if ${EMBERBSD_ELECTRON_SHARED_OPENH264:Uno} == "yes"
TOOL_DEPENDS+= openh264>=2.7.0:../../multimedia/openh264
.endif

.if ${EMBERBSD_ELECTRON_SHARED_PDF_LIBRARIES:Uno} == "yes"
TOOL_DEPENDS+= lcms2>=2.19.1nb2:../../graphics/lcms2
TOOL_DEPENDS+= openjpeg>=2.5.4nb1:../../graphics/openjpeg
TOOL_DEPENDS+= tiff>=4.7.2nb2:../../graphics/tiff
.endif

.if ${EMBERBSD_ELECTRON_SHARED_CODECS:Uno} == "yes"
TOOL_DEPENDS+= dav1d>=1.5.4:../../multimedia/dav1d
TOOL_DEPENDS+= libaom>=3.15.2:../../multimedia/libaom
TOOL_DEPENDS+= libvpx>=1.17.0:../../multimedia/libvpx
TOOL_DEPENDS+= libopus>=1.6.1nb1:../../audio/libopus
TOOL_DEPENDS+= flac>=1.5.0nb1:../../audio/flac
.endif

.if ${EMBERBSD_ELECTRON_SHARED_FFMPEG:Uno} == "yes"
TOOL_DEPENDS+= ffmpeg9>=9.0.2nb7:../../multimedia/ffmpeg9
.endif

.if ${EMBERBSD_ELECTRON_SHARED_MINIZIP:Uno} == "yes"
TOOL_DEPENDS+= minizip-ng>=4.2.2nb2:../../archivers/minizip-ng
.endif

.if ${EMBERBSD_ELECTRON_SHARED_XML:Uno} == "yes"
TOOL_DEPENDS+= libxml2>=2.15.4nb5:../../textproc/libxml2
TOOL_DEPENDS+= libxslt>=1.1.45nb3:../../textproc/libxslt
.endif

.if ${EMBERBSD_ELECTRON_SHARED_IMAGE:Uno} == "yes"
TOOL_DEPENDS+= libjpeg-turbo>=3.2.1nb1:../../graphics/libjpeg-turbo
TOOL_DEPENDS+= libwebp>=1.6.0nb4:../../graphics/libwebp
.endif

.if ${EMBERBSD_ELECTRON_SHARED_FONT:Uno} == "yes"
TOOL_DEPENDS+= freetype2>=2.15.0nb2:../../graphics/freetype2
TOOL_DEPENDS+= harfbuzz>=15.0.0nb3:../../fonts/harfbuzz
.endif

# Shared native JavaScript providers selected by the Electron producer.
TOOL_DEPENDS+= node-electron-asar>=4.3.1:../../devel/node-electron-asar
TOOL_DEPENDS+= node-electron-docs-parser>=3.0.3:../../devel/node-electron-docs-parser
TOOL_DEPENDS+= node-electron-typescript-definitions>=10.0.0:../../devel/node-electron-typescript-definitions
TOOL_DEPENDS+= node-types-node>=26.6.6:../../devel/node-types-node
TOOL_DEPENDS+= node-pre-flight>=2.0.0:../../devel/node-pre-flight
TOOL_DEPENDS+= rolldown>=1.2.16:../../devel/rolldown
TOOL_DEPENDS+= node-semver>=7.8.5:../../devel/node-semver
TOOL_DEPENDS+= typescript>=7.0.2:../../lang/typescript
TOOL_DEPENDS+= node-primer-octicons>=19.42.0:../../devel/node-primer-octicons
TOOL_DEPENDS+= node-postcss-minify>=1.2.0:../../devel/node-postcss-minify
TOOL_DEPENDS+= rollup>=4.65.1:../../devel/rollup
TOOL_DEPENDS+= esbuild>=0.28.2:../../www/esbuild
TOOL_DEPENDS+= node-lit>=3.3.3:../../devel/node-lit
TOOL_DEPENDS+= node-types-dom-speech-recognition>=0.0.12:../../devel/node-types-dom-speech-recognition
TOOL_DEPENDS+= node-ts-proto>=2.18.3:../../devel/node-ts-proto
TOOL_DEPENDS+= node-acorn>=8.19.0:../../devel/node-acorn
TOOL_DEPENDS+= node-terser>=5.51.4:../../devel/node-terser
TOOL_DEPENDS+= node-js-yaml>=5.5.0:../../devel/node-js-yaml
TOOL_DEPENDS+= node-yargs>=18.2.0:../../devel/node-yargs
TOOL_DEPENDS+= node-svgo>=4.1.0:../../devel/node-svgo
TOOL_DEPENDS+= node-uuid>=14.0.3:../../devel/node-uuid
TOOL_DEPENDS+= node-cssnano>=9.9.0:../../devel/node-cssnano
TOOL_DEPENDS+= node-postcss>=8.5.32:../../devel/node-postcss
TOOL_DEPENDS+= node-types-estree>=1.0.10:../../devel/node-types-estree
TOOL_DEPENDS+= node-types-filesystem>=0.0.36:../../devel/node-types-filesystem
TOOL_DEPENDS+= node-types-filewriter>=0.0.33:../../devel/node-types-filewriter
TOOL_DEPENDS+= node-types-json-schema>=7.0.15:../../devel/node-types-json-schema
TOOL_DEPENDS+= node-undici-types>=8.12.3:../../devel/node-undici-types

# Inputs and producer work are selected explicitly in producer.mk.
# The prepared source owner applies patches before the controller verifies it.
# Override the pkgsrc patch target so recipe-local patches are not applied twice.
do-patch:
	@${DO_NADA}

.include "../../mk/bsd.prefs.mk"
.include "../../lang/nodejs/host-tools.mk"

# Crashpad generates Mach interfaces with the native Darwin SDK tools.
.if ${NATIVE_OPSYS} == "Darwin"
TOOL_DEPENDS+= mig>=138:../../devel/mig
.endif

pre-configure: nodejs-check-tool
.include "producer.mk"

.include "runtime-dependencies.mk"
.include "../../mk/bsd.pkg.mk"
