#pragma once
// The roll's distance as a percentage of the stack's own (owner, 2026-12-13: a slider, 10% to 150%, default 80%: #126, 2026-12-14).
// The roll is moved by its clips' root motion (Dynamic Dodge's clips carry AMR "animmotion" keys); while a dodge runs,
// the x and y of each motion sample the engine takes for the player are scaled, so the roll covers the same time at a
// fraction of the distance and still collides as any movement does. No engine types here.
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <string>
#include <string_view>

namespace argonia::roll {

constexpr double kMinPercent = 10.0;
constexpr double kMaxPercent = 150.0;
// The default (owner, #126, 2026-12-14: "make it so the default roll distance is 80% of what it currently is"; his rolls
// before then were unscaled, 100%, so 80), used when no setting file gives one.
constexpr double kDefaultPercent = 80.0;

// The factor for a menu percentage, held inside the slider's range (a hand-edited ini cannot make it 0 or 1000).
inline double factor(double percent) { return std::clamp(percent, kMinPercent, kMaxPercent) / 100.0; }

// One motion sample (or velocity) scaled: x and y (the ground plane) by the factor; z (falling, stepping) untouched.
struct Vel { float x, y, z; };
inline Vel scale(Vel v, double f) { return {static_cast<float>(v.x * f), static_cast<float>(v.y * f), v.z}; }

// The horizontal distance between two points (anything with x and y), in game units.
template <class P>
inline float ground(const P& a, const P& b) {
  const double dx = double(b.x) - a.x, dy = double(b.y) - a.y;
  return static_cast<float>(std::sqrt(dx * dx + dy * dy));
}

// The slider's value in an MCM Helper ini (the player's Data/MCM/Settings/Argonia.ini, else the defaults in
// Data/MCM/Config/Argonia/settings.ini): the line "fRollDistance = <n>" in any section; `fallback` when absent.
constexpr std::string_view kKey = "fRollDistance";
inline double percent_from_ini(std::string_view text, double fallback) {
  std::size_t at = 0;
  while (at < text.size()) {
    auto nl = text.find('\n', at);
    if (nl == std::string_view::npos) nl = text.size();
    std::string_view line = text.substr(at, nl - at);
    at = nl + 1;
    while (!line.empty() && (line.front() == ' ' || line.front() == '\t')) line.remove_prefix(1);
    if (!line.starts_with(kKey)) continue;
    line.remove_prefix(kKey.size());
    while (!line.empty() && (line.front() == ' ' || line.front() == '\t')) line.remove_prefix(1);
    if (line.empty() || line.front() != '=') continue;
    const std::string v(line.substr(1));
    char* end = nullptr;
    const double d = std::strtod(v.c_str(), &end);
    if (end != v.c_str()) return d;
  }
  return fallback;
}

}  // namespace argonia::roll
