DISTNAME=	calibre-9.21.0
CATEGORIES=	misc
MASTER_SITES=	https://download.calibre-ebook.com/${PKGVERSION_NOREV}/
EXTRACT_SUFX=	.tar.xz
DISTFILES=	${DISTNAME}${EXTRACT_SUFX}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://www.calibre-ebook.com/
COMMENT=	E-book library management application
LICENSE=	gnu-gpl-v3

# The Chromium renderer needs a system fallback font even on a bare X server.
DEPENDS+=	dejavu-ttf-[0-9]*:../../fonts/dejavu-ttf
DEPENDS+=	poppler-utils-[0-9]*:../../print/poppler-utils
DEPENDS+=	${PYPKGPREFIX}-apify-fingerprint-datapoints>=0.17:../../www/py-apify-fingerprint-datapoints
DEPENDS+=	${PYPKGPREFIX}-apsw>=3.54.1.0:../../databases/py-apsw
DEPENDS+=	${PYPKGPREFIX}-beautifulsoup4>=4.15.0:../../www/py-beautifulsoup4
DEPENDS+=	${PYPKGPREFIX}-brotli>=1.2.1:../../archivers/py-brotli
DEPENDS+=	${PYPKGPREFIX}-browserforge>=2.1.1:../../www/py-browserforge
DEPENDS+=	${PYPKGPREFIX}-chardet>=7.7.0:../../converters/py-chardet
DEPENDS+=	${PYPKGPREFIX}-click>=8:../../devel/py-click
DEPENDS+=	${PYPKGPREFIX}-cryptodome>=4.6.0:../../security/py-cryptodome
DEPENDS+=	${PYPKGPREFIX}-dateutil>=4.0.0:../../time/py-dateutil
DEPENDS+=	${PYPKGPREFIX}-deprecated>=3.0.1:../../devel/py-deprecated
DEPENDS+=	${PYPKGPREFIX}-dns>=2.9.2:../../net/py-dns
DEPENDS+=	${PYPKGPREFIX}-feedparser>=6.0.14:../../textproc/py-feedparser
DEPENDS+=	${PYPKGPREFIX}-feedparser-sgmllib>=2.1.0:../../textproc/py-feedparser-sgmllib
DEPENDS+=	${PYPKGPREFIX}-fonttools>=4.68.0:../../fonts/py-fonttools
DEPENDS+=	${PYPKGPREFIX}-html2text>=2025.4.15:../../textproc/py-html2text
DEPENDS+=	${PYPKGPREFIX}-html5-parser>=0.5.1:../../textproc/py-html5-parser
DEPENDS+=	${PYPKGPREFIX}-html5lib>=1.1:../../textproc/py-html5lib
DEPENDS+=	${PYPKGPREFIX}-ifaddr>=0.2.0:../../net/py-ifaddr
DEPENDS+=	${PYPKGPREFIX}-inflate64>=1.0.4:../../archivers/py-inflate64
DEPENDS+=	${PYPKGPREFIX}-jaconv>=0.5.0:../../textproc/py-jaconv
DEPENDS+=	${PYPKGPREFIX}-jeepney>=0.9.0:../../sysutils/py-jeepney
DEPENDS+=	${PYPKGPREFIX}-kgcss>=1.5.0:../../textproc/py-kgcss
DEPENDS+=	${PYPKGPREFIX}-kovidgoyal-langtool>=1.3.0:../../textproc/py-kovidgoyal-langtool
DEPENDS+=	${PYPKGPREFIX}-lxml>=6.1.3:../../textproc/py-lxml
DEPENDS+=	${PYPKGPREFIX}-lxml-html-clean>=0.4.7:../../textproc/py-lxml-html-clean
DEPENDS+=	${PYPKGPREFIX}-markdown>=3.11.3:../../textproc/py-markdown
DEPENDS+=	${PYPKGPREFIX}-mechanize>=0.4.11:../../www/py-mechanize
DEPENDS+=	${PYPKGPREFIX}-msgpack>=1.2.4:../../devel/py-msgpack
DEPENDS+=	${PYPKGPREFIX}-multivolumefile>=0.2.3:../../archivers/py-multivolumefile
DEPENDS+=	${PYPKGPREFIX}-netifaces>=0.11.0:../../net/py-netifaces
DEPENDS+=	${PYPKGPREFIX}-Pillow>=13.0.0:../../graphics/py-Pillow
DEPENDS+=	${PYPKGPREFIX}-psutil>=7.2.2:../../sysutils/py-psutil
DEPENDS+=	${PYPKGPREFIX}-py7zr>=1.1.4:../../archivers/py-py7zr
DEPENDS+=	${PYPKGPREFIX}-pybcj>=1.0.8:../../archivers/py-pybcj
DEPENDS+=	${PYPKGPREFIX}-pykakasi>=2.3.0:../../textproc/py-pykakasi
DEPENDS+=	${PYPKGPREFIX}-pyppmd>=1.3.1:../../archivers/py-pyppmd
DEPENDS+=	${PYPKGPREFIX}-pystache>=0.6.8:../../www/py-pystache
DEPENDS+=	${PYPKGPREFIX}-pygments>=2.21.0:../../textproc/py-pygments
DEPENDS+=	${PYPKGPREFIX}-qt6>=6.12.2:../../x11/py-qt6
DEPENDS+=	${PYPKGPREFIX}-qt6-webengine>=6.140.1:../../x11/py-qt6-webengine
DEPENDS+=	${PYPKGPREFIX}-regex>=2026.11.19:../../textproc/py-regex
DEPENDS+=	${PYPKGPREFIX}-six>=1.17.0:../../lang/py-six
DEPENDS+=	${PYPKGPREFIX}-soupsieve>=4.1.3:../../www/py-soupsieve
DEPENDS+=	${PYPKGPREFIX}-texttable>=1.7.3:../../textproc/py-texttable
DEPENDS+=	${PYPKGPREFIX}-tzdata>=2026.6:../../time/py-tzdata
DEPENDS+=	${PYPKGPREFIX}-tzlocal>=5.4.5:../../time/py-tzlocal
DEPENDS+=	${PYPKGPREFIX}-typing-extensions>=4.16.0:../../devel/py-typing-extensions
DEPENDS+=	${PYPKGPREFIX}-unrardll>=0.1.7:../../archivers/py-unrardll
DEPENDS+=	${PYPKGPREFIX}-webencodings>=0.6.1:../../textproc/py-webencodings
DEPENDS+=	${PYPKGPREFIX}-wrapt>=2.5.2:../../devel/py-wrapt
DEPENDS+=	${PYPKGPREFIX}-zeroconf>=0.154.0:../../net/py-zeroconf
DEPENDS+=	${PYPKGPREFIX}-xxhash>=4.1.0:../../devel/py-xxhash

