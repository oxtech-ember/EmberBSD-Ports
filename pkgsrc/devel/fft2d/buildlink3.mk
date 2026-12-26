# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	fft2d

.if !defined(FFT2D_BUILDLINK3_MK)
FFT2D_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.fft2d+=	fft2d-source>=20061228
BUILDLINK_PKGSRCDIR.fft2d?=	../../devel/fft2d
BUILDLINK_DEPMETHOD.fft2d?=	build
BUILDLINK_CONTENTS_FILTER.fft2d=	${GREP} '^share/fft2d-source/'
.endif

BUILDLINK_TREE+=	-fft2d
