# SPDX-License-Identifier: BSD-2-Clause
# Resolve each build-host generator in the package that installed this file.
foreach(tool IN ITEMS comp_err comp_sql factorial uca-dump)
  add_executable(${tool} IMPORTED GLOBAL)
  set_target_properties(${tool} PROPERTIES IMPORTED_LOCATION "${CMAKE_CURRENT_LIST_DIR}/${tool}")
endforeach()