TOOL_DEPENDS+=	cmake>=3.21:../../devel/cmake
TOOL_DEPENDS+=	${PYPKGPREFIX}-qt-builder>=1.21.0:../../x11/py-qt-builder
TOOL_DEPENDS+=	${PYPKGPREFIX}-sip6>=6.17.3:../../x11/py-sip6
TOOL_DEPENDS+=	${PYPKGPREFIX}-sip-qt6>=13.13.2:../../x11/py-sip-qt6

EXTRACT_USING=	bsdtar
PYTHON_VERSIONS_INCOMPATIBLE+=	312 313
USE_LANGUAGES=	c c++
FORCE_CXX_STD=	c++20
USE_TOOLS+=	gmake pkg-config pax find sort chmod
INSTALLATION_DIRS=	share/doc/calibre share/applications share/icons/hicolor/256x256/apps

# One template generates all installed entry points. The Python modules
# and recipes are imported as data, including those shipped as executable.
SUBST_CLASSES+=		launcher
SUBST_STAGE.launcher=	pre-configure
SUBST_FILES.launcher=	setup/install.py
SUBST_VARS.launcher=	PYTHONBIN

MAKE_ENV+=	CALIBRE_CONFIG_DIRECTORY=${WRKDIR}/config
MAKE_ENV+=	CALIBRE_TARGET_PLATFORM=${OPSYS:tl}
MAKE_ENV+=	CALIBRE_PYQT6_BINDINGS_DIR=${BUILDLINK_DIR}/${PYSITELIB}/PyQt6/bindings
MAKE_ENV+=	CALIBRE_PYTHON_INCLUDE_DIRS=${BUILDLINK_DIR}/${PYINC}
MAKE_ENV+=	CALIBRE_PYTHON_LIB_DIR=${BUILDLINK_DIR}/lib
MAKE_ENV+=	CALIBRE_PYTHON_LDFLAGS=-L${BUILDLINK_DIR}/lib\ -lpython${PYVERSSUFFIX}
MAKE_ENV+=	CALIBRE_BUILD_JOBS=${_MAKE_JOBS_N:U1}
MAKE_ENV+=	PODOFO_INC_DIR=${BUILDLINK_DIR}/include/podofo
MAKE_ENV+=	PODOFO_LIB_DIR=${BUILDLINK_DIR}/lib
# setup.py runs CMake for the headless Qt plugin alongside SIP's qmake.
MAKE_ENV+=	CMAKE=${TOOLBASE}/bin/cmake
MAKE_ENV+=	CMAKE_PREFIX_PATH=${QTDIR}
EMBERBSD_CROSS_CMAKE_ARGS+=	-DQT_HOST_PATH:PATH=${QT_HOST_PATH:Q}
MAKE_ENV+=	QMAKE=${QT6_QMAKE}
MAKE_ENV+=	LFLAGS=${LDFLAGS:Q}

