# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Minimal native pkgsrc consumer; the dependency declaration belongs to Electron.
DISTNAME= electron-host-buildlink-0
CATEGORIES= devel
DISTFILES= # none
COMMENT= Electron build-host dependency selection
LICENSE= mit
NO_BUILD= yes
NO_CONFIGURE= yes
NO_INSTALL= yes
USE_LANGUAGES= c c++

# The native context links this Makefile to the selected Electron recipe.
# Read the declaration from that same owner, even in a separate pkgsrc view.
_ELECTRON_CONSUMER:= ${.CURDIR}/Makefile
.include "${_ELECTRON_CONSUMER:tA:H:H:H}/host-dependencies.mk"
.include "../../mk/bsd.pkg.mk"
