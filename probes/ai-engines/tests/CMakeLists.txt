# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.22)
project(ember_ai_engine_contracts LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
include(CTest)

# Share the installed runtime clients and model test with the runtime package.
set(ONNX_TEST_DATA "${AI_DATA}")
add_subdirectory(../../onnxruntime/tests runtime)
add_test(NAME build-guards COMMAND sh "${CMAKE_CURRENT_SOURCE_DIR}/check-build-guards.sh"
  "${CMAKE_CURRENT_SOURCE_DIR}/../build.sh")
set_tests_properties(build-guards PROPERTIES TIMEOUT 30)
add_test(NAME silero-invalid-model COMMAND $<TARGET_FILE:silero-contract>
  "${CMAKE_CURRENT_SOURCE_DIR}/CMakeLists.txt" "${AI_DATA}/test.wav")
add_test(NAME silero-invalid-wave COMMAND $<TARGET_FILE:silero-contract>
  "${AI_DATA}/silero_vad.onnx" "${CMAKE_CURRENT_SOURCE_DIR}/CMakeLists.txt")
set_tests_properties(silero-invalid-model silero-invalid-wave PROPERTIES WILL_FAIL TRUE TIMEOUT 20)

find_package(PkgConfig QUIET)
find_package(ncnn QUIET CONFIG)
if(ncnn_FOUND)
    add_executable(ncnn-contract ncnn.cpp)
    target_link_libraries(ncnn-contract PRIVATE ncnn)
    target_compile_options(ncnn-contract PRIVATE -Wall -Wextra -Werror)
    add_test(NAME ncnn-contract COMMAND ncnn-contract)
    set_tests_properties(ncnn-contract PROPERTIES TIMEOUT 60)
else()
    message(STATUS "ncnn package not found; ncnn contract was not built or tested")
endif()

if(PkgConfig_FOUND)
    pkg_check_modules(RNNOISE QUIET IMPORTED_TARGET rnnoise)
endif()
if(RNNOISE_FOUND)
    add_executable(rnnoise-contract rnnoise.c)
    target_link_libraries(rnnoise-contract PRIVATE PkgConfig::RNNOISE m)
    target_compile_options(rnnoise-contract PRIVATE -Wall -Wextra -Werror)
    add_test(NAME rnnoise-contract COMMAND rnnoise-contract)
    set_tests_properties(rnnoise-contract PROPERTIES TIMEOUT 60)
else()
    message(STATUS "RNNoise package not found; RNNoise contract was not built or tested")
endif()
