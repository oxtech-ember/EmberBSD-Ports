# $NetBSD$

DISTNAME=	pycxx-7.2.0
CATEGORIES=	devel python
MASTER_SITES=	${MASTER_SITE_SOURCEFORGE:=cxx/CXX/PyCXX%20V${PKGVERSION_NOREV}/}
DIST_SUBDIR=	pycxx

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://cxx.sourceforge.net/
COMMENT=	C++ headers and sources for Python extension modules
LICENSE=	modified-bsd

USE_LANGUAGES=	# none
NO_BUILD=	yes

INSTALLATION_DIRS= include/CXX/Python3 lib/PyCXX/src lib/pkgconfig share/licenses/pycxx

SUBST_CLASSES+=		pkgconfig
SUBST_STAGE.pkgconfig=	post-install
SUBST_FILES.pkgconfig=	${DESTDIR}${PREFIX}/lib/pkgconfig/PyCXX.pc
SUBST_SED.pkgconfig=	-e 's|@PREFIX@|${PREFIX}|g'

do-install:
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/include/CXX/Python3
	${INSTALL_DATA_DIR} ${DESTDIR}${PREFIX}/lib/PyCXX/src
	${INSTALL_DATA} ${WRKSRC}/CXX/WrapPython.h ${WRKSRC}/CXX/*.hxx ${DESTDIR}${PREFIX}/include/CXX/
	${INSTALL_DATA} ${WRKSRC}/CXX/Python3/*.hxx ${DESTDIR}${PREFIX}/include/CXX/Python3/
	${INSTALL_DATA} ${WRKSRC}/Src/Python3/cxxextensions.c \
	    ${WRKSRC}/Src/Python3/cxx_extensions.cxx \
	    ${WRKSRC}/Src/Python3/cxxsupport.cxx \
	    ${WRKSRC}/Src/Python3/cxx_exceptions.cxx \
	    ${WRKSRC}/Src/IndirectPythonInterface.cxx \
	    ${DESTDIR}${PREFIX}/lib/PyCXX/src/
	${INSTALL_DATA} ${FILESDIR}/PyCXX.pc ${DESTDIR}${PREFIX}/lib/pkgconfig/
	${INSTALL_DATA} ${WRKSRC}/COPYRIGHT ${DESTDIR}${PREFIX}/share/licenses/pycxx/

.include "../../mk/bsd.pkg.mk"
