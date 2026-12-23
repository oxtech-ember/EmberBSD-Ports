# $NetBSD: buildlink3.mk,v 1.33 2026/04/16 06:33:52 wiz Exp $

BUILDLINK_TREE+=	llvm

.if !defined(LLVM_BUILDLINK3_MK)
LLVM_BUILDLINK3_MK:=

.include "../../mk/bsd.fast.prefs.mk"
BUILDLINK_API_DEPENDS.llvm+=	llvm>=23.1.8
BUILDLINK_PKGSRCDIR.llvm?=	../../lang/llvm

# The channel splits this package into a runtime and a -devel package.  A
# native build on top of channel packages sets EMBERBSD_SPLIT_SDK=yes.
.if ${OPSYS} == "NetBSD" && \
    (${USE_CROSS_COMPILE:Uno:tl} == "yes" || ${EMBERBSD_SPLIT_SDK:Uno:tl} == "yes")
BUILDLINK_API_DEPENDS.llvm+= llvm>=23.1.8
BUILDLINK_ABI_DEPENDS.llvm+= llvm>=23.1.8
.include "../../lang/llvm-devel/buildlink3.mk"
.endif

LLVM_CONFIG_PATH?=		${BUILDLINK_PREFIX.llvm}/bin/llvm-config

# LLVM consumers must not install the physical replacement-stage path in
# Mach-O LC_RPATH. Add the logical prefix only when pkgsrc linker flags
# do not already carry it. Explicit CMake RPATH stays authoritative.
.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes" && \
    defined(EMBERBSD_NATIVE_STAGE_ROOT) && defined(EMBERBSD_NATIVE_STAGE_PREFIX) && \
    ${LLVM_USES_SETUP_RPATH:Uno:tl} == "yes"
BUILDLINK_PASSTHRU_RPATHDIRS+= @loader_path/../lib
.if empty(CMAKE_CONFIGURE_ARGS:M-DCMAKE_INSTALL_RPATH=*) && \
    empty(CMAKE_CONFIGURE_ARGS:M-DCMAKE_INSTALL_RPATH\:*=*) && \
    empty(CMAKE_CONFIGURE_ARGS.Darwin:M-DCMAKE_INSTALL_RPATH=*) && \
    empty(CMAKE_CONFIGURE_ARGS.Darwin:M-DCMAKE_INSTALL_RPATH\:*=*)
_LLVM_STAGE_LOGICAL_RPATH= ${LDFLAGS:M${COMPILER_RPATH_FLAG}${PREFIX}/lib}
LLVM_NATIVE_STAGE_INSTALL_RPATH?= @loader_path/../lib${empty(_LLVM_STAGE_LOGICAL_RPATH):?;${PREFIX}/lib:}
CMAKE_CONFIGURE_ARGS+= -DCMAKE_INSTALL_RPATH:STRING=${LLVM_NATIVE_STAGE_INSTALL_RPATH:Q}
.endif
.if empty(CMAKE_CONFIGURE_ARGS:M-DCMAKE_BUILD_WITH_INSTALL_RPATH=*) && \
    empty(CMAKE_CONFIGURE_ARGS:M-DCMAKE_BUILD_WITH_INSTALL_RPATH\:*=*) && \
    empty(CMAKE_CONFIGURE_ARGS.Darwin:M-DCMAKE_BUILD_WITH_INSTALL_RPATH=*) && \
    empty(CMAKE_CONFIGURE_ARGS.Darwin:M-DCMAKE_BUILD_WITH_INSTALL_RPATH\:*=*)
CMAKE_CONFIGURE_ARGS+= -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON
.endif
.endif

