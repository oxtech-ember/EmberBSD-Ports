# $NetBSD: buildlink3.mk,v 1.1 2017/11/22 19:30:48 minskim Exp $

BUILDLINK_TREE+=	flatbuffers

.if !defined(FLATBUFFERS_BUILDLINK3_MK)
FLATBUFFERS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.flatbuffers+=	flatbuffers>=1.8.0
BUILDLINK_ABI_DEPENDS.flatbuffers+=	flatbuffers>=26.12.11
BUILDLINK_PKGSRCDIR.flatbuffers?=	../../devel/flatbuffers

# The exported CMake targets check this path even for cross builds.
# Use host-flatc.mk for the generator that runs during the build.
BUILDLINK_FILES.flatbuffers+=	bin/flatc
.endif	# FLATBUFFERS_BUILDLINK3_MK

BUILDLINK_TREE+=	-flatbuffers
