# The pure logic (no engine types): the apply file's lines, their paced run, the read-back and the capture's JSON.
add_library(carry_core INTERFACE)
target_include_directories(carry_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(carry_core INTERFACE cxx_std_23)

add_executable(test_carry ../tests/test_carry.cpp)
target_link_libraries(test_carry PRIVATE carry_core)
target_compile_options(test_carry PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME carry.logic COMMAND test_carry)
