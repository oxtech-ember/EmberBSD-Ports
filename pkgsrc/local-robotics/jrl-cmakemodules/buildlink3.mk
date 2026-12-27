# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	jrl-cmakemodules
.if !defined(JRL_CMAKEMODULES_BUILDLINK3_MK)
JRL_CMAKEMODULES_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.jrl-cmakemodules+=	jrl-cmakemodules>=2.5.0
BUILDLINK_PKGSRCDIR.jrl-cmakemodules?=	../../local-robotics/jrl-cmakemodules
BUILDLINK_CONTENTS_FILTER.jrl-cmakemodules=	${EGREP} '^(include|lib|share)/'
.endif
BUILDLINK_TREE+=	-jrl-cmakemodules
