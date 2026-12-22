BUILDLINK_TREE+=	token

.if !defined(TOKEN_BUILDLINK3_MK)
TOKEN_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.token+=	token>=24.09
BUILDLINK_PKGSRCDIR.token?=	../../devel/token
# The CMake export validates all imported files at load time.
BUILDLINK_FILES.token+=	bin/tokenize
.include "../../textproc/nlohmann-json/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-token
