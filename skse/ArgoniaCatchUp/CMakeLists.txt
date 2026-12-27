# ArgoniaCatchUp: after a load, the script values a save stored are made the plugins' own again (docs/design/save-carry.md).
argonia_plugin(ArgoniaCatchUp COMPONENT dist
  SOURCES src/main.cpp src/pch.h core/catchup.h)
target_include_directories(ArgoniaCatchUp PRIVATE core)
