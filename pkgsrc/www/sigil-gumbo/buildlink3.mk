# $NetBSD$

BUILDLINK_TREE+=	sigil-gumbo

.if !defined(SIGIL_GUMBO_BUILDLINK3_MK)
SIGIL_GUMBO_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.sigil-gumbo+=	sigil-gumbo>=20250120nb1
BUILDLINK_PKGSRCDIR.sigil-gumbo?=	../../www/sigil-gumbo
BUILDLINK_INCDIRS.sigil-gumbo+=		include/sigil-gumbo

.endif

BUILDLINK_TREE+=	-sigil-gumbo
