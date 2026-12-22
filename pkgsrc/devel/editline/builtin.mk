# $NetBSD: builtin.mk,v 1.13 2025/04/30 21:09:49 tnn Exp $
# Origin: EmberBSD; AI-assisted qualified base provider selection.

_EDITLINE_RECIPE_DIR:= ${.PARSEDIR}
BUILTIN_PKG:= editline
PREFER.editline?= native
BUILTIN_FIND_LIBS:= edit
BUILTIN_FIND_HEADERS_VAR:= H_EDITLINE H_HISTEDIT
BUILTIN_FIND_HEADERS.H_EDITLINE= editline/readline.h readline/readline.h
BUILTIN_FIND_HEADERS.H_HISTEDIT= histedit.h
BUILTIN_FIND_FILES_VAR:= F_EDITLINE_DISTINFO F_EDITLINE_LIBRARY
BUILTIN_FIND_FILES.F_EDITLINE_DISTINFO= /usr/share/emberbsd/ports/editline.distinfo
BUILTIN_FIND_FILES.F_EDITLINE_LIBRARY= /usr/lib${LIBABISUFFIX}/libedit.so /usr/lib${LIBABISUFFIX}/libedit.a

.include "../../mk/buildlink3/bsd.builtin.mk"

# Markers of earlier recipes whose base libedit has the same ABI. Each name is
# the SHA256 of the marker; files/base-markers holds its exact bytes. A marker
# that is not here and is not the current distinfo is still refused. Remove all
# entries when DISTNAME changes.
#
# bb67689c: the recipe before EmberBSD-Ports 473df77b6, as in every base built
#   before that commit (for example OS a39a5d8b and 2c3f530f2, up to 11.1, and
#   earlier 11.99 build hosts). 473df77b6 only adds EL_MATCH_HIDDEN_FILES and
#   FN_MATCH_HIDDEN_FILES for the base sh(1). SONAME and exported symbols are
#   equal; histedit.h only gains a definition. Remove when no package build
#   uses a base from before 11.2, on the target or on the build host.
#
# 7f0ef62d: e4c97aba0 corrected only the line counts in patch-configure.ac.
# Both patches produce identical configure.ac. AArch64 base headers, SONAME
# and exported symbols match. Remove when all build bases use the fix.
_EDITLINE_COMPATIBLE_MARKERS= \
	7f0ef62d42ce252b5f6f40175e09ab16fc8683e90a3d93df7a800f162f95ad1c \
	bb67689c5cd3714ce1e01581fe4485aa3904892831f246558cf96e6df8f6d457

# The generic readline detector can set IS_BUILTIN.editline before this file.
# Always check the source identity. Never accept that detector's version guess.
_EDITLINE_QUALIFIED= no
.if ${F_EDITLINE_DISTINFO:U} != "__nonexistent__" && \
    ${H_EDITLINE:U} != "__nonexistent__" && \
    ${H_HISTEDIT:U} != "__nonexistent__" && \
    !empty(H_EDITLINE:M/usr/include/*) && ${H_HISTEDIT:U} == "/usr/include/histedit.h" && \
    ${F_EDITLINE_LIBRARY:U} != "__nonexistent__" && \
    ${BUILTIN_LIB_FOUND.edit:U:tl} == "yes"
_EDITLINE_QUALIFIED!= found=no; for known in ${_EDITLINE_RECIPE_DIR:Q}/distinfo ${_EDITLINE_COMPATIBLE_MARKERS:@m@${_EDITLINE_RECIPE_DIR:Q}/files/base-markers/$m@}; do if cmp -s ${TOOLS_CROSS_DESTDIR:Q}${F_EDITLINE_DISTINFO:Q} "$$known"; then found=yes; fi; done; echo $$found
.endif
IS_BUILTIN.editline= ${_EDITLINE_QUALIFIED}

.if ${IS_BUILTIN.editline} == "yes"
# Makefile is the only version authority. Do not use the consumer's DISTNAME.
BUILTIN_VERSION.editline!= ${AWK} '/^DISTNAME[ \t]*=/ { sub(/^[^=]*=[ \t]*/, ""); sub(/^libedit-/, ""); split($$0, v, "-"); print v[2] "." v[1] }' ${_EDITLINE_RECIPE_DIR:Q}/Makefile
BUILTIN_PKG.editline= editline-${BUILTIN_VERSION.editline}
.else
.undef BUILTIN_PKG.editline
.undef BUILTIN_VERSION.editline
.endif


_EDITLINE_API_OK= ${IS_BUILTIN.editline}
.if ${IS_BUILTIN.editline} == "yes"
.  for _dep_ in ${BUILDLINK_API_DEPENDS.editline}
.    if ${_EDITLINE_API_OK:tl} == "yes"
_EDITLINE_API_OK!= if ${PKG_ADMIN} pmatch ${_dep_:Q} ${BUILTIN_PKG.editline:Q}; then echo yes; else echo no; fi
.    endif
.  endfor
.endif
.if !defined(USE_BUILTIN.editline)
.  if ${PREFER.editline} == "pkgsrc"
USE_BUILTIN.editline= no
.  else
USE_BUILTIN.editline= ${_EDITLINE_API_OK}
.  endif
.endif
.if ${USE_BUILTIN.editline:tl} == "yes" && ${_EDITLINE_API_OK:tl} != "yes"
PKG_FAIL_REASON+= "The selected base libedit does not satisfy the requested API dependency."
.endif

