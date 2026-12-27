# SPDX-License-Identifier: MIT
BUILDLINK_TREE+=	suitesparse-ccolamd
.if !defined(SUITESPARSE_CCOLAMD_BUILDLINK3_MK)
SUITESPARSE_CCOLAMD_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.suitesparse-ccolamd+=	suitesparse-ccolamd>=7.14.1
BUILDLINK_PKGSRCDIR.suitesparse-ccolamd?=	../../math/suitesparse-ccolamd
.endif
BUILDLINK_TREE+=	-suitesparse-ccolamd
