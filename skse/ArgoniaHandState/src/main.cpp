// ArgoniaHandState: the game side of the in-game hand check (tools/ingame/hand.sh, look.py). Four times a second a
// task on the main thread applies the hand command file (C:/argonia/logs/hand-cmd.txt: move, seat on the surface
// under a point, face, first or third person, set the hour, choose a reference to read) once per id, reads the state (position, facing, cell, worldspace, hour,
// weather, first person, menus and loading, whether every grid cell is attached, the camera against geometry and
// against the player's own head; the cell's owner, music type and acoustic space, the music playing; a chosen
// reference's lock and owner) and writes it as one JSON line to C:/argonia/logs/hand-state.json. Loaded only for a
// hand check, never in a player's build. The decisions are core/handstate.h's, tested on Linux.
#include "pch.h"

#include <chrono>
#include <filesystem>
#include <fstream>
#include <numbers>
#include <thread>

#include "handstate.h"

namespace fs = std::filesystem;
using namespace argonia::handstate;

namespace {

const fs::path DIR = "C:/argonia/logs";
long applied = 0;
Settle settle;
std::string query;          // the ref= asked for, as written
RE::FormID queryId = 0;     // what it resolved to (0: nothing)
RE::ObjectRefHandle pointed;   // what the crosshair rests on (SKSE's crosshair event)
int tick = 0;
std::vector<Sample::Person> people;   // the last people reading, kept between readings
std::vector<Sample::Spawner> spawners;   // the last spawner reading
std::vector<std::string> askStages, askItems, askAvs;   // a start state's read-back: asked once, read on every tick after

struct Crosshair : RE::BSTEventSink<SKSE::CrosshairRefEvent> {
  RE::BSEventNotifyControl ProcessEvent(const SKSE::CrosshairRefEvent* e,
                                        RE::BSTEventSource<SKSE::CrosshairRefEvent>*) override {
    pointed = e && e->crosshairRef ? e->crosshairRef->CreateRefHandle() : RE::ObjectRefHandle();
    return RE::BSEventNotifyControl::kContinue;
  }
};

std::string Key(const RE::TESForm* f) {
  if (!f) return "";
  char b[16];
  std::snprintf(b, sizeof b, "%08X", f->GetFormID());
  auto ed = f->GetFormEditorID();
  return ed && *ed ? std::string(ed) + " " + b : std::string(b);
}

// A havok ray from a to b (game units): whether it hits, and at what share of the way.
std::optional<float> Ray(const RE::NiPoint3& a, const RE::NiPoint3& b) {
  auto* tes = RE::TES::GetSingleton();
  if (!tes) return std::nullopt;
  const float s = RE::bhkWorld::GetWorldScale();
  RE::bhkPickData pick;
  pick.rayInput.from = RE::hkVector4(a.x * s, a.y * s, a.z * s, 0);
  pick.rayInput.to = RE::hkVector4(b.x * s, b.y * s, b.z * s, 0);
  tes->Pick(pick);
  if (!pick.rayOutput.HasHit()) return std::nullopt;
  return pick.rayOutput.hitFraction;
}

// The music the engine is playing: the top of BSMusicManager's stack, a BGSMusicType (its editor id), else "none".
std::string Music() {
  auto* mm = RE::BSMusicManager::GetSingleton();
  if (!mm || !mm->current) return "none";
  auto* t = skyrim_cast<RE::BGSMusicType*>(mm->current);
  return t ? Key(t) : "playing (not a music type)";
}

// The track of the playing type: the type's tracks[currentTrackIndex] (a music type shared by Skyrim's tracks and ours,
// as MUSCombat is, is told apart only by this), and every track of the type whose conditions hold now (TestCanPlay,
// which runs the track's conditions on the player), so the engine's own pick is read, never inferred from the type.
std::pair<std::string, std::string> MusicTrack() {
  auto* mm = RE::BSMusicManager::GetSingleton();
  auto* t = mm && mm->current ? skyrim_cast<RE::BGSMusicType*>(mm->current) : nullptr;
  if (!t) return {"", ""};
  auto name = [](RE::BSIMusicTrack* k) {
    auto* w = k ? skyrim_cast<RE::BGSMusicTrackFormWrapper*>(k) : nullptr;
    return w ? Key(w) : std::string("?");
  };
  std::string now = t->currentTrackIndex < t->tracks.size() ? name(t->tracks[t->currentTrackIndex]) : "";
  std::string can;
  for (auto* k : t->tracks)
    if (k && k->TestCanPlay()) can += (can.empty() ? "" : ";") + name(k);
  return {now, can};
}

// The people of the high process (the loaded cells round the player): who, where and what each is doing.
std::vector<Sample::Person> People(RE::PlayerCharacter* p) {
  std::vector<Sample::Person> out;
  auto* pl = RE::ProcessLists::GetSingleton();
  if (!pl) return out;
  for (auto& h : pl->highActorHandles) {
    auto a = h.get();
    if (!a || a.get() == p || a->IsDisabled()) continue;
    Sample::Person q;
    const char* n = a->GetDisplayFullName();
    q.name = n ? n : "";
    q.id = Key(a.get());
    q.cell = Key(a->GetParentCell());
    auto at = a->GetPosition();
    q.pos[0] = at.x; q.pos[1] = at.y; q.pos[2] = at.z;
    q.package = Key(a->GetCurrentPackage());
    // what the package does (its procedure: sleep 4, sandbox 12, travel 6, dialogue 15, alarm 21 ...): a run-time
    // package (an FF id) is told apart by it; the scene that holds the actor, and whether its AI runs at all
    if (auto* pk = a->GetCurrentPackage()) q.procedure = (int)(std::int8_t)pk->packData.packType.underlying();
    q.scene = Key(a->GetCurrentScene());
    q.ai = a->IsAIEnabled();
    if (auto f = a->GetOccupiedFurniture().get()) q.furniture = Key(f->GetBaseObject());
    if (auto* st = a->AsActorState()) {
      auto ss = st->GetSitSleepState();
      q.sitting = ss == RE::SIT_SLEEP_STATE::kIsSitting;
      q.sleeping = ss == RE::SIT_SLEEP_STATE::kIsSleeping;
    }
    q.combat = a->IsInCombat();
    q.hostile = a->IsHostileToActor(p);
    q.dead = a->IsDead();
    q.base = Key(a->GetActorBase());
    q.race = Key(a->GetRace());
    if (auto* av = a->AsActorValueOwner()) {
      q.aggression = (int)av->GetActorValue(RE::ActorValue::kAggression);
      q.confidence = (int)av->GetActorValue(RE::ActorValue::kConfidence);
    }
    if (auto t = a->GetActorRuntimeData().currentCombatTarget.get()) q.targets_player = t.get() == p;
    if (q.dead)
      if (auto k = a->GetActorRuntimeData().myKiller.get()) q.killer = Key(k.get()) + " " + Key(k->GetRace());
    out.push_back(q);
  }
  return out;
}

// The activator references of the attached cells near the player: critter spawners are told apart by base downstream.
std::vector<Sample::Spawner> Spawners(RE::PlayerCharacter* p) {
  std::vector<Sample::Spawner> out;
  auto* tes = RE::TES::GetSingleton();
  if (!tes) return out;
  const auto at = p->GetPosition();
  auto take = [&](RE::TESObjectCELL* cell) {
    if (!cell || !cell->IsAttached()) return;
    cell->ForEachReference([&](RE::TESObjectREFR* ref) {
      if (!ref) return RE::BSContainer::ForEachResult::kContinue;
      auto& r = *ref;
      if (out.size() >= SPAWNER_CAP) return RE::BSContainer::ForEachResult::kStop;
      auto* b = r.GetBaseObject();
      if (b && b->Is(RE::FormType::Activator) && r.GetPosition().GetDistance(at) <= SPAWNER_RANGE) {
        Sample::Spawner q;
        q.id = Key(&r);
        q.base = Key(b);
        auto rp = r.GetPosition();
        q.pos[0] = rp.x; q.pos[1] = rp.y; q.pos[2] = rp.z;
        q.enabled = !r.IsDisabled();
        out.push_back(q);
      }
      return RE::BSContainer::ForEachResult::kContinue;
    });
  };
  auto* here = p->GetParentCell();
  if (here && !here->IsExteriorCell()) take(here);
  else if (tes->gridCells) {
    auto* g = tes->gridCells;
    for (std::uint32_t i = 0; i < g->length * g->length; ++i) take(g->cells[i]);
  }
  return out;
}

// The bench's live change: each line of hand-edit.txt applied to the running game, its result written beside it.
void ApplyEdits() {
  std::ifstream in(DIR / "hand-edit.txt");
  std::ofstream out(DIR / "hand-edit-result.txt");
  auto* p = RE::PlayerCharacter::GetSingleton();
  std::string line;
  int n = 0, ok = 0;
  while (std::getline(in, line)) {
    auto e = parse_edit(line);
    if (!e) { if (!line.empty()) out << "unread: " << line << "\n"; continue; }
    ++n;
    auto put = [&](RE::TESObjectREFR* r) {
      r->Disable();
      r->SetPosition(RE::NiPoint3((float)e->v[0], (float)e->v[1], (float)e->v[2]));
      r->SetAngle(RE::NiPoint3((float)e->v[3], (float)e->v[4], (float)e->v[5]));
      r->SetScale((float)e->v[6]);
      r->Enable(false);   // its 3D and collision made again where it now stands
    };
    if (e->op == "place") {
      auto* base = RE::TESForm::LookupByID<RE::TESBoundObject>((RE::FormID)e->form);
      auto r = base && p ? p->PlaceObjectAtMe(base, false) : nullptr;
      if (!r) { out << "no base: " << line << "\n"; continue; }
      put(r.get());
      out << "placed " << std::hex << r->GetFormID() << std::dec << ": " << line << "\n";
    } else {
      auto* r = RE::TESForm::LookupByID<RE::TESObjectREFR>((RE::FormID)e->form);
      if (!r) { out << "no ref: " << line << "\n"; continue; }
      if (e->op == "off") r->Disable();
      else if (e->op == "on") r->Enable(false);
      else put(r);
      out << "done: " << line << "\n";
    }
    ++ok;
  }
  out << ok << " of " << n << " applied\n";
}

void Apply(const Command& c) {
  auto* p = RE::PlayerCharacter::GetSingleton();
  if (!p) return;
  if (c.pos) {
    RE::NiPoint3 at((float)(*c.pos)[0], (float)(*c.pos)[1], (float)(*c.pos)[2]);
    if (c.drop) {  // seat on the first surface under the point: a deck or a floor, else the ground
      RE::NiPoint3 down(at.x, at.y, at.z - 8000.f);
      if (auto f = Ray(at, down)) at.z = at.z + (down.z - at.z) * *f + 4.f;
    }
    p->SetPosition(at, true);
  }
  if (c.angle) {
    constexpr float R = std::numbers::pi_v<float> / 180.f;
    p->SetAngle(RE::NiPoint3((float)(*c.angle)[0] * R, 0.f, (float)(*c.angle)[1] * R));
  }
  if (c.hour)
    if (auto* cal = RE::Calendar::GetSingleton(); cal && cal->gameHour) cal->gameHour->value = (float)*c.hour;
  if (c.edits) ApplyEdits();
  if (!c.stages.empty()) askStages = c.stages;
  if (!c.items.empty()) askItems = c.items;
  if (!c.avs.empty()) askAvs = c.avs;
  if (!c.ref.empty()) {
    query = c.ref; queryId = 0;
    if (c.ref == "selected") { if (auto r = RE::Console::GetSelectedRef()) queryId = r->GetFormID(); }
    else queryId = (RE::FormID)std::stoul(c.ref, nullptr, 16);
  }
  if (auto* cam = RE::PlayerCamera::GetSingleton()) {
    if (c.view == "first") cam->ForceFirstPerson();
    else if (c.view == "third") cam->ForceThirdPerson();
  }
  applied = c.id;
}

void Tick() {
  if (std::ifstream in(DIR / "hand-cmd.txt"); in) {
    std::string text((std::istreambuf_iterator<char>(in)), {});
    if (auto c = parse(text); c && c->id != applied) Apply(*c);
  }
  auto* p = RE::PlayerCharacter::GetSingleton();
  auto* ui = RE::UI::GetSingleton();
  if (!p || !ui) return;
  Sample s;
  s.t = std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
  auto pos = p->GetPosition();
  s.pos[0] = pos.x; s.pos[1] = pos.y; s.pos[2] = pos.z;
  constexpr double D = 180.0 / std::numbers::pi;
  s.angle_x = p->GetAngleX() * D; s.angle_z = p->GetAngleZ() * D;
  s.cell = Key(p->GetParentCell());
  s.worldspace = Key(p->GetWorldspace());
  if (auto* cal = RE::Calendar::GetSingleton()) { s.hour = cal->GetHour(); s.days = cal->GetDaysPassed(); }
  if (auto* sky = RE::Sky::GetSingleton()) s.weather = Key(sky->currentWeather);
  s.loading = ui->IsMenuOpen(RE::LoadingMenu::MENU_NAME);
  s.console = ui->IsMenuOpen(RE::Console::MENU_NAME);
  s.menu = ui->GameIsPaused();
  s.dialogue = ui->IsMenuOpen(RE::DialogueMenu::MENU_NAME);
  s.map = ui->IsMenuOpen(RE::MapMenu::MENU_NAME);
  s.race_menu = ui->IsMenuOpen(RE::RaceSexMenu::MENU_NAME);
  s.has3d = p->Get3D() != nullptr;
  s.cells_attached = true;
  // the exterior grid only counts outdoors: indoors it keeps the last exterior's cells, detached, for good (an
  // interior never settled and every wait in a room ran out at its cap); indoors the one cell is the player's own
  auto* here = p->GetParentCell();
  if (here && !here->IsExteriorCell()) s.cells_attached = here->IsAttached();
  else if (auto* tes = RE::TES::GetSingleton(); tes && tes->gridCells) {
    auto* g = tes->gridCells;
    for (std::uint32_t i = 0; i < g->length * g->length; ++i)
      if (auto* cell = g->cells[i]; cell && !cell->IsAttached()) s.cells_attached = false;
  }
  RE::NiPoint3 eye = pos + RE::NiPoint3(0, 0, 120);
  if (auto* root = p->Get3D(); root)
    if (auto* head = root->GetObjectByName("NPC Head [Head]"sv)) eye = head->world.translate;
  s.eye[0] = eye.x; s.eye[1] = eye.y; s.eye[2] = eye.z;
  if (auto* cam = RE::PlayerCamera::GetSingleton(); cam && cam->cameraRoot) {
    s.first_person = cam->IsInFirstPerson();
    auto c = cam->cameraRoot->world.translate;
    s.cam[0] = c.x; s.cam[1] = c.y; s.cam[2] = c.z;
    if (!s.first_person && Ray(eye, c)) s.eye_to_cam_blocked = true;
    const RE::NiPoint3 dirs[6] = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};
    for (auto& d : dirs) if (Ray(c, c + d * (float)CLOSE)) ++s.close_hits;
  }
  if (auto* cell = p->GetParentCell()) {
    s.cell_owner = Key(cell->GetOwner());
    if (auto* m = cell->extraList.GetByType<RE::ExtraCellMusicType>()) s.cell_music = Key(m->type);
    if (auto* a = cell->extraList.GetByType<RE::ExtraCellAcousticSpace>()) s.acoustic = Key(a->space);
  }
  s.music = Music();
  std::tie(s.music_track, s.music_can) = MusicTrack();
  if (!query.empty()) {
    s.ref = query + (queryId ? " " + Key(RE::TESForm::LookupByID(queryId)) : "");
    if (auto* r = queryId ? RE::TESForm::LookupByID<RE::TESObjectREFR>(queryId) : nullptr) {
      s.ref_found = true;
      if (auto* lk = r->GetLock()) { s.ref_locked = lk->IsLocked(); s.ref_lock = s.ref_locked ? (int)r->GetLockLevel() : -1; }
      s.ref_owner = Key(r->GetOwner());
      if (auto* rc = r->GetParentCell()) s.ref_cell_owner = Key(rc->GetOwner());
    }
  }
  // the crosshair's reference; when its event names none (actors, skinned pieces), the console's selected reference
  auto r = pointed.get();
  if (!r) { r = RE::Console::GetSelectedRef(); s.pointer_picked = static_cast<bool>(r); }
  if (r) { s.pointer = Key(r.get()); s.pointer_base = Key(r->GetBaseObject()); }
  // the prompt the crosshair shows, worded as the game words it (the same call the HUD makes); none on a console pick
  s.crosshair.clear();
  if (auto cr = pointed.get(); cr && cr->GetBaseObject()) {
    RE::BSString text;
    if (cr->GetBaseObject()->GetActivateText(cr.get(), text) && text.c_str()) s.crosshair = text.c_str();
  }
  if (tick++ % 8 == 0) { people = People(p); spawners = Spawners(p); }   // every two seconds
  for (auto& e : askStages) {
    auto* q = RE::TESForm::LookupByEditorID<RE::TESQuest>(e);
    s.stages.emplace_back(e, q ? (int)q->GetCurrentStageID() : -1);
  }
  if (!askItems.empty()) {
    auto counts = p->GetInventoryCounts();
    for (auto& h : askItems) {
      auto* f = RE::TESForm::LookupByID<RE::TESBoundObject>((RE::FormID)std::stoul(h, nullptr, 16));
      auto it = f ? counts.find(f) : counts.end();
      s.items.emplace_back(h, !f ? -1 : it == counts.end() ? 0 : (int)it->second);
    }
  }
  if (auto* avl = RE::ActorValueList::GetSingleton())
    for (auto& n : askAvs) {
      auto av = avl->LookupActorValueByName(n.c_str());
      s.avs.emplace_back(n, av == RE::ActorValue::kNone ? -1 : (int)p->AsActorValueOwner()->GetActorValue(av));
    }
  s.people = people;
  s.spawners = spawners;
  s.done = applied;
  bool ok = settle.feed(s, applied);
  auto tmp = DIR / "hand-state.tmp";
  { std::ofstream out(tmp, std::ios::trunc); out << json(s, ok) << "\n"; }
  std::error_code ec;
  fs::rename(tmp, DIR / "hand-state.json", ec);
}

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  // the off switch, read at the game's start: C:/argonia/logs/hand-off present = no crosshair sink, no task queue,
  // no actor scan and no state file (a reading of the game's memory with the hand plugin idle)
  std::error_code ec;
  if (fs::exists(DIR / "hand-off", ec)) return true;
  static Crosshair crosshair;
  if (auto* src = SKSE::GetCrosshairRefEventSource()) src->AddEventSink(&crosshair);
  std::thread([] {
    for (;;) {
      std::this_thread::sleep_for(std::chrono::milliseconds(250));
      SKSE::GetTaskInterface()->AddTask([] { Tick(); });
    }
  }).detach();
  return true;
}
