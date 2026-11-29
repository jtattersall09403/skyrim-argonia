# The pure logic (no engine types): station files, the step walk that waits on state, the plain-words mismatch, the log.
add_library(recorder_core INTERFACE)
target_include_directories(recorder_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(recorder_core INTERFACE cxx_std_23)

add_executable(test_recorder ../tests/test_recorder.cpp)
target_link_libraries(test_recorder PRIVATE recorder_core)
target_compile_options(test_recorder PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME recorder.walk COMMAND test_recorder)
