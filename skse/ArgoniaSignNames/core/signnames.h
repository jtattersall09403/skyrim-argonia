#pragma once
// ArgoniaSignNames' pure logic (no engine types). Our signs and banners are named activators with no script in the
// places plugin: the crosshair should name what they stand for and offer no key, since activating one does nothing.
// A base is one of them when it comes from the places plugin and its model is one of the sign or banner meshes.
#include <algorithm>
#include <array>
#include <cctype>
#include <string>
#include <string_view>

namespace argonia::signnames {

inline constexpr std::string_view kPlacesPlugin = "ArgoniaNWPlaces.esp";

// the folders of every sign and banner mesh we build (tools/places/own_bases.py SIGNS and BANNERS), then the model of
// every other banner and sign of the palette placed as a named activator (own_bases NAMED; sign-palette.json `shown_name`)
inline constexpr std::array<std::string_view, 34> kSignFolders{
    "incaendo/banners/",
    "argonia/sway/gv_meshes/argoniannest/",
    "argonia/still/gv_meshes/argoniannest/",
    "jokerinesresources/blankinnsign/",
    "architecture/whiterun/wrclutter/citybannerwhiterun01inside.nif",
    "argonia/clutter/saxhleeltapestry01.nif",
    "argonia/clutter/saxhleeltapestry02.nif",
    "argonia/xanmeer/detail/xanmeerbanner01.nif",
    "architecture/phitt/aldredanyia/signpost.nif",
    "clutter/banners/genericbannerred01.nif",
    "clutter/civilwar/civilwarbannerimp01.nif",
    "clutter/civilwar/civilwarbannerstorm01.nif",
    "clutter/mtcmeshes/signage/signbookstore.nif",
    "clutter/signage/generic/signalchemyshop01.nif",
    "clutter/signage/generic/signgeneralgoods01.nif",
    "clutter/signage/riften/signrtalchemyshop01.nif",
    "clutter/signage/riften/signrtblacksmith01.nif",
    "clutter/signage/riften/signrtpawnshop.nif",
    "clutter/signage/solitude/signsbitsandpieces.nif",
    "clutter/signage/solitude/signsfletcher.nif",
    "clutter/signage/solitude/signsradiantraiments.nif",
    "clutter/signage/whiterun/signwralchemyshop01.nif",
    "clutter/signage/whiterun/signwrblacksmith01.nif",
    "clutter/signage/whiterun/signwrgeneralgoods.nif",
    "clutter/signage/windhelm/signwhgeneralgoods.nif",
    "dwarfsphere/channels/clutter/dwaspchcluttersign02.nif",
    "dwarfsphere/channels/clutter/dwaspchcluttersign03.nif",
    "dwarfsphere/channels/clutter/dwaspchcluttersign04.nif",
    "dwarfsphere/channels/clutter/dwaspchcluttersign05.nif",
    "gv_meshes/argoniannest/banner01.nif",
    "here there be monsters - curse of cipactli/clutter/xanlongbanner01.nif",
    "here there be monsters - curse of cipactli/clutter/xanmeerbanner01.nif",
    "jokerinesresources/signinn/signinn.nif",
    "morrowind/pancake/signs/roadsigncity01.nif"};

inline std::string lower_slashed(std::string_view s) {
  std::string out(s);
  for (auto& c : out) c = c == '\\' ? '/' : static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  if (out.starts_with("meshes/")) out.erase(0, 7);
  return out;
}

inline bool is_sign(std::string_view plugin, std::string_view model) {
  if (lower_slashed(plugin) != lower_slashed(kPlacesPlugin)) return false;
  const auto m = lower_slashed(model);
  return std::ranges::any_of(kSignFolders, [&](std::string_view f) { return m.starts_with(f); });
}

// How the probe quiets a sign (the ini's Mode): "flag" sets the reference's block-activate and hide-activate-text
// flags (what Papyrus BlockActivation(true, true) sets); "hud" sends the HUD the text-only crosshair message, the one
// the engine sends for a name with no key; "off" leaves the engine alone.
enum class Mode { off, flag, hud };
inline Mode mode_of(std::string_view v) {
  const auto s = lower_slashed(v);
  return s == "flag" ? Mode::flag : s == "hud" ? Mode::hud : Mode::off;
}

}  // namespace argonia::signnames
