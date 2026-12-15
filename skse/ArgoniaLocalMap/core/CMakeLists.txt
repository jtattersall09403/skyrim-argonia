# The pure logic (no engine types): which local-map markers are quest markers and are hidden.
add_library(localmap_core INTERFACE)
target_include_directories(localmap_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(localmap_core INTERFACE cxx_std_23)

add_executable(test_localmap ../tests/test_localmap.cpp)
target_link_libraries(test_localmap PRIVATE localmap_core)
target_compile_options(test_localmap PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME localmap.logic COMMAND test_localmap)
