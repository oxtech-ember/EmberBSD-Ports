# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	octomap
.if !defined(OCTOMAP_BUILDLINK3_MK)
OCTOMAP_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.octomap+=	octomap>=1.10.1
BUILDLINK_PKGSRCDIR.octomap?=	../../local-robotics/octomap
BUILDLINK_CONTENTS_FILTER.octomap=	${EGREP} '^(include|lib|share)/'
.endif
BUILDLINK_TREE+=	-octomap
