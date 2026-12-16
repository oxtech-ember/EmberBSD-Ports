# Origin: EmberBSD (AI-assisted). Shared by Meson projects with custom configure scripts.

.if ${OPSYS} == "Darwin"
# Meson install rewrites Mach-O rpaths with otool and install_name_tool.
# The common host profile already provides install_name_tool for libtool.
.if empty(TOOLS_CREATE:Minstall_name_tool)
TOOLS_CREATE+=		install_name_tool
TOOLS_PATH.install_name_tool?=	${EMBERBSD_DARWIN_INSTALL_NAME_TOOL}
.endif
TOOLS_CREATE+=		otool
TOOLS_PATH.otool=	${MACHO_OTOOL}
.endif
