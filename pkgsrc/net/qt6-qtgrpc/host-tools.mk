# $NetBSD$
#
# A cross build runs the protoc plugins from the native package.

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && !defined(QT6_QTGRPC_HOST_TOOLS_MK)
QT6_QTGRPC_HOST_TOOLS_MK:=
.include "../../x11/qt6-qtbase/host-tools.mk"
.include "../../devel/protobuf/host-protoc.mk"

# Qt's FindWrapProtoc.cmake uses its own find_program cache entry.
# Use the checked host tool even when the buildlink path comes first.
CMAKE_CONFIGURE_ARGS+=	-D__WrapProtoc_protoc_imported_location:FILEPATH=${PROTOC_FOR_BUILD:Q}

TOOL_DEPENDS+=	qt6-qtgrpc>=6.12.1:../../net/qt6-qtgrpc
CMAKE_CONFIGURE_ARGS+=	-DQt6ProtobufTools_DIR:PATH=${TOOLBASE}/qt6/lib/cmake/Qt6ProtobufTools
CMAKE_CONFIGURE_ARGS+=	-DQt6GrpcTools_DIR:PATH=${TOOLBASE}/qt6/lib/cmake/Qt6GrpcTools
.endif
