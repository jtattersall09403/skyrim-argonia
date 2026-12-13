# The pure logic (no engine types): the buffer window, the hold test, end-event matching and the ini reader.
add_library(dodgebuffer_core INTERFACE)
target_include_directories(dodgebuffer_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(dodgebuffer_core INTERFACE cxx_std_23)

add_executable(test_buffer ../tests/test_buffer.cpp)
target_link_libraries(test_buffer PRIVATE dodgebuffer_core)
target_compile_options(test_buffer PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME dodgebuffer.buffer COMMAND test_buffer)

add_executable(test_backstab ../tests/test_backstab.cpp)
target_link_libraries(test_backstab PRIVATE dodgebuffer_core)
target_compile_options(test_backstab PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME dodgebuffer.backstab COMMAND test_backstab)

add_executable(test_regen ../tests/test_regen.cpp)
target_link_libraries(test_regen PRIVATE dodgebuffer_core)
target_compile_options(test_regen PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME dodgebuffer.regen COMMAND test_regen)

add_executable(test_roll ../tests/test_roll.cpp)
target_link_libraries(test_roll PRIVATE dodgebuffer_core)
target_compile_options(test_roll PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME dodgebuffer.roll COMMAND test_roll)
