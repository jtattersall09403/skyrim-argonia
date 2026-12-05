# The pure logic (no engine types): which bases are our signs and banners.
add_library(signnames_core INTERFACE)
target_include_directories(signnames_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(signnames_core INTERFACE cxx_std_23)

add_executable(test_signnames ../tests/test_signnames.cpp)
target_link_libraries(test_signnames PRIVATE signnames_core)
target_compile_options(test_signnames PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME signnames.logic COMMAND test_signnames)
