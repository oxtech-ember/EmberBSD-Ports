BUILDLINK_TREE+=	safeint

.if !defined(SAFEINT_BUILDLINK3_MK)
SAFEINT_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.safeint+=	safeint>=3.0.30
BUILDLINK_PKGSRCDIR.safeint?=	../../devel/safeint
BUILDLINK_DEPMETHOD.safeint?=	build
.endif

BUILDLINK_TREE+=	-safeint
