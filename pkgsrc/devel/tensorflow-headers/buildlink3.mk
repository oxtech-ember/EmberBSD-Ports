# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	tensorflow-headers

.if !defined(TENSORFLOW_HEADERS_BUILDLINK3_MK)
TENSORFLOW_HEADERS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.tensorflow-headers+=	tensorflow-headers-source>=2.22.1
BUILDLINK_PKGSRCDIR.tensorflow-headers?=	../../devel/tensorflow-headers
BUILDLINK_DEPMETHOD.tensorflow-headers?=	build
BUILDLINK_CONTENTS_FILTER.tensorflow-headers=	${GREP} '^share/tensorflow-headers/'
.endif

BUILDLINK_TREE+=	-tensorflow-headers
