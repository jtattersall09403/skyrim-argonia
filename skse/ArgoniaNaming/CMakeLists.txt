# ArgoniaNaming: a new game's race menu without the name prompt, and Okeeh's question with the name entry alone.
argonia_plugin(ArgoniaNaming COMPONENT dist
  SOURCES src/main.cpp src/pch.h core/naming.h)
target_include_directories(ArgoniaNaming PRIVATE core)
