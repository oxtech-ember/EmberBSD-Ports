get_filename_component(_OndselSolver_PREFIX "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
if(NOT TARGET OndselSolver)
  add_library(OndselSolver SHARED IMPORTED)
  set_target_properties(OndselSolver PROPERTIES
    IMPORTED_LOCATION "${_OndselSolver_PREFIX}/lib/libOndselSolver.so"
    INTERFACE_INCLUDE_DIRECTORIES "${_OndselSolver_PREFIX}/include")
endif()
set(OndselSolver_INCLUDE_DIRS "${_OndselSolver_PREFIX}/include")
set(OndselSolver_LIBRARIES OndselSolver)
include_directories("${_OndselSolver_PREFIX}/include")
list(APPEND CMAKE_REQUIRED_INCLUDES "${_OndselSolver_PREFIX}/include")
set(OndselSolver_FOUND TRUE)
set(OndselSolver_VERSION 1.0.1)
