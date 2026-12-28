# Origin: EmberBSD (AI-assisted).
DISTNAME= zigbee-herdsman-converters-26.147.0
PKGNAME= node-zigbee-herdsman-converters-26.147.0
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/zigbee-herdsman-converters/-/
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://www.npmjs.com/package/zigbee-herdsman-converters
COMMENT= Common zigbee-herdsman-converters JavaScript module
LICENSE= mit
JS_MODULE_NAME= zigbee-herdsman-converters
JS_MODULE_DEPENDS+= iconv-lite=node-iconv-lite>=0.7.3:../../devel/node-iconv-lite
JS_MODULE_DEPENDS+= semver=node-semver>=7.8.6:../../devel/node-semver
JS_MODULE_DEPENDS+= zigbee-herdsman=node-zigbee-herdsman>=11.4.2:../../devel/node-zigbee-herdsman

.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
