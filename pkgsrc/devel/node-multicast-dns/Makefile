# Origin: EmberBSD (AI-assisted).
DISTNAME= multicast-dns-7.2.5
PKGNAME= node-multicast-dns-7.2.5
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/multicast-dns/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/multicast-dns
COMMENT= Common multicast-dns JavaScript module
LICENSE= mit
JS_MODULE_NAME= multicast-dns
JS_MODULE_DEPENDS+= dns-packet=node-dns-packet>=5.6.1:../../devel/node-dns-packet
JS_MODULE_DEPENDS+= thunky=node-thunky>=1.1.0:../../devel/node-thunky
REPLACE_NODEJS+= cli.js

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
