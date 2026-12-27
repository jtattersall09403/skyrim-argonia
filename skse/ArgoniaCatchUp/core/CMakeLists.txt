# The pure logic (no engine types): the data file's rows and the comparison of values.
add_library(catchup_core INTERFACE)
target_include_directories(catchup_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(catchup_core INTERFACE cxx_std_23)

add_executable(test_catchup ../tests/test_catchup.cpp)
target_link_libraries(test_catchup PRIVATE catchup_core)
target_compile_options(test_catchup PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME catchup.logic COMMAND test_catchup)
