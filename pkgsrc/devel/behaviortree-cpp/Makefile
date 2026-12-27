# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	behaviortree_cpp_v4-4.11.2
PKGNAME=	behaviortree-cpp-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/BehaviorTree/BehaviorTree.CPP/tar.gz/refs/tags/${PKGVERSION_NOREV}

WRKSRC=		${WRKDIR}/BehaviorTree.CPP-${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/BehaviorTree/BehaviorTree.CPP
COMMENT=	C++ behavior tree library for ROS 2
LICENSE=	mit

# The project names its upstream archive root independently of its ROS package.
ROS_MODULES+=	.

# Use Ports providers for shared/public dependencies. Keep only internal
# minicoro and minitrace sources because this pkgsrc tree has no providers.
CMAKE_CONFIGURE_ARGS+=	-DBTCPP_SHARED_LIBS=ON
CMAKE_CONFIGURE_ARGS+=	-DBTCPP_BUILD_TOOLS=OFF
CMAKE_CONFIGURE_ARGS+=	-DBTCPP_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DBTCPP_GROOT_INTERFACE=OFF
CMAKE_CONFIGURE_ARGS+=	-DBTCPP_SQLITE_LOGGING=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_VENDORED_FLATBUFFERS=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_VENDORED_JSON=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_VENDORED_MAGIC_ENUM=OFF
CMAKE_CONFIGURE_ARGS+=	-DUSE_VENDORED_MINICORO=ON
CMAKE_CONFIGURE_ARGS+=	-DUSE_VENDORED_MINITRACE=ON

# The upstream install rule copies all public headers.
post-patch:
	${RM} -f ${WRKSRC}/include/behaviortree_cpp/utils/polymorphic_cast_registry.hpp.orig

.include "../../devel/flatbuffers/buildlink3.mk"
.include "../../devel/magic_enum/buildlink3.mk"
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../textproc/nlohmann-json/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.include "../../local-robotics/ros2.mk"
.include "../../mk/bsd.pkg.mk"
