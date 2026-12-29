# $NetBSD$

BUILDLINK_TREE+=	liquid-dsp

.if !defined(LIQUID_DSP_BUILDLINK3_MK)
LIQUID_DSP_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.liquid-dsp+=	liquid-dsp>=1.8.4
BUILDLINK_PKGSRCDIR.liquid-dsp?=	../../ham/liquid-dsp

.include "../../math/fftw/buildlink3.mk"
.endif	# LIQUID_DSP_BUILDLINK3_MK

BUILDLINK_TREE+=	-liquid-dsp
