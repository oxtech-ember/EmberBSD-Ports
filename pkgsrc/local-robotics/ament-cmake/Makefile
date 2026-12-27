# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	ament_cmake-2.8.10
PKGNAME=	ament-cmake-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ament/ament_cmake/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ament/ament_cmake
COMMENT=	Build ROS 2 packages with the upstream ament CMake modules
LICENSE=	apache-2.0

ROS_MODULES+=	ament_cmake_core
ROS_MODULES+=	ament_cmake_export_definitions
ROS_MODULES+=	ament_cmake_export_include_directories
ROS_MODULES+=	ament_cmake_export_libraries
ROS_MODULES+=	ament_cmake_export_link_flags
ROS_MODULES+=	ament_cmake_gen_version_h
ROS_MODULES+=	ament_cmake_include_directories
ROS_MODULES+=	ament_cmake_libraries
ROS_MODULES+=	ament_cmake_python
ROS_MODULES+=	ament_cmake_version
ROS_MODULES+=	ament_cmake_export_targets
ROS_MODULES+=	ament_cmake_export_dependencies
ROS_MODULES+=	ament_cmake_target_dependencies
ROS_MODULES+=	ament_cmake_test
ROS_MODULES+=	ament_cmake
ROS_MODULES+=	ament_cmake_vendor_package
ROS_MODULES+=	ament_cmake_google_benchmark
ROS_MODULES+=	ament_cmake_gtest
ROS_MODULES+=	ament_cmake_pytest
ROS_MODULES+=	ament_cmake_gmock
ROS_MODULES+=	ament_cmake_python_test
ROS_MODULES+=	ament_cmake_auto

DEPENDS+=	${PYPKGPREFIX}-ament-package-[0-9]*:../../local-robotics/py-ament-package
DEPENDS+=	${PYPKGPREFIX}-catkin-pkg-[0-9]*:../../local-robotics/py-catkin-pkg

# The upstream install rule copies the entire cmake directory.
post-patch:
	${RM} -f ${WRKSRC}/ament_cmake_core/cmake/environment/ament_cmake_environment_package_hook.cmake.orig \
	    ${WRKSRC}/ament_cmake_core/cmake/environment_hooks/ament_environment_hooks.cmake.orig

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
