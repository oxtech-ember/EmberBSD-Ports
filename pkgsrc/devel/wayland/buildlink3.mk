# $NetBSD: buildlink3.mk,v 1.5 2022/08/11 05:08:14 gutteridge Exp $

BUILDLINK_TREE+=	wayland

.if !defined(WAYLAND_BUILDLINK3_MK)
WAYLAND_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.wayland+=	wayland>=1.21.0
BUILDLINK_PKGSRCDIR.wayland?=	../../devel/wayland

.include "../../mk/bsd.fast.prefs.mk"
# The channel splits this package into a runtime and a -devel package.  A
# native build on top of channel packages sets EMBERBSD_SPLIT_SDK=yes.
.if ${OPSYS} == "NetBSD" && \
    (${USE_CROSS_COMPILE:Uno:tl} == "yes" || ${EMBERBSD_SPLIT_SDK:Uno:tl} == "yes")
BUILDLINK_API_DEPENDS.wayland+= wayland>=1.26.0nb2
BUILDLINK_ABI_DEPENDS.wayland+= wayland>=1.26.0nb2
.include "../../devel/wayland-devel/buildlink3.mk"
.endif
.if ${OPSYS} != "Linux"
.  include "../../devel/libepoll-shim/buildlink3.mk"
.endif
.include "../../devel/libffi/buildlink3.mk"
.endif	# WAYLAND_BUILDLINK3_MK

BUILDLINK_TREE+=	-wayland
