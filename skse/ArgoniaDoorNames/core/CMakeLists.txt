# The pure logic (no engine types): which city a destination belongs to and the door text it gives.
add_library(doornames_core INTERFACE)
target_include_directories(doornames_core INTERFACE ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_features(doornames_core INTERFACE cxx_std_23)

add_executable(test_doornames ../tests/test_doornames.cpp)
target_link_libraries(test_doornames PRIVATE doornames_core)
target_compile_options(test_doornames PRIVATE ${ARGONIA_WARNINGS})
add_test(NAME doornames.logic COMMAND test_doornames)
