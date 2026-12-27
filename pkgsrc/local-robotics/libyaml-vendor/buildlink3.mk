# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	libyaml-vendor

.if !defined(LIBYAML_VENDOR_BUILDLINK3_MK)
LIBYAML_VENDOR_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.libyaml-vendor+=	libyaml-vendor-[0-9]*
BUILDLINK_PKGSRCDIR.libyaml-vendor?=	../../local-robotics/libyaml-vendor
BUILDLINK_CONTENTS_FILTER.libyaml-vendor=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../textproc/libyaml/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-libyaml-vendor
