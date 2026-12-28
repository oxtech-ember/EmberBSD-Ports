# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	mosquitto

.if !defined(MOSQUITTO_BUILDLINK3_MK)
MOSQUITTO_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.mosquitto+=	mosquitto>=2.1.4
BUILDLINK_PKGSRCDIR.mosquitto?=	../../net/mosquitto
.include "../../textproc/cJSON/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-mosquitto