BUILDLINK_FILES.llvm+=		bin/FileCheck
BUILDLINK_FILES.llvm+=		bin/UnicodeNameMappingGenerator
BUILDLINK_FILES.llvm+=		bin/bugpoint
BUILDLINK_FILES.llvm+=		bin/clang-offload-packager
BUILDLINK_FILES.llvm+=		bin/count
BUILDLINK_FILES.llvm+=		bin/dsymutil
BUILDLINK_FILES.llvm+=		bin/llc
BUILDLINK_FILES.llvm+=		bin/lli
BUILDLINK_FILES.llvm+=		bin/lli-child-target
BUILDLINK_FILES.llvm+=		bin/llvm-PerfectShuffle
BUILDLINK_FILES.llvm+=		bin/llvm-addr2line
BUILDLINK_FILES.llvm+=		bin/llvm-ar
BUILDLINK_FILES.llvm+=		bin/llvm-as
BUILDLINK_FILES.llvm+=		bin/llvm-bcanalyzer
BUILDLINK_FILES.llvm+=		bin/llvm-bitcode-strip
BUILDLINK_FILES.llvm+=		bin/llvm-c-test
BUILDLINK_FILES.llvm+=		bin/llvm-cat
BUILDLINK_FILES.llvm+=		bin/llvm-cfi-verify
BUILDLINK_FILES.llvm+=		bin/llvm-cgdata
BUILDLINK_FILES.llvm+=		bin/llvm-config
BUILDLINK_FILES.llvm+=		bin/llvm-cov
BUILDLINK_FILES.llvm+=		bin/llvm-ctxprof-util
BUILDLINK_FILES.llvm+=		bin/llvm-cvtres
BUILDLINK_FILES.llvm+=		bin/llvm-cxxdump
BUILDLINK_FILES.llvm+=		bin/llvm-cxxfilt
BUILDLINK_FILES.llvm+=		bin/llvm-cxxmap
BUILDLINK_FILES.llvm+=		bin/llvm-debuginfo-analyzer
BUILDLINK_FILES.llvm+=		bin/llvm-debuginfod
BUILDLINK_FILES.llvm+=		bin/llvm-debuginfod-find
BUILDLINK_FILES.llvm+=		bin/llvm-diff
BUILDLINK_FILES.llvm+=		bin/llvm-dis
BUILDLINK_FILES.llvm+=		bin/llvm-dlltool
BUILDLINK_FILES.llvm+=		bin/llvm-dwarfdump
BUILDLINK_FILES.llvm+=		bin/llvm-dwarfutil
BUILDLINK_FILES.llvm+=		bin/llvm-dwp
BUILDLINK_FILES.llvm+=		bin/llvm-exegesis
BUILDLINK_FILES.llvm+=		bin/llvm-extract
BUILDLINK_FILES.llvm+=		bin/llvm-gsymutil
BUILDLINK_FILES.llvm+=		bin/llvm-ifs
BUILDLINK_FILES.llvm+=		bin/llvm-install-name-tool
BUILDLINK_FILES.llvm+=		bin/llvm-jitlink
BUILDLINK_FILES.llvm+=		bin/llvm-jitlink-executor
BUILDLINK_FILES.llvm+=		bin/llvm-lib
BUILDLINK_FILES.llvm+=		bin/llvm-libtool-darwin
BUILDLINK_FILES.llvm+=		bin/llvm-link
BUILDLINK_FILES.llvm+=		bin/llvm-lipo
BUILDLINK_FILES.llvm+=		bin/llvm-lto
BUILDLINK_FILES.llvm+=		bin/llvm-lto2
BUILDLINK_FILES.llvm+=		bin/llvm-mc
BUILDLINK_FILES.llvm+=		bin/llvm-mca
BUILDLINK_FILES.llvm+=		bin/llvm-ml
BUILDLINK_FILES.llvm+=		bin/llvm-modextract
BUILDLINK_FILES.llvm+=		bin/llvm-mt
BUILDLINK_FILES.llvm+=		bin/llvm-nm
BUILDLINK_FILES.llvm+=		bin/llvm-objcopy
BUILDLINK_FILES.llvm+=		bin/llvm-objdump
BUILDLINK_FILES.llvm+=		bin/llvm-opt-report
BUILDLINK_FILES.llvm+=		bin/llvm-otool
BUILDLINK_FILES.llvm+=		bin/llvm-pdbutil
BUILDLINK_FILES.llvm+=		bin/llvm-profdata
BUILDLINK_FILES.llvm+=		bin/llvm-profgen
BUILDLINK_FILES.llvm+=		bin/llvm-ranlib
BUILDLINK_FILES.llvm+=		bin/llvm-rc
BUILDLINK_FILES.llvm+=		bin/llvm-readelf
BUILDLINK_FILES.llvm+=		bin/llvm-readobj
BUILDLINK_FILES.llvm+=		bin/llvm-readtapi
BUILDLINK_FILES.llvm+=		bin/llvm-reduce
BUILDLINK_FILES.llvm+=		bin/llvm-remarkutil
BUILDLINK_FILES.llvm+=		bin/llvm-rtdyld
BUILDLINK_FILES.llvm+=		bin/llvm-sim
BUILDLINK_FILES.llvm+=		bin/llvm-size
BUILDLINK_FILES.llvm+=		bin/llvm-split
BUILDLINK_FILES.llvm+=		bin/llvm-stress
BUILDLINK_FILES.llvm+=		bin/llvm-strings
BUILDLINK_FILES.llvm+=		bin/llvm-strip
BUILDLINK_FILES.llvm+=		bin/llvm-symbolizer
BUILDLINK_FILES.llvm+=		bin/llvm-tblgen
BUILDLINK_FILES.llvm+=		bin/llvm-tli-checker
BUILDLINK_FILES.llvm+=		bin/llvm-undname
BUILDLINK_FILES.llvm+=		bin/llvm-windres
BUILDLINK_FILES.llvm+=		bin/llvm-xray
BUILDLINK_FILES.llvm+=		bin/not
BUILDLINK_FILES.llvm+=		bin/obj2yaml
BUILDLINK_FILES.llvm+=		bin/opt
BUILDLINK_FILES.llvm+=		bin/reduce-chunk-list
BUILDLINK_FILES.llvm+=		bin/sancov
BUILDLINK_FILES.llvm+=		bin/sanstats
BUILDLINK_FILES.llvm+=		bin/split-file
BUILDLINK_FILES.llvm+=		bin/verify-uselistorder
BUILDLINK_FILES.llvm+=		bin/yaml-bench
BUILDLINK_FILES.llvm+=		bin/yaml2obj

pkgbase := llvm
.include "../../mk/pkg-build-options.mk"
.if ${PKG_BUILD_OPTIONS.llvm:Mterminfo}
.include "../../mk/terminfo.buildlink3.mk"
.endif

.if ${PKG_BUILD_OPTIONS.llvm:Mz3}
.include "../../math/z3/buildlink3.mk"
.endif

.include "../../archivers/zstd/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.endif	# LLVM_BUILDLINK3_MK

BUILDLINK_TREE+=	-llvm
