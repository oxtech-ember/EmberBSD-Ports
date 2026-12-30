# Shared host qmake6 setup for Qt6 consumers in cross builds.
# Include after ../../x11/qt6-qtbase/buildlink3.mk.

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD"
QT6_QMAKE_TARGET_PREFIX=	${PREFIX}/qt6
QT6_QMAKE_TARGET_SYSROOT=	${EMBERBSD_CROSS_SYSROOT}
QT6_QMAKE_TARGET_DATA=	${QT6_QMAKE_TARGET_SYSROOT}${QT6_QMAKE_TARGET_PREFIX}
QT6_QMAKE=		${WRKDIR}/qt6-qmake
QT6_QMAKE_ARGS=	-qtconf ${WRKDIR}/qt6-qmake.conf \
			-spec ${QT6_QMAKE_TARGET_DATA}/mkspecs/netbsd-g++
QT6_QMAKE_MOC=	${QT_HOST_PATH}/libexec/moc
QT6_QMAKE_RCC=	${QT_HOST_PATH}/libexec/rcc
QT6_QMAKE_UIC=	${QT_HOST_PATH}/libexec/uic
QT6_QMAKE_TOOL_ARGS=	-early QMAKE_CC=${CC:Q} QMAKE_CXX=${CXX:Q} \
			QMAKE_LINK=${CXX:Q} QMAKE_LINK_SHLIB=${CXX:Q} \
			QMAKE_LINK_C=${CC:Q} QMAKE_LINK_C_SHLIB=${CC:Q} \
			-after QMAKE_MOC=${QT6_QMAKE_MOC} \
			QMAKE_RCC=${QT6_QMAKE_RCC} QMAKE_UIC=${QT6_QMAKE_UIC}

# HostData supplies the target mkspecs and module metadata to native qmake.
# The NetBSD spec expands the shared link command before reading the project.
# Clear it so qmake uses $(LINK) even in recursive makefiles.

pre-configure: qt6-qmake-write-conf
.PHONY: qt6-qmake-write-conf
qt6-qmake-write-conf:
	${MKDIR} ${WRKDIR}
	${PRINTF} '%s\n' \
		'[Paths]' \
		'Prefix=${QT6_QMAKE_TARGET_PREFIX}' \
		'Headers=${QT6_QMAKE_TARGET_PREFIX}/include' \
		'Libraries=${QT6_QMAKE_TARGET_PREFIX}/lib' \
		'LibraryExecutables=${QT6_QMAKE_TARGET_PREFIX}/libexec' \
		'Binaries=${QT6_QMAKE_TARGET_PREFIX}/bin' \
		'Plugins=${QT6_QMAKE_TARGET_PREFIX}/plugins' \
		'QmlImports=${QT6_QMAKE_TARGET_PREFIX}/qml' \
		'Data=${QT6_QMAKE_TARGET_PREFIX}' \
		'ArchData=${QT6_QMAKE_TARGET_PREFIX}' \
		'HostPrefix=${QT_HOST_PATH}' \
		'HostData=${QT6_QMAKE_TARGET_DATA}' \
		'HostBinaries=${QT_HOST_PATH}/bin' \
		'HostLibraries=${QT_HOST_PATH}/lib' \
		'HostLibraryExecutables=${QT_HOST_PATH}/libexec' \
		'Sysroot=${QT6_QMAKE_TARGET_SYSROOT}' \
		'SysrootifyPrefix=true' \
		'TargetSpec=netbsd-g++' \
		'HostSpec=netbsd-g++' \
		> ${WRKDIR}/qt6-qmake.conf
	${PRINTF} '%s\n' '#!${SH}' \
		'case "$$1" in -query|-v|-version) exec ${QT_HOST_PATH}/bin/qmake6 -qtconf ${WRKDIR}/qt6-qmake.conf "$$@" ;; esac' \
		'exec ${QT_HOST_PATH}/bin/qmake6 ${QT6_QMAKE_ARGS} "$$@" ${QT6_QMAKE_TOOL_ARGS} QMAKE_QMAKE=${QT6_QMAKE} QMAKE_LINK_SHLIB_CMD=' \
		> ${QT6_QMAKE}
	${CHMOD} +x ${QT6_QMAKE}
.else
QT6_QMAKE=	${QTDIR}/bin/qmake6
.endif
