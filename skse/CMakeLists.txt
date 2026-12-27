# Argonia's SKSE tree: nine small plugins, ArgoniaDodgeBuffer, ArgoniaDoorNames (a door into one of our cities reads the city), ArgoniaSignNames (our signs show their name with no key), ArgoniaLocalMap (no quest marker on the local map with quest markers off), ArgoniaNaming (the opening's race menu without its name prompt, and the name entry alone), ArgoniaRecorder (the proving ground's, walk only) and ArgoniaHandState (the in-game hand check's, hand only), ArgoniaCatchUp (a loaded save's script values made the plugins' own), ArgoniaCarry (the owner's playthrough carried onto a new game, built alone for a carry) (owner ruling #51: our own SKSE code is allowed).
#   Linux (build VM):    the pure logic (core/) and its tests, plain C++, run by skse/check.sh
#   Windows (game box):  the same, plus the plugin against CommonLibSSE-NG with MSVC (preset windows-dev)
# Address Library ids only; never decompiled code or retail offsets (decision 0003).
cmake_minimum_required(VERSION 3.25)
project(ArgoniaSKSE VERSION 0.1.0 LANGUAGES CXX)

option(ARGONIA_PLUGINS "Build the SKSE plugin (needs MSVC and CommonLibSSE-NG)" ${WIN32})

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(MSVC)
  set(ARGONIA_WARNINGS /W4 /permissive- /utf-8)
  # a Release build keeps its symbols (a .pdb beside the DLL), so a crash log names our functions
  add_compile_options($<$<CONFIG:Release>:/Zi>)
  add_link_options($<$<CONFIG:Release>:/DEBUG> $<$<CONFIG:Release>:/OPT:REF> $<$<CONFIG:Release>:/OPT:ICF>)
else()
  set(ARGONIA_WARNINGS -Wall -Wextra -Wpedantic -Werror)
endif()

enable_testing()
add_subdirectory(ArgoniaDodgeBuffer/core)
add_subdirectory(ArgoniaRecorder/core)
add_subdirectory(ArgoniaHandState/core)
add_subdirectory(ArgoniaDoorNames/core)
add_subdirectory(ArgoniaSignNames/core)
add_subdirectory(ArgoniaNaming/core)
add_subdirectory(ArgoniaLocalMap/core)
add_subdirectory(ArgoniaCatchUp/core)
add_subdirectory(ArgoniaCarry/core)

if(ARGONIA_PLUGINS)
  include(cmake/CommonLib.cmake)
  add_subdirectory(ArgoniaDodgeBuffer)
  add_subdirectory(ArgoniaRecorder)
  add_subdirectory(ArgoniaHandState)
  add_subdirectory(ArgoniaDoorNames)
  add_subdirectory(ArgoniaSignNames)
  add_subdirectory(ArgoniaNaming)
  add_subdirectory(ArgoniaLocalMap)
  add_subdirectory(ArgoniaCatchUp)
  add_subdirectory(ArgoniaCarry)
endif()
