# EmPy template interpreter used by ROS 2 interface generators.
DISTNAME=	empy-4.2.1
PKGNAME=	${PYPKGPREFIX}-${DISTNAME}
CATEGORIES=	textproc python
MASTER_SITES=	${MASTER_SITE_PYPI:=e/empy/}

HOMEPAGE=	https://pypi.org/project/empy/
COMMENT=	Template interpreter for Python
MAINTAINER=	anthony.mallet@laas.fr
LICENSE=	modified-bsd

REPLACE_PYTHON+=	em.py
PYTHON_SELF_CONFLICT=	yes
INSTALLATION_DIRS=	bin share/doc/empy

post-install: install-wrapper install-doc

.PHONY: install-wrapper install-doc
install-wrapper:
	${INSTALL_SCRIPT} ${WRKSRC}/em.py \
		${DESTDIR}${PREFIX}/bin/empy-${PYVERSSUFFIX}
	cd ${DESTDIR}${PREFIX}/bin && ${LN} -sf empy-${PYVERSSUFFIX} empy

install-doc:
	${INSTALL_DATA} ${WRKSRC}/README.md ${DESTDIR}${PREFIX}/share/doc/empy/README.md
	${INSTALL_DATA} ${WRKSRC}/LICENSE.md ${DESTDIR}${PREFIX}/share/doc/empy/LICENSE.md

.include "../../lang/python/application.mk"
.include "../../lang/python/egg.mk"
.include "../../mk/bsd.pkg.mk"
