# ArgoniaDoorNames: a door out of a room into one of our cities reads the city's name, not the world's.
argonia_plugin(ArgoniaDoorNames COMPONENT dist
  SOURCES src/main.cpp src/pch.h core/doornames.h)
target_include_directories(ArgoniaDoorNames PRIVATE core)
