# SPDX-License-Identifier: BSD-2-Clause
get_filename_component(_dawn_prefix "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
foreach(lib IN ITEMS dawn_native dawn_platform dawn_proc)
  if(NOT TARGET dawn::${lib})
    add_library(dawn::${lib} SHARED IMPORTED)
    set_target_properties(dawn::${lib} PROPERTIES
      IMPORTED_LOCATION "${_dawn_prefix}/lib/lib${lib}.so"
      INTERFACE_INCLUDE_DIRECTORIES "${_dawn_prefix}/include")
  endif()
endforeach()
foreach(api IN ITEMS dawn_headers dawncpp_headers)
  if(NOT TARGET dawn::${api})
    add_library(dawn::${api} INTERFACE IMPORTED)
    set_target_properties(dawn::${api} PROPERTIES
      INTERFACE_INCLUDE_DIRECTORIES "${_dawn_prefix}/include")
  endif()
endforeach()
unset(_dawn_prefix)
