# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	libsais

.if !defined(LIBSAIS_BUILDLINK3_MK)
LIBSAIS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libsais+=	libsais>=2.12.3
BUILDLINK_PKGSRCDIR.libsais?=	../../devel/libsais
.endif

BUILDLINK_TREE+=	-libsais
