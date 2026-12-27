# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	generate-parameter-library
.if !defined(GENERATE_PARAMETER_LIBRARY_BUILDLINK3_MK)
GENERATE_PARAMETER_LIBRARY_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.generate-parameter-library+=	generate-parameter-library>=1.5.0
BUILDLINK_PKGSRCDIR.generate-parameter-library?=	../../local-robotics/generate-parameter-library
BUILDLINK_CONTENTS_FILTER.generate-parameter-library=	${EGREP} '^((include|lib|share)/|bin/generate_parameter_library_cpp$$)'
# The consumer runs the generator with the host interpreter.
TOOL_DEPENDS+=	${PYPKGPREFIX}-typeguard-[0-9]*:../../devel/py-typeguard
TOOL_DEPENDS+=	${PYPKGPREFIX}-jinja2-[0-9]*:../../textproc/py-jinja2
TOOL_DEPENDS+=	${PYPKGPREFIX}-yaml-[0-9]*:../../textproc/py-yaml
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_PROGRAM_PATH=${BUILDLINK_DIR}/bin

.include "../../devel/tcb-span/buildlink3.mk"
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rsl/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../devel/tl-expected/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-generate-parameter-library
