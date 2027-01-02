// The pure logic of ArgoniaLocalMap: which markers of the local map are quest markers, and which of them are hidden.
// The game's quest-marker setting (SkyrimPrefs [GamePlay] bShowQuestMarkers) covers the world map and the compass but
// not the local map; with it off, every quest marker of the local map is hidden, place and door markers stay.
#pragma once

#include <cstddef>
#include <cstdint>
#include <vector>

namespace argonia::localmap {

// the map marker types of the game's markers (SkyUI's ICON_MAP, CommonLibSSE-NG's MARKER_TYPE): 61 door, 62 quest
// target, 63 quest target door. A quest marker is one the game gives a quest, or one of the two quest types.
constexpr std::uint32_t kQuestTarget = 62;
constexpr std::uint32_t kQuestTargetDoor = 63;

constexpr bool is_quest_marker(std::uint32_t type, bool has_quest) {
  return has_quest || type == kQuestTarget || type == kQuestTargetDoor;
}

// the indices to hide: none while quest markers are on, else every quest marker
inline std::vector<std::size_t> indices_to_hide(const std::vector<std::uint32_t>& types, const std::vector<bool>& has_quest,
                                                bool quest_markers_on) {
  std::vector<std::size_t> out;
  if (quest_markers_on) return out;
  for (std::size_t i = 0; i < types.size(); ++i)
    if (is_quest_marker(types[i], i < has_quest.size() && has_quest[i])) out.push_back(i);
  return out;
}

// a marker a save shows that the player never found: visible but not yet travel-to (found markers can be travelled to).
// Such a marker is hidden again (ArgoniaLocalMap.HideIfUnfound); the map has no fast travel here, so the flag marks "found".
constexpr bool should_hide_unfound(bool visible, bool can_travel_to) { return visible && !can_travel_to; }

// the frame of interface/cursormenu.swf's mc_Cursor to show (tools/newart/mapcursor.py): 1, our pointer, while the world map
// is open; 2, Skyrim's arrow, over every other menu
constexpr int cursor_frame(bool map_open) { return map_open ? 1 : 2; }

}  // namespace argonia::localmap
