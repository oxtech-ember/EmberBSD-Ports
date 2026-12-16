# $NetBSD$

BUILDLINK_TREE+=	aws-lc

.if !defined(AWS_LC_BUILDLINK3_MK)
AWS_LC_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.aws-lc+=	aws-lc>=5.18.0
BUILDLINK_PKGSRCDIR.aws-lc?=	../../security/aws-lc
BUILDLINK_FILES.aws-lc+=	share/rust/aws_lc_bindings.rs

# Require the target installation. Cargo must fail if a library or binding is absent.
MAKE_ENV+=	AWS_LC_SYS_SYSTEM_DIR=${BUILDLINK_DIR:Q}
MAKE_ENV+=	AWS_LC_SYS_USE_SYSTEM=1
MAKE_ENV+=	AWS_LC_SYS_STATIC=0

.endif

BUILDLINK_TREE+=	-aws-lc
