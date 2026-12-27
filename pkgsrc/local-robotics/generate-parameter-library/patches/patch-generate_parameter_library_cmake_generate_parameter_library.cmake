$NetBSD$

Use the host interpreter for the C++ generator and omit Python target bindings.
Origin: EmberBSD contributors (AI-assisted).

--- generate_parameter_library/cmake/generate_parameter_library.cmake.orig
+++ generate_parameter_library/cmake/generate_parameter_library.cmake
@@ -29,6 +29,7 @@
 
 macro(generate_parameter_library LIB_NAME YAML_FILE)
   unset(generate_parameter_library_cpp_BIN CACHE)  # Unset the cache variable
+  find_package(Python3 COMPONENTS Interpreter REQUIRED)
   find_program(generate_parameter_library_cpp_BIN NAMES "generate_parameter_library_cpp")
   if(NOT generate_parameter_library_cpp_BIN)
     message(FATAL_ERROR "generate_parameter_library_cpp() variable 'generate_parameter_library_cpp_BIN' must not be empty")
@@ -60,10 +61,10 @@
   # Generate the header for the library
   add_custom_command(
     OUTPUT ${PARAM_HEADER_FILE}
-    COMMAND ${generate_parameter_library_cpp_BIN} ${PARAM_HEADER_FILE} ${YAML_FILE_PATH} ${VALIDATE_HEADER_FILENAME}
+    COMMAND ${Python3_EXECUTABLE} ${generate_parameter_library_cpp_BIN} ${PARAM_HEADER_FILE} ${YAML_FILE_PATH} ${VALIDATE_HEADER_FILENAME}
     DEPENDS ${YAML_FILE_PATH} ${VALIDATE_HEADER}
     COMMENT
-    "Running `${generate_parameter_library_cpp_BIN} ${PARAM_HEADER_FILE} ${YAML_FILE_PATH} ${VALIDATE_HEADER_FILENAME}`"
+    "Running `${Python3_EXECUTABLE} ${generate_parameter_library_cpp_BIN} ${PARAM_HEADER_FILE} ${YAML_FILE_PATH} ${VALIDATE_HEADER_FILENAME}`"
     VERBATIM
   )
 
@@ -97,52 +98,6 @@
 endmacro()
 
 
-function(generate_parameter_module LIB_NAME YAML_FILE)
-  find_program(generate_parameter_library_python_BIN NAMES "generate_parameter_library_python")
-  if(NOT generate_parameter_library_python_BIN)
-    message(FATAL_ERROR "generate_parameter_library_python() variable 'generate_parameter_library_python_BIN' must not be empty")
-  endif()
-
-  # Optional 3rd parameter for the user defined validation header
-  if(${ARGC} EQUAL 3)
-    set(VALIDATE_HEADER_FILENAME ${ARGV2})
-  endif()
-
-  # Set the yaml file parameter to be relative to the current source dir
-  set(YAML_FILE ${CMAKE_CURRENT_SOURCE_DIR}/${YAML_FILE})
-
-  # Create a build-local output directory for the generated Python module
-  set(PY_BUILD_DIR ${CMAKE_CURRENT_BINARY_DIR}/generate_parameter_module_temp)
-  file(MAKE_DIRECTORY ${PY_BUILD_DIR})
-
-  find_package(ament_cmake_python)
-  ament_get_python_install_dir(python_install_dir)
-
-  # Generate into the build tree, not into CMAKE_INSTALL_PREFIX
-  set(PARAM_HEADER_FILE ${PY_BUILD_DIR}/${LIB_NAME}.py)
-
-  # Generate the module for Python
-  add_custom_command(
-          OUTPUT ${PARAM_HEADER_FILE}
-          COMMAND ${generate_parameter_library_python_BIN} ${PARAM_HEADER_FILE} ${YAML_FILE} ${VALIDATE_HEADER_FILENAME}
-          DEPENDS ${YAML_FILE}
-          COMMENT
-          "Running `${generate_parameter_library_python_BIN} ${PARAM_HEADER_FILE} ${YAML_FILE} ${VALIDATE_HEADER_FILENAME}`"
-          VERBATIM
-  )
-
-  # Create the library target
-  add_library(${LIB_NAME} INTERFACE ${PARAM_HEADER_FILE})
-
-  # Install the generated module into the Python site-packages dir
-  install(FILES ${PARAM_HEADER_FILE} DESTINATION ${CMAKE_INSTALL_PREFIX}/${python_install_dir}/${PROJECT_NAME})
-  # Install the definition, see generate_parameter_library()
-  get_filename_component(PARAM_DEFINITION_FILE ${YAML_FILE} REALPATH)
-  install(FILES ${PARAM_DEFINITION_FILE}
-    DESTINATION share/${PROJECT_NAME}/parameter_definitions
-    RENAME ${LIB_NAME}.yaml)
-endfunction()
-
 # create custom test function to pass yaml file into test main
 function(add_rostest_with_parameters_gtest TARGET SOURCES YAML_FILE)
   add_executable(${TARGET} ${SOURCES})
