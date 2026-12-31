# $NetBSD: options.mk,v 1.13 2024/08/20 16:34:32 gdt Exp $

PKG_OPTIONS_VAR=	PKG_OPTIONS.uhd
PKG_SUPPORTED_OPTIONS=	doxygen mpmd
.if ${USE_CROSS_COMPILE:tl} != "yes"
PKG_SUGGESTED_OPTIONS+=	mpmd
.endif

.include "../../mk/bsd.options.mk"

PLIST_SRC=	${PLIST_SRC_DFLT}

.if !empty(PKG_OPTIONS:Mdoxygen)
TOOL_DEPENDS+=	doxygen>=1.8.15:../../devel/doxygen
CMAKE_CONFIGURE_ARGS+=	-DENABLE_MANUAL=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DOXYGEN=ON
# different versions of Doxygen generate different files
PLIST_SRC+=	${WRKDIR}/PLIST.DOCS
.PHONY: doxygen-plist
post-install: doxygen-plist
doxygen-plist:
	${RM} -f ${WRKDIR}/PLIST.DOCS
	cd ${DESTDIR}${PREFIX} && \
	${FIND} share/doc/uhd/doxygen -type f -print > ${WRKDIR}/PLIST.DOCS
.else
CMAKE_CONFIGURE_ARGS+=	-DENABLE_MANUAL=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DOXYGEN=OFF
.endif

.if !empty(PKG_OPTIONS:Mmpmd)
CMAKE_CONFIGURE_ARGS+=	-DENABLE_MPMD=ON
DEPENDS+=	${PYPKGPREFIX}-grpcio>=1.86.1:../../net/py-grpcio
.include "../../devel/protobuf/buildlink3.mk"
.include "../../net/grpc/buildlink3.mk"
.if ${USE_CROSS_COMPILE:tl} == "yes"
.include "../../devel/protobuf/host-protoc.mk"
TOOL_DEPENDS+=	grpc-1.86.1{,nb[0-9]*}:../../net/grpc
TOOL_DEPENDS+=	${PYPKGPREFIX}-grpcio>=1.86.1:../../net/py-grpcio
CMAKE_CONFIGURE_ARGS+=	-DGRPC_CPP_PLUGIN:FILEPATH=${TOOLBASE}/bin/grpc_cpp_plugin
CMAKE_CONFIGURE_ARGS+=	-DGRPC_PYTHON_PLUGIN:FILEPATH=${TOOLBASE}/bin/grpc_python_plugin
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_gRPC=ON
.endif
.else
CMAKE_CONFIGURE_ARGS+=	-DENABLE_MPMD=OFF
.endif
