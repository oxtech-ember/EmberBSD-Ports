# $NetBSD: Makefile,v 1.3 2025/10/26 12:15:39 ryoon Exp $

PKGCONFIG_OVERRIDE+=	sentencepiece.pc.in

CMAKE_CONFIGURE_ARGS+=	-DSPM_ABSL_PROVIDER=package
CMAKE_CONFIGURE_ARGS+=	-DSPM_PROTOBUF_PROVIDER=package
CMAKE_CONFIGURE_ARGS+=	-DSPM_ENABLE_LITE=OFF
CMAKE_CONFIGURE_ARGS+=	-DSPM_FLATC_EXECUTABLE=${FLATC_FOR_BUILD}
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_FULLY_DISCONNECTED=ON
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_OpenMP=ON

.include "Makefile.common"

.include "../../devel/darts-clone/buildlink3.mk"
.include "../../devel/libsais/buildlink3.mk"
.include "../../devel/flatbuffers/buildlink3.mk"
.include "../../devel/flatbuffers/host-flatc.mk"
.include "../../devel/abseil/buildlink3.mk"
.include "../../devel/protobuf/host-protoc.mk"
.include "../../devel/protobuf/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
