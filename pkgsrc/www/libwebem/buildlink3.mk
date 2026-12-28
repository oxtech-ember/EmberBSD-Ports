# SPDX-License-Identifier: MIT
BUILDLINK_TREE+=	libwebem
.if !defined(LIBWEBEM_BUILDLINK3_MK)
LIBWEBEM_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.libwebem+=	libwebem>=1.34.0
BUILDLINK_PKGSRCDIR.libwebem?=	../../www/libwebem
.include "../../archivers/minizip-ng/buildlink3.mk"
.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../security/jwt-cpp/buildlink3.mk"
.include "../../security/openssl/buildlink3.mk"
.include "../../textproc/jsoncpp/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-libwebem
