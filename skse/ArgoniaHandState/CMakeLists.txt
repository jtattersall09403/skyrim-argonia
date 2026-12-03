# ArgoniaHandState: the in-game hand check's state line and stand-and-look command (tools/ingame/). Loaded only for a hand check.
argonia_plugin(ArgoniaHandState COMPONENT hand
  SOURCES src/main.cpp src/pch.h core/handstate.h)
target_include_directories(ArgoniaHandState PRIVATE core)
