# The pure logic (no engine types): the command file, the camera verdict, the settle, the state line.
add_library(handstate_core INTERFACE)
target_include_directories(handstate_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(handstate_core INTERFACE cxx_std_23)

add_executable(test_handstate ../tests/test_handstate.cpp)
target_link_libraries(test_handstate PRIVATE handstate_core)
target_compile_options(test_handstate PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME handstate.logic COMMAND test_handstate)
