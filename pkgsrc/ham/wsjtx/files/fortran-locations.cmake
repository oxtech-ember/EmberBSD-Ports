# Flang puts absolute source locations in runtime I/O diagnostics even
# for relative input names. Give each file a stable logical name.
file(GLOB_RECURSE sources RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}"
     "lib/*.f" "lib/*.f90" "qmap/*.f" "qmap/*.f90")
foreach(source IN LISTS sources)
  file(READ "${source}" text)
  file(WRITE "${source}" "#line 1 \"/wsjtx/${source}\"\n${text}")
endforeach()
