# Origin: EmberBSD contributors (AI-assisted).
DISTNAME= bindings-cpp-13.0.1
PKGNAME= node-serialport-bindings-cpp-13.0.1
CATEGORIES= devel
MASTER_SITES= https://registry.npmjs.org/@serialport/bindings-cpp/-/
DIST_SUBDIR= nodejs/node-serialport-bindings-cpp
EXTRACT_SUFX= .tgz
WRKSRC= ${WRKDIR}/package
HOMEPAGE= https://serialport.io/
COMMENT= Native serial port bindings for Node.js
LICENSE= mit

JS_MODULE_NAME= @serialport/bindings-cpp
JS_MODULE_PATCH_BACKUPS+= package.json.orig dist/index.js.orig dist/netbsd-list.js.orig
JS_MODULE_PATCH_BACKUPS+= dist/poller.js.orig dist/unix-read.js.orig src/poller.cpp.orig src/poller.h.orig
JS_MODULE_DEPENDS+= @serialport/bindings-interface=node-serialport-bindings-interface>=1.2.2:../../devel/node-serialport-bindings-interface
JS_MODULE_DEPENDS+= @serialport/parser-readline=node-serialport-parser-readline>=13.0.0:../../devel/node-serialport-parser-readline
JS_MODULE_DEPENDS+= debug=node-debug>=4.4.3:../../devel/node-debug
JS_MODULE_DEPENDS+= node-addon-api=node-node-addon-api>=8.9.2:../../devel/node-node-addon-api
JS_MODULE_DEPENDS+= node-gyp-build=node-node-gyp-build>=4.8.4:../../devel/node-node-gyp-build

JS_NATIVE_ADDON= bindings
JS_NATIVE_SOURCES= src/serialport.cpp src/serialport_unix.cpp src/poller.cpp
CPPFLAGS+= -DNAPI_CPP_EXCEPTIONS
.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "Darwin"
JS_NATIVE_SOURCES+= src/darwin_list.cpp
LIBS+= -framework CoreFoundation -framework IOKit
.elif ${OPSYS} == "Linux"
JS_NATIVE_SOURCES+= src/serialport_linux.cpp
.endif

post-extract:
	${RM} -rf ${WRKSRC:Q}/prebuilds

.include "../../devel/node-node-addon-api/buildlink3.mk"
.include "../../mk/emberbsd-javascript.mk"
.include "../../mk/bsd.pkg.mk"