post-extract:
	# The portable Linux bundle launcher assumes Bash and a bundled runtime.
	${RM} ${WRKSRC}/resources/calibre-portable.sh
	${FIND} ${WRKSRC}/src ${WRKSRC}/recipes ${WRKSRC}/resources/images -type f \
	    -perm -0100 \( -name '*.py' -o -name '*.recipe' -o -name '*.png' \) \
	    -exec ${CHMOD} a-x {} +

# calibre uses its own setup.py commands and staging-root convention.
do-build:
	cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} ${TOOL_PYTHONBIN} setup.py build

do-install:
	cd ${WRKSRC} && ${SETENV} ${INSTALL_ENV} ${MAKE_ENV} ${TOOL_PYTHONBIN} \
	    setup.py install --prefix=${PREFIX} --root=${DESTDIR:Q}${PREFIX} --no-postinstall

post-install:
	${INSTALL_DATA} ${FILESDIR}/*.desktop ${DESTDIR}${PREFIX}/share/applications
.for src icon in lt gui viewer viewer tweak ebook-edit
	${INSTALL_DATA} ${WRKSRC}/resources/images/${src}.png \
	    ${DESTDIR}${PREFIX}/share/icons/hicolor/256x256/apps/calibre-${icon}.png
.endfor
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/share/calibre/recipes
	cd ${WRKSRC}/recipes && pax -wr -pma *.recipe ${DESTDIR}${PREFIX}/share/calibre/recipes
	cd ${WRKSRC} && pax -wr -pma Changelog* README.md COPYRIGHT INSTALL.rst LICENSE.* ${DESTDIR}${PREFIX}/share/doc/calibre

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; ${FIND} . \( -type f -o -type l \) -print | ${SORT} | ${SED} 's,^./,,';

.include "../../lang/python/batteries-included.mk"
.include "../../lang/python/pyversion.mk"
.include "../../archivers/bzip2/buildlink3.mk"
BUILDLINK_API_DEPENDS.espeak-ng+=	espeak-ng>=1.52.0nb9
.include "../../audio/espeak-ng/buildlink3.mk"
.include "../../databases/sqlite3/buildlink3.mk"
.include "../../devel/libmtp/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../devel/libusb1/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/libavif/buildlink3.mk"
.include "../../graphics/libjxl/buildlink3.mk"
.include "../../graphics/libwebp/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../local-ai/onnxruntime/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../print/podofo/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../graphics/hicolor-icon-theme/buildlink3.mk"
.include "../../textproc/hunspell/buildlink3.mk"
.include "../../textproc/hyphen/buildlink3.mk"
.include "../../textproc/libstemmer/buildlink3.mk"
.include "../../textproc/icu/buildlink3.mk"
.include "../../textproc/uchardet/buildlink3.mk"
.include "../../databases/shared-mime-info/mimedb.mk"
.include "../../x11/py-qt6/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
# Earlier cross builds provided printToPdf() without the PDF backend.
BUILDLINK_API_DEPENDS.qt6-qtwebengine+=	qt6-qtwebengine>=6.140.1nb1
.include "../../www/qt6-qtwebengine/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
