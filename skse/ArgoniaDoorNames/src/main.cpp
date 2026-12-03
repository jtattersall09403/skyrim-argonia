// ArgoniaDoorNames: a load door into a city's exterior cell of our world reads the city's name ("Open Helstrom"), as
// a door into Whiterun reads "Whiterun"; every other door reads what the engine wrote (our world's name, as a door
// into Riverwood reads "Skyrim"). Skyrim names a door into an exterior cell by its worldspace, and its cities are
// worldspaces of their own; ours are cells of one worldspace, so the door's text is renamed after the engine builds
// it: TESObjectDOOR's GetActivateText (vtable slot 0x4C) is wrapped. The city is the destination cell's location or
// a parent of it carrying LocTypeCity (Skyrim.esm 0x13168), which the world build gives every place whose record
// says it is a city (tools/newworld/world/mapdata.py LOC_KEYWORDS). The decisions are core/doornames.h's, tested on
// Linux. Address Library ids only (decision 0003).
#include "pch.h"

#include "doornames.h"

using namespace argonia::doornames;

namespace {

constexpr RE::FormID kLocTypeCity = 0x13168;

std::vector<Loc> Chain(RE::BGSLocation* loc) {
  std::vector<Loc> out;
  for (int depth = 0; loc && depth < 16; loc = loc->parentLoc, ++depth) {
    const char* n = loc->GetFullName();
    out.push_back({n ? n : "", loc->HasKeywordID(kLocTypeCity)});
  }
  return out;
}

struct GetActivateText {
  static bool thunk(RE::TESObjectDOOR* self, RE::TESObjectREFR* door, RE::BSString& dst) {
    const bool shown = func(self, door, dst);
    if (!shown || !door) return shown;
    auto* tele = door->extraList.GetByType<RE::ExtraTeleport>();
    if (!tele || !tele->teleportData) return shown;
    auto dest = tele->teleportData->linkedDoor.get();
    auto* cell = dest ? dest->GetParentCell() : nullptr;
    if (!cell || !cell->IsExteriorCell()) return shown;
    auto* world = cell->GetRuntimeData().worldSpace;
    const char* wid = world ? world->GetFormEditorID() : nullptr;
    const char* wname = world ? world->GetFullName() : nullptr;
    if (!wid || !ours(wid) || !wname) return shown;
    auto* loc = cell->GetLocation();
    if (!loc) loc = dest->GetCurrentLocation();
    if (auto text = renamed(dst.c_str(), wname, city_of(Chain(loc)))) dst = *text;
    return shown;
  }
  static inline REL::Relocation<decltype(thunk)> func;
};

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_TESObjectDOOR[0] };
  GetActivateText::func = vtbl.write_vfunc(0x4C, GetActivateText::thunk);
  return true;
}
