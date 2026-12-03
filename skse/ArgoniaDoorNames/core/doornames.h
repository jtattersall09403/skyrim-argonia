#pragma once
// ArgoniaDoorNames' pure logic (no engine types). A load door into an exterior cell reads its destination worldspace's
// name ("Open Skyrim", "Open Whiterun"): Skyrim's cities are worldspaces of their own. Our cities are cells of the one
// mainland worldspace, so the door out of a Helstrom room would read the world's name. The rule: a door into an
// exterior cell of our world whose location, or a parent of it, is a city's (LocTypeCity) reads the city's name in
// place of the world's; every other door is left as the engine wrote it.
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace argonia::doornames {

// One link of a location chain, innermost first: its name and whether it carries LocTypeCity.
struct Loc {
  std::string name;
  bool city = false;
};

// The city a destination belongs to: the first city in the chain that has a name.
inline std::optional<std::string> city_of(const std::vector<Loc>& chain) {
  for (const auto& l : chain)
    if (l.city && !l.name.empty()) return l.name;
  return std::nullopt;
}

// The engine's text with the world's name (its last appearance: the name follows the verb) put as the city's;
// nothing when there is no city or the text does not hold the world's name.
inline std::optional<std::string> renamed(std::string_view text, std::string_view world,
                                          const std::optional<std::string>& city) {
  if (!city || world.empty() || *city == world) return std::nullopt;
  const auto at = text.rfind(world);
  if (at == std::string_view::npos) return std::nullopt;
  std::string out(text.substr(0, at));
  out += *city;
  out += text.substr(at + world.size());
  return out;
}

// Only our worldspaces are touched: their editor ids start "Argonia".
inline bool ours(std::string_view worldEditorId) { return worldEditorId.starts_with("Argonia"); }

}  // namespace argonia::doornames
