# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rosidl-5.2.4
PKGNAME=	rosidl-runtime-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rosidl/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rosidl
COMMENT=	C and C++ ROS 2 interface runtimes and introspection
LICENSE=	apache-2.0

ROS_MODULES+=	rosidl_buffer
ROS_MODULES+=	rosidl_typesupport_interface
ROS_MODULES+=	rosidl_runtime_c
ROS_MODULES+=	rosidl_runtime_cpp
ROS_MODULES+=	rosidl_typesupport_introspection_c
ROS_MODULES+=	rosidl_typesupport_introspection_cpp
ROS_MODULES+=	rosidl_adapter
ROS_MODULES+=	rosidl_parser
ROS_MODULES+=	rosidl_cmake
ROS_MODULES+=	rosidl_generator_type_description
ROS_MODULES+=	rosidl_generator_c
ROS_MODULES+=	rosidl_generator_cpp

.include "../../local-robotics/rcutils/buildlink3.mk"
ROS_PYTHON_MODULES=	rosidl_cli rosidl_pycommon
DEPENDS+=	${PYPKGPREFIX}-empy-[0-9]*:../../textproc/py-empy
DEPENDS+=	${PYPKGPREFIX}-lark-[0-9]*:../../lang/py-lark
DEPENDS+=	${PYPKGPREFIX}-yaml-[0-9]*:../../textproc/py-yaml

REPLACE_PYTHON+=	rosidl_adapter/scripts/*.py
REPLACE_PYTHON+=	rosidl_generator_*/bin/rosidl_generator_*
REPLACE_PYTHON+=	rosidl_parser/bin/idl2png
REPLACE_PYTHON+=	rosidl_typesupport_introspection_*/bin/rosidl_typesupport_introspection_*
.include "../ros2.mk"
.include "../../lang/python/application.mk"
.include "../../mk/bsd.pkg.mk"
