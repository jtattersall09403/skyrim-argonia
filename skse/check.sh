#!/usr/bin/env bash
# make check's skse part: configure, build and run the pure-C++ tests on Linux. CMake and Ninja come from PATH or the
# build VM's ~/.argonia/buildtools; without them the tests are built straight with c++, so the gate never depends on a
# tool a fresh VM lacks.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$here/../build/skse"
export PATH="$PATH:$HOME/.argonia/buildtools/bin"
if command -v cmake >/dev/null && command -v ninja >/dev/null; then
  # one build folder per run: lanes run make check at once in the same tree, and a shared folder let one run's
  # rebuild remove the test binaries while another ran them ("Not Run")
  cd "$here"; out=$(mktemp -d "$here/../build/skse/run.XXXXXX"); trap 'rm -rf "$out"' EXIT
  cmake --preset linux-core -B "$out" >/dev/null
  cmake --build "$out" >/dev/null
  ctest --test-dir "$out" --output-on-failure
else
  out=$(mktemp -d "$here/../build/skse/plain.XXXXXX"); trap 'rm -rf "$out"' EXIT
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaDodgeBuffer/core" \
    "$here/ArgoniaDodgeBuffer/tests/test_buffer.cpp" -o "$out/test_buffer"
  "$out/test_buffer"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaDodgeBuffer/core" \
    "$here/ArgoniaDodgeBuffer/tests/test_backstab.cpp" -o "$out/test_backstab"
  "$out/test_backstab"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaDodgeBuffer/core" \
    "$here/ArgoniaDodgeBuffer/tests/test_regen.cpp" -o "$out/test_regen"
  "$out/test_regen"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaDodgeBuffer/core" \
    "$here/ArgoniaDodgeBuffer/tests/test_roll.cpp" -o "$out/test_roll"
  "$out/test_roll"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaRecorder/core" \
    "$here/ArgoniaRecorder/tests/test_recorder.cpp" -o "$out/test_recorder"
  "$out/test_recorder"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaHandState/core" \
    "$here/ArgoniaHandState/tests/test_handstate.cpp" -o "$out/test_handstate"
  "$out/test_handstate"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaDoorNames/core" \
    "$here/ArgoniaDoorNames/tests/test_doornames.cpp" -o "$out/test_doornames"
  "$out/test_doornames"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaSignNames/core" \
    "$here/ArgoniaSignNames/tests/test_signnames.cpp" -o "$out/test_signnames"
  "$out/test_signnames"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaNaming/core" \
    "$here/ArgoniaNaming/tests/test_naming.cpp" -o "$out/test_naming"
  "$out/test_naming"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaLocalMap/core" \
    "$here/ArgoniaLocalMap/tests/test_localmap.cpp" -o "$out/test_localmap"
  "$out/test_localmap"
  c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaCatchUp/core" \
    "$here/ArgoniaCatchUp/tests/test_catchup.cpp" -o "$out/test_catchup"
  "$out/test_catchup"
fi
# ArgoniaCarry's core, built straight with c++ either way (its plugin compiles alone, outside the default build), and
# the plugin's writer against the state file tools/savecarry's tests read (tools/tests/test_savecarry.py)
carry=$(mktemp -d "$here/../build/skse/carry.XXXXXX"); trap 'rm -rf "$out" "$carry"' EXIT
c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaCarry/core" "$here/ArgoniaCarry/tests/test_carry.cpp" -o "$carry/test_carry"
"$carry/test_carry" "$here/ArgoniaCarry/tests/sample_apply.txt"
c++ -std=c++23 -Wall -Wextra -Wpedantic -Werror -I"$here/ArgoniaCarry/core" "$here/ArgoniaCarry/tests/emit_sample.cpp" -o "$carry/emit_sample"
python3 -c 'import json,sys; a=json.loads(sys.stdin.read()); b=json.load(open(sys.argv[1])); sys.exit(0 if a == b else "carry: the plugin writes another state than tests/sample_state.json")' \
  "$here/ArgoniaCarry/tests/sample_state.json" < <("$carry/emit_sample")
