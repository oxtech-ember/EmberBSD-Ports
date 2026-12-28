# Shared Node module installation; each package owns its version,
# archive, checksums, patches and pkgsrc dependency declarations.
# Executable scripts need a fixed interpreter in the selected package prefix.
.if !empty(REPLACE_NODEJS:U)
DEPENDS+= nodejs>=26:../../lang/nodejs
.include "../../lang/nodejs/application.mk"
do-configure:
	${DO_NADA}
.else
NO_CONFIGURE= yes
.endif
.if defined(JS_NATIVE_ADDON)
USE_LANGUAGES= c++
USE_CXX_FEATURES+= c++20
BUILDLINK_API_DEPENDS.nodejs+= nodejs>=26<27
.include "../../lang/nodejs/buildlink3.mk"
_JS_ADDON_FLAGS= -shared
.if ${OPSYS} == "Darwin"
_JS_ADDON_FLAGS= -bundle -undefined dynamic_lookup
.endif
.else
NO_ARCH= yes
USE_LANGUAGES= # JavaScript source
.endif
USE_TOOLS+= find sort
PYTHON_FOR_BUILD_ONLY= tool
# Explicit patch-created backups only; upstream .orig files are not blanket exclusions.
JS_MODULE_PATCH_BACKUPS?=
JS_MODULE_DEPENDS?=
# Mandatory peers supplied by the consuming runtime, not this source package.
# The consumer must validate the installed package.json peer ranges.
JS_MODULE_EXTERNAL_PEERS?=
.if !empty(JS_MODULE_EXTERNAL_PEERS)
BUILD_DEFS+= JS_MODULE_EXTERNAL_PEERS
.endif
_JS_MODULE_DIR= ${PREFIX}/lib/node_modules/${JS_MODULE_NAME}
_JS_MODULE_ARGS=
.for _js_dep in ${JS_MODULE_DEPENDS}
DEPENDS+= ${_js_dep:C/^[^=]*=//}
_JS_MODULE_ARGS+= --dependency ${_js_dep:C/=.*//:Q}
.endfor
.for _js_peer in ${JS_MODULE_EXTERNAL_PEERS}
_JS_MODULE_ARGS+= --external-peer ${_js_peer:Q}
.endfor

do-build:
	${TOOL_PYTHONBIN:Q} -B -I -S ${_PKGSRCDIR:Q}/mk/emberbsd-js-validate.py \
	    --source ${WRKSRC:Q} --name ${JS_MODULE_NAME:Q} --version ${PKGVERSION_NOREV:Q} ${_JS_MODULE_ARGS}

.if defined(JS_NATIVE_ADDON)
# The source tree has no prebuilt binaries. Build for the target Node ABI.
	cd ${WRKSRC:Q} && ${CXX} ${CPPFLAGS} ${CXXFLAGS} -std=c++20 -fPIC \
	    -I${BUILDLINK_DIR:Q}/include/node ${JS_NATIVE_SOURCES} \
	    ${_JS_ADDON_FLAGS} ${LDFLAGS} ${LIBS} -o ${WRKDIR:Q}/${JS_NATIVE_ADDON:Q}.node
.endif

do-install:
	${INSTALL_DATA_DIR} ${DESTDIR:Q}${_JS_MODULE_DIR:H:Q}
	${CP} -R ${WRKSRC:Q} ${DESTDIR:Q}${_JS_MODULE_DIR:Q}
.if defined(JS_NATIVE_ADDON)
	${INSTALL_LIB_DIR} ${DESTDIR:Q}${_JS_MODULE_DIR:Q}/build/Release
	${INSTALL_LIB} ${WRKDIR:Q}/${JS_NATIVE_ADDON:Q}.node ${DESTDIR:Q}${_JS_MODULE_DIR:Q}/build/Release/
.endif
.for _js_backup in ${JS_MODULE_PATCH_BACKUPS}
	@case ${_js_backup:Q} in /*|..|../*|*/..|*/../*|./*|*/./*|*/.) ${ECHO} "Invalid JS patch backup" >&2; exit 1 ;; esac
	@case ${_js_backup:Q} in *.orig) ;; *) ${ECHO} "Invalid JS patch backup" >&2; exit 1 ;; esac
	${RM} ${DESTDIR:Q}${_JS_MODULE_DIR:Q}/${_js_backup:Q}
.endfor

_JS_MODULE_PLIST= ${WRKDIR}/javascript-module.plist
GENERATE_PLIST+= cd ${DESTDIR:Q}${PREFIX:Q} || exit 1; \
    ${FIND} lib/node_modules/${JS_MODULE_NAME:Q} \( -type f -o -type l \) -print > ${_JS_MODULE_PLIST:Q} || exit 1; \
    ${SORT} ${_JS_MODULE_PLIST:Q} || exit 1;
.include "../../lang/python/tool.mk"
