# SPDX-License-Identifier: MIT
BUILDLINK_TREE+=	jwt-cpp
.if !defined(JWT_CPP_BUILDLINK3_MK)
JWT_CPP_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.jwt-cpp+=	jwt-cpp>=0.7.3
BUILDLINK_PKGSRCDIR.jwt-cpp?=	../../security/jwt-cpp
.include "../../security/openssl/buildlink3.mk"
.endif
BUILDLINK_TREE+=	-jwt-cpp
