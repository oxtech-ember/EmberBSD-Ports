cmake_minimum_required(VERSION 3.12)
project(iso14229 VERSION 0.11.0 LANGUAGES C)

include(GNUInstallDirs)
include(CMakePackageConfigHelpers)
find_package(isotp CONFIG REQUIRED)

add_library(iso14229 STATIC iso14229.c)
target_compile_features(iso14229 PUBLIC c_std_11)
target_compile_definitions(iso14229 PUBLIC
    UDS_SYS=UDS_SYS_UNIX
    UDS_AUTOSELECT_TP=0
    UDS_TP_ISOTP_C)
target_include_directories(iso14229 PUBLIC
    $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>
    $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>)
target_link_libraries(iso14229 PUBLIC isotp::isotp)

install(TARGETS iso14229 EXPORT iso14229Targets
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
install(FILES iso14229.h DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/iso14229)
install(EXPORT iso14229Targets FILE iso14229Targets.cmake NAMESPACE iso14229::
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/iso14229)
write_basic_package_version_file(
    "${CMAKE_CURRENT_BINARY_DIR}/iso14229ConfigVersion.cmake"
    VERSION ${PROJECT_VERSION} COMPATIBILITY SameMajorVersion)
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/iso14229Config.cmake"
    "include(CMakeFindDependencyMacro)\nfind_dependency(isotp CONFIG REQUIRED)\ninclude(\"\${CMAKE_CURRENT_LIST_DIR}/iso14229Targets.cmake\")\n")
install(FILES
    "${CMAKE_CURRENT_BINARY_DIR}/iso14229Config.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/iso14229ConfigVersion.cmake"
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/iso14229)
