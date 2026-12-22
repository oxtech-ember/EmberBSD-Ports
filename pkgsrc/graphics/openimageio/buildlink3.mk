# $NetBSD: buildlink3.mk,v 1.87 2026/09/02 11:12:22 adam Exp $

BUILDLINK_TREE+=	openimageio

.if !defined(OPENIMAGEIO_BUILDLINK3_MK)
OPENIMAGEIO_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.openimageio+=	openimageio>=3.2.3.0
BUILDLINK_ABI_DEPENDS.openimageio+=	openimageio>=3.2.3.0
BUILDLINK_PKGSRCDIR.openimageio?=	../../graphics/openimageio
JPEG_ACCEPTED=	libjpeg-turbo

# these are targets in the cmake config files
BUILDLINK_FILES.openimageio+=		bin/iconvert
BUILDLINK_FILES.openimageio+=		bin/idiff
BUILDLINK_FILES.openimageio+=		bin/igrep
BUILDLINK_FILES.openimageio+=		bin/iinfo
BUILDLINK_FILES.openimageio+=		bin/maketx
BUILDLINK_FILES.openimageio+=		bin/oiiotool
BUILDLINK_FILES.openimageio+=		bin/testtex

.include "../../devel/robin-map/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../devel/libdeflate/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../graphics/opencolorio/buildlink3.mk"
.include "../../graphics/openexr/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/giflib/buildlink3.mk"
.include "../../graphics/libjxl/buildlink3.mk"
.include "../../graphics/libraw/buildlink3.mk"
.include "../../graphics/libwebp/buildlink3.mk"
.include "../../graphics/openjpeg/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../graphics/tiff/buildlink3.mk"
.include "../../multimedia/ffmpeg9/buildlink3.mk"
.include "../../parallel/threadingbuildingblocks/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../textproc/pugixml/buildlink3.mk"
.endif	# OPENIMAGEIO_BUILDLINK3_MK

BUILDLINK_TREE+=	-openimageio
