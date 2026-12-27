# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	urdfdom_headers
.if !defined(URDFDOM_HEADERS_BUILDLINK3_MK)
URDFDOM_HEADERS_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.urdfdom_headers+=	urdfdom_headers>=3.0.1
BUILDLINK_ABI_DEPENDS.urdfdom_headers+=	urdfdom_headers>=3.0.1
BUILDLINK_PKGSRCDIR.urdfdom_headers?=	../../local-robotics/urdfdom_headers
USE_CXX_FEATURES+=	c++14
.endif
BUILDLINK_TREE+=	-urdfdom_headers
