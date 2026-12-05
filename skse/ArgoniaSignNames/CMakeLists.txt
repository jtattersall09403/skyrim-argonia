# ArgoniaSignNames: our signs and banners show their name under the crosshair with no key.
argonia_plugin(ArgoniaSignNames COMPONENT dist
  SOURCES src/main.cpp src/pch.h core/signnames.h)
target_include_directories(ArgoniaSignNames PRIVATE core)
