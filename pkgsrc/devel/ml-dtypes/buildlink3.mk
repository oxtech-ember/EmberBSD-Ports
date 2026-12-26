# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ml-dtypes

.if !defined(ML_DTYPES_BUILDLINK3_MK)
ML_DTYPES_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ml-dtypes+=	ml-dtypes-source>=0.7.0
BUILDLINK_PKGSRCDIR.ml-dtypes?=	../../devel/ml-dtypes
BUILDLINK_DEPMETHOD.ml-dtypes?=	build
BUILDLINK_CONTENTS_FILTER.ml-dtypes=	${GREP} '^share/ml-dtypes-source/'
.endif

BUILDLINK_TREE+=	-ml-dtypes
