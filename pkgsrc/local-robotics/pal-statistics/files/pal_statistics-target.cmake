# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Resolve the ament exports at the consumer prefix.
if(NOT TARGET pal_statistics::pal_statistics)
  add_library(pal_statistics::pal_statistics INTERFACE IMPORTED)
  set_target_properties(pal_statistics::pal_statistics PROPERTIES
    INTERFACE_INCLUDE_DIRECTORIES "${pal_statistics_INCLUDE_DIRS}"
    INTERFACE_LINK_LIBRARIES "${pal_statistics_LIBRARIES}")
endif()
