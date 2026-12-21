# SPDX-License-Identifier: BSD-2-Clause

BUILDLINK_TREE+=	libverto

.if !defined(LIBVERTO_BUILDLINK3_MK)
LIBVERTO_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libverto+=	libverto>=0.3.2
BUILDLINK_PKGSRCDIR.libverto?=		../../devel/libverto

.include "../../devel/libevent/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libverto
