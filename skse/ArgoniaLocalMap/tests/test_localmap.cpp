#include "localmap.h"

#include <cstdio>
#include <cstdlib>

using namespace argonia::localmap;

#define CHECK(x) do { if (!(x)) { std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #x); std::exit(1); } } while (0)

int main() {
  CHECK(is_quest_marker(62, false));
  CHECK(is_quest_marker(63, false));
  CHECK(is_quest_marker(5, true));        // a marker the game gives a quest
  CHECK(!is_quest_marker(61, false));     // a door marker is a place marker
  CHECK(!is_quest_marker(5, false));      // a place marker
  CHECK(!is_quest_marker(65, false));

  const std::vector<std::uint32_t> types{ 5, 62, 61, 63, 7, 12 };
  const std::vector<bool> quests{ false, false, false, false, true, false };
  CHECK(indices_to_hide(types, quests, true).empty());                                   // switch on: nothing hidden
  CHECK((indices_to_hide(types, quests, false) == std::vector<std::size_t>{ 1, 3, 4 }));  // off: quest ones only
  CHECK(indices_to_hide({}, {}, false).empty());
  CHECK((indices_to_hide({ 62, 5 }, {}, false) == std::vector<std::size_t>{ 0 }));        // no quest flags given
  CHECK(should_hide_unfound(true, false));    // shown, never found: hidden
  CHECK(!should_hide_unfound(true, true));    // found: stays
  CHECK(!should_hide_unfound(false, false));  // already hidden
  CHECK(!should_hide_unfound(false, true));
  CHECK(cursor_frame(true) == 1);             // the world map: our pointer
  CHECK(cursor_frame(false) == 2);            // every other menu: the arrow
  std::puts("localmap: ok");
  return 0;
}
