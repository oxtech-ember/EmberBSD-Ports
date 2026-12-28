# Origin: EmberBSD (AI-assisted).
DISTNAME= dns-packet-5.6.1
PKGNAME= node-dns-packet-5.6.1
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/dns-packet/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/dns-packet
COMMENT= Common dns-packet JavaScript module
LICENSE= mit
JS_MODULE_NAME= dns-packet
JS_MODULE_DEPENDS+= @leichtgewicht/ip-codec=node-leichtgewicht-ip-codec>=2.0.5:../../devel/node-leichtgewicht-ip-codec

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
