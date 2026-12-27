if(NOT TARGET tcb_span::tcb_span)
  get_filename_component(_tcb_span_prefix "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
  add_library(tcb_span::tcb_span INTERFACE IMPORTED)
  set_target_properties(tcb_span::tcb_span PROPERTIES
    INTERFACE_INCLUDE_DIRECTORIES "${_tcb_span_prefix}/include"
    INTERFACE_COMPILE_FEATURES cxx_std_17)
endif()
