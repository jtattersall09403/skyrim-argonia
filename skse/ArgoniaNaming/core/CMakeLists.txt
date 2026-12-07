# The pure logic (no engine types): what the race menu's Done and name entry do in the opening's two modes.
add_library(naming_core INTERFACE)
target_include_directories(naming_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(naming_core INTERFACE cxx_std_23)

add_executable(test_naming ../tests/test_naming.cpp)
target_link_libraries(test_naming PRIVATE naming_core)
target_compile_options(test_naming PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME naming.logic COMMAND test_naming)