# A marked target, exported tree, or EmberBSD profile must use the base library.
# Other systems retain the portable package fallback.
.if (${OPSYS:U} == "NetBSD" && (${EMBERBSD_PORTS:Uno:tl} == "yes" || \
    exists(${_EDITLINE_RECIPE_DIR}/../../EMBERBSD-PKGSRC-REVISION))) || \
    ${F_EDITLINE_DISTINFO:U} != "__nonexistent__"
.  if ${IS_BUILTIN.editline} != "yes"
PKG_FAIL_REASON+= "Rebuild EmberBSD base libedit from the current Ports recipe before building consumers."
.  elif ${USE_BUILTIN.editline:tl} != "yes"
PKG_FAIL_REASON+= "Use the qualified EmberBSD base libedit; a second package provider is not supported."
.  endif
.endif
.if ${USE_BUILTIN.editline:tl} == "yes" && ${IS_BUILTIN.editline} != "yes"
PKG_FAIL_REASON+= "USE_BUILTIN.editline requires a matching EmberBSD source marker and base headers/library."
.endif
MAKEVARS+= IS_BUILTIN.editline USE_BUILTIN.editline BUILTIN_PKG.editline BUILTIN_VERSION.editline

CHECK_BUILTIN.editline?=	no
.if ${CHECK_BUILTIN.editline:tl} == no

.  if !empty(_PKG_USE_READLINE:U:M[yY][eE][sS])
.    if ${USE_BUILTIN.editline:tl} == yes
_EDITLINE_TERMCAP_LIB= ${BUILTIN_LIBNAME.termcap}
.    else
_EDITLINE_TERMCAP_LIB= ${BUILDLINK_LIBNAME.ncurses}
.    endif
BUILDLINK_TRANSFORM+=	l:history:edit:${_EDITLINE_TERMCAP_LIB}
BUILDLINK_TRANSFORM+=	l:readline:edit:${_EDITLINE_TERMCAP_LIB}
.  endif

.  if ${USE_BUILTIN.editline:tl} == yes
BUILDLINK_TARGETS+=	ensure-libedit-pc
.PHONY: ensure-libedit-pc
ensure-libedit-pc:
	${RUN}								\
	dst="${BUILDLINK_DIR}/lib/pkgconfig/libedit.pc";			\
	src="${TOOLS_CROSS_DESTDIR}${BUILDLINK_PREFIX.editline}/lib${LIBABISUFFIX}/pkgconfig/libedit.pc"; \
	if [ ! -f "$${dst}" ]; then					\
		${MKDIR} "${BUILDLINK_DIR}/lib/pkgconfig";		\
		if [ -f "$${src}" ]; then					\
			${ECHO_BUILDLINK_MSG} "Symlinking $${src}";	\
			${LN} -sf "$${src}" "$${dst}";			\
		else							\
			${ECHO_BUILDLINK_MSG} "Creating $${dst}";	\
			{						\
			${ECHO} "prefix=${BUILDLINK_PREFIX.editline}";	\
			${ECHO} "exec_prefix=\$${prefix}";		\
			${ECHO} "libdir=\$${exec_prefix}/lib";		\
			${ECHO} "includedir=\$${prefix}/include";	\
			${ECHO} "";					\
			${ECHO} "Name: libedit";			\
			${ECHO} "Description: command line editor library providing generic line editing, history, and tokenization functions.";	\
			${ECHO} "Version: ${BUILTIN_VERSION.editline}";				\
			${ECHO} "Libs: ${COMPILER_RPATH_FLAG}\$${libdir} -L\$${libdir} -ledit";	\
			${ECHO} "Libs.private: -ltermcap";		\
			${ECHO} "Cflags: -I\$${includedir} -I\$${includedir}/readline";		\
			} > "$${dst}";					\
		fi;							\
	fi

.    if !empty(H_EDITLINE:M*/editline/readline.h)
BUILDLINK_TARGETS+=	buildlink-readline-readline-h
BUILDLINK_TARGETS+=	buildlink-readline-history-h
.    endif

.    if !target(buildlink-readline-readline-h)
.PHONY: buildlink-readline-readline-h
buildlink-readline-readline-h:
	${RUN}								\
	src=${TOOLS_CROSS_DESTDIR:Q}${H_EDITLINE:Q};						\
	dest="${BUILDLINK_DIR}/include/readline/readline.h";		\
	if ${TEST} ! -f "$$dest" -a -f "$$src"; then			\
		fname=`${BASENAME} "$$src"`;				\
		${ECHO_BUILDLINK_MSG} "Linking $$fname -> readline.h.";	\
		${MKDIR} "`${DIRNAME} "$$dest"`";				\
		${LN} -s "$$src" "$$dest";				\
	fi
.    endif

.    if !target(buildlink-readline-history-h)
.PHONY: buildlink-readline-history-h
buildlink-readline-history-h:
	${RUN}								\
	src=${TOOLS_CROSS_DESTDIR:Q}${H_EDITLINE:Q};						\
	dest="${BUILDLINK_DIR}/include/readline/history.h";		\
	if ${TEST} ! -f "$$dest" -a -f "$$src"; then			\
		fname=`${BASENAME} "$$src"`;				\
		${ECHO_BUILDLINK_MSG} "Linking $$fname -> history.h.";	\
		${MKDIR} "`${DIRNAME} "$$dest"`";				\
		${LN} -s "$$src" "$$dest";				\
	fi
.    endif
.  endif
.endif	# CHECK_BUILTIN.editline
