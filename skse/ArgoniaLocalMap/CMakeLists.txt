# ArgoniaLocalMap: our signs and banners show their name under the crosshair with no key.
argonia_plugin(ArgoniaLocalMap COMPONENT dist
  SOURCES src/main.cpp src/pch.h core/localmap.h)
target_include_directories(ArgoniaLocalMap PRIVATE core)
