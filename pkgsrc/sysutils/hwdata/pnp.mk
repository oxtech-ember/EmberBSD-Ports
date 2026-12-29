# SPDX-License-Identifier: BSD-2-Clause
# Both Meson generators embed the host's PNP table in their target library.
.include "../../sysutils/hwdata/version.mk"
TOOL_DEPENDS+=	hwdata>=${HWDATA_VERSION}:../../sysutils/hwdata
EMBERBSD_NATIVE_GRAPHICS_PC= hwdata:${HWDATA_VERSION}
.include "../../sysutils/hwdata/native-meson.mk"
