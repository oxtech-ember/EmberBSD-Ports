# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Include before bsd.prefs.mk. Select the driver's libsqlite3 build tag in Go.
USE_LANGUAGES+=	c
# Go's external linker requests -no-pie on NetBSD. Do not append -pie.
MKPIE_SUPPORTED=	no
MAKE_ENV+=	CGO_ENABLED=1
MAKE_ENV+=	CGO_CFLAGS="-I${BUILDLINK_DIR}/include"
MAKE_ENV+=	CGO_LDFLAGS="-L${BUILDLINK_DIR}/lib -Wl,-rpath,${LOCALBASE}/lib -lsqlite3"

.include "../../databases/sqlite3/buildlink3.mk"
