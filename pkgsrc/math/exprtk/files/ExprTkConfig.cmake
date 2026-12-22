if(NOT TARGET ExprTk::ExprTk)
  get_filename_component(_exprtk_prefix "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
  add_library(ExprTk::ExprTk INTERFACE IMPORTED)
  set_target_properties(ExprTk::ExprTk PROPERTIES
    INTERFACE_INCLUDE_DIRECTORIES "${_exprtk_prefix}/include/exprtk")
endif()
