# The pure logic (no engine types): the apply file's lines, their paced run, the read-back and the capture's JSON.
add_library(carry_core INTERFACE)
target_include_directories(carry_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(carry_core INTERFACE cxx_std_23)

add_executable(test_carry ../tests/test_carry.cpp)
target_link_libraries(test_carry PRIVATE carry_core)
target_compile_options(test_carry PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME carry.logic COMMAND test_carry ${CMAKE_CURRENT_SOURCE_DIR}/../tests/sample_apply.txt)

# what the plugin writes is what tools/savecarry reads: its writer's sample against the file the Python tests read
add_executable(emit_sample ../tests/emit_sample.cpp)
target_link_libraries(emit_sample PRIVATE carry_core)
target_compile_options(emit_sample PRIVATE ${ARGONIA_WARNINGS})
