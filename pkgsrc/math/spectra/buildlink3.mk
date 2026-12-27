# SPDX-License-Identifier: MIT
BUILDLINK_TREE+=	spectra
.if !defined(SPECTRA_BUILDLINK3_MK)
SPECTRA_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.spectra+=	spectra>=1.2.0
BUILDLINK_PKGSRCDIR.spectra?=	../../math/spectra
.include "../../math/eigen3/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-spectra
