# Origin: EmberBSD (AI-assisted).
cmake_minimum_required(VERSION 3.18)
project(sigilgumbo LANGUAGES C)
file(GLOB sources src/*.c)
add_library(sigilgumbo SHARED ${sources})
set_target_properties(sigilgumbo PROPERTIES SOVERSION 1 C_STANDARD 99)
install(TARGETS sigilgumbo LIBRARY DESTINATION lib)
install(FILES
    src/error.h
    src/gumbo.h
    src/gumbo_edit.h
    src/insertion_mode.h
    src/string_buffer.h
    src/tag_enum.h
    src/token_type.h
    DESTINATION include/sigil-gumbo)
install(FILES COPYING DESTINATION share/licenses/sigil-gumbo)
