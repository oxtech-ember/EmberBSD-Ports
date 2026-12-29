# SPDX-License-Identifier: BSD-2-Clause
# Meson invokes the host compiler and resolves package vapis in the target tree.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
TOOL_DEPENDS+=	vala-[0-9]*:../../lang/vala
MESON_BINARIES+=	vala
MESON_BINARY.vala=	${TOOLBASE}/bin/valac
MESON_ARGS+=	-Dvala_args=--vapidir=${CROSS_DESTDIR}${PREFIX}/share/vala/vapi
.else
.include "../../lang/vala/buildlink3.mk"
.endif
