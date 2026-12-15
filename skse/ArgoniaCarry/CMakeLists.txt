# ArgoniaCarry: the owner's playthrough carried onto a new game (docs/design/save-carry.md). Never in the default
# build (EXCLUDE_FROM_ALL): infra/gpu-box/carry_plugin.sh compiles it alone for a carry, so it never holds an update up.
argonia_plugin(ArgoniaCarry COMPONENT carry
  SOURCES src/main.cpp src/pch.h core/carry.h)
target_include_directories(ArgoniaCarry PRIVATE core)
set_target_properties(ArgoniaCarry PROPERTIES EXCLUDE_FROM_ALL TRUE)
