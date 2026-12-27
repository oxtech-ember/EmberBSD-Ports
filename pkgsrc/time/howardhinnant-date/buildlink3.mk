BUILDLINK_TREE+= howardhinnant-date

.if !defined(HOWARDHINNANT_DATE_BUILDLINK3_MK)
HOWARDHINNANT_DATE_BUILDLINK3_MK:=

BUILDLINK_DEPMETHOD.howardhinnant-date?=	build
BUILDLINK_FILES.howardhinnant-date+=	share/licenses/howardhinnant-date/*
BUILDLINK_API_DEPENDS.howardhinnant-date+=	howardhinnant-date>=3.0.6
BUILDLINK_PKGSRCDIR.howardhinnant-date?=	../../time/howardhinnant-date

.endif # HOWARDHINNANT_DATE_BUILDLINK3_MK

BUILDLINK_TREE+= -howardhinnant-date
