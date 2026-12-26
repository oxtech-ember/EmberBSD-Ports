# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Include this file when the build generates FlatBuffers headers.
.if !defined(FLATBUFFERS_HOST_FLATC_MK)
FLATBUFFERS_HOST_FLATC_MK:=

.include "../../mk/bsd.prefs.mk"

TOOL_DEPENDS+=	flatbuffers>=26.12.11:../../devel/flatbuffers
FLATC_FOR_BUILD=	${EMBERBSD_HOST_PREFIX:U${TOOLBASE}}/bin/flatc

.endif
