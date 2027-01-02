// ArgoniaLocalMap: with quest markers off (SkyrimPrefs [GamePlay] bShowQuestMarkers=0, set by the MCM switch), the
// local map shows no quest marker. The game's setting covers the world map and the compass only. MapMenu's
// AdvanceMovie (vtable slot 0x05) is wrapped: after the original, each local-map marker that is a quest marker (core/
// localmap.h decides) has its Scaleform clip hidden, every frame, as the map's own refresh sets the clips visible again.
// Layouts as DragonsEyeMinimap and CommonLibSSE-NG give them (LocalMapMenu: marker array at +0x00, RUNTIME_DATA at
// +0x303A0 with the icon display GFxValue 0x30 in); each is logged once when first seen. Address Library only
// (decision 0003); no engine function is patched.
#include "pch.h"

#include <set>

#include "localmap.h"

using namespace argonia::localmap;

namespace {

// local views of the engine's types, not in CommonLibSSE-NG v15.2.0 (DragonsEyeMinimap's LocalMapMenu.h)
struct MapMarkerView {
  void* data;                 // 00
  RE::RefHandle ref;          // 08
  RE::BSFixedString desc;     // 10
  std::uint32_t type;         // 18
  std::int32_t isDoor;        // 1C
  std::int32_t unk20;         // 20
  std::int32_t pad24;         // 24
  RE::TESQuest* quest;        // 28
  bool unk30;                 // 30
};
static_assert(sizeof(MapMarkerView) == 0x38);

constexpr std::size_t kLocalMapMenu = 0x40 + 0x20;
constexpr std::size_t kRuntimeData = 0x303A0;
constexpr std::size_t kIconDisplay = kRuntimeData + 0x30;

bool QuestMarkersOn() {
  auto* c = RE::INIPrefSettingCollection::GetSingleton();
  auto* s = c ? c->GetSetting("bShowQuestMarkers:GamePlay") : nullptr;
  return !s || s->GetBool();  // read each time: a changed setting shows at the next frame
}

void HideQuestMarkers(RE::MapMenu* self) {
  // MapMenu's RUNTIME_DATA sits at +0x40 (SE/AE), its localMapMenu 0x20 in (CommonLibSSE-NG MapMenu.h)
  auto* local = reinterpret_cast<std::byte*>(self) + kLocalMapMenu;
  auto& markers = *reinterpret_cast<RE::BSTArray<MapMarkerView>*>(local);
  auto& icons = *reinterpret_cast<RE::GFxValue*>(local + kIconDisplay);
  if (markers.empty() || !icons.IsObject()) return;
  RE::GFxValue list;
  if (!icons.GetMember("_markerList", &list) || !list.IsArray()) return;
  const auto n = std::min<std::uint32_t>(markers.size(), list.GetArraySize());
  static bool logged = false;
  for (std::uint32_t i = 0; i < n; ++i) {
    const MapMarkerView& m = markers[i];
    const std::uint32_t kind = m.type;
    const bool has_quest = m.quest != nullptr;
    if (!argonia::localmap::is_quest_marker(kind, has_quest)) continue;
    RE::GFxValue clip;
    if (!list.GetElement(i, &clip)) continue;
    if (!logged) {
      SKSE::log::info("local map: hiding quest marker {} type {}", static_cast<unsigned>(i), static_cast<unsigned>(kind));
      logged = true;
    }
    clip.SetMember("_visible", false);
  }
}

struct AdvanceMovie {
  static void thunk(RE::MapMenu* self, float dt, std::uint32_t time) {
    func(self, dt, time);
    if (!QuestMarkersOn()) HideQuestMarkers(self);
  }
  static inline REL::Relocation<decltype(thunk)> func;
};

// The game has one mouse cursor, CursorMenu's movie, for every menu. Ours holds our pointer and Skyrim's arrow as two frames
// of its clip mc_Cursor; each frame of the game the clip is read and, where it shows the other one, turned (core/localmap.h
// says which). A cursor file without that clip or with one frame is left alone.
struct CursorAdvance {
  static void thunk(RE::IMenu* self, float dt, std::uint32_t time) {
    func(self, dt, time);
    auto* ui = RE::UI::GetSingleton();
    auto* movie = self->uiMovie.get();
    RE::GFxValue now, all;
    if (!ui || !movie || !movie->GetVariable(&all, "_root.mc_Cursor._totalframes") || !all.IsNumber() || all.GetNumber() != 2.0) return;
    const double want = argonia::localmap::cursor_frame(ui->IsMenuOpen(RE::MapMenu::MENU_NAME));
    if (!movie->GetVariable(&now, "_root.mc_Cursor._currentframe") || !now.IsNumber() || now.GetNumber() == want) return;
    const RE::GFxValue frame(want);
    movie->Invoke("_root.mc_Cursor.gotoAndStop", nullptr, &frame, 1);
    static bool logged = false;
    if (!logged && want == 1.0) { SKSE::log::info("world map: our cursor shown"); logged = true; }
  }
  static inline REL::Relocation<decltype(thunk)> func;
};

// ArgoniaLocalMap.HideIfUnfound(marker): a save keeps a marker's visible flag (change flags kGameOnlyExtra), so a marker an
// older list showed stays on the map; one still visible and not yet travel-to (never found) is hidden again.
bool HideIfUnfound(RE::StaticFunctionTag*, RE::TESObjectREFR* ref) {
  if (!ref) return false;
  auto* extra = ref->extraList.GetByType<RE::ExtraMapMarker>();
  if (!extra || !extra->mapData) return false;
  using F = RE::MapMarkerData::Flag;
  auto& flags = extra->mapData->flags;
  if (!argonia::localmap::should_hide_unfound(flags.any(F::kVisible), flags.any(F::kCanTravelTo))) return false;
  extra->mapData->SetVisible(false);
  static std::set<std::uint32_t> logged;
  if (logged.insert(ref->GetFormID()).second) SKSE::log::info("map marker {:08X}: never found, hidden", ref->GetFormID());
  return true;
}

bool RegisterPapyrus(RE::BSScript::IVirtualMachine* vm) {
  vm->RegisterFunction("HideIfUnfound", "ArgoniaLocalMap", HideIfUnfound);
  return true;
}

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  SKSE::GetPapyrusInterface()->Register(RegisterPapyrus);
  REL::Relocation<std::uintptr_t> vtbl{ RE::VTABLE_MapMenu[0] };
  AdvanceMovie::func = vtbl.write_vfunc(0x05, AdvanceMovie::thunk);
  REL::Relocation<std::uintptr_t> cursor{ RE::VTABLE_CursorMenu[0] };
  CursorAdvance::func = cursor.write_vfunc(0x05, CursorAdvance::thunk);
  return true;
}
