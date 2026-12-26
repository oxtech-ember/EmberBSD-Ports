# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	ml-drift-source

.if !defined(ML_DRIFT_SOURCE_BUILDLINK3_MK)
ML_DRIFT_SOURCE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.ml-drift-source+=	ml-drift-source>=0.0.20261223
BUILDLINK_PKGSRCDIR.ml-drift-source?=	../../devel/ml-drift-source
BUILDLINK_DEPMETHOD.ml-drift-source?=	build
BUILDLINK_CONTENTS_FILTER.ml-drift-source=	${GREP} '^share/ml-drift-source/'
.endif

BUILDLINK_TREE+=	-ml-drift-source
