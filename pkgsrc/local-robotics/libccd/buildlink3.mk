# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	libccd
.if !defined(LIBCCD_BUILDLINK3_MK)
LIBCCD_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.libccd+=	libccd>=2.1
BUILDLINK_PKGSRCDIR.libccd?=	../../local-robotics/libccd
BUILDLINK_CONTENTS_FILTER.libccd=	${EGREP} '^(include|lib|share)/'
.endif
BUILDLINK_TREE+=	-libccd
