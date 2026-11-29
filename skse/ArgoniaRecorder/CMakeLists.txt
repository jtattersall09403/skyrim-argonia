# ArgoniaRecorder: the proving ground's state recorder (docs/design/block-test.md). Loaded only for a walk.
argonia_plugin(ArgoniaRecorder COMPONENT walk
  SOURCES src/main.cpp src/pch.h core/expect.h core/recorder.h)
target_include_directories(ArgoniaRecorder PRIVATE core)
