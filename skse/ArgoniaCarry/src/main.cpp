// ArgoniaCarry: the owner's playthrough carried onto a new game (docs/design/save-carry.md).
//   capture   Data/SKSE/Plugins/ArgoniaCarry/capture present when a save is loaded (a COPY of his, in the machine's own
//             saves folder): the live game's state is written to My Games/Skyrim Special Edition/ArgoniaCarry/ArgoniaCarry-<utc>.json in the shape
//             tools/savecarry/carry.py reads, and the trigger is deleted, so a later load captures nothing.
//   apply     Data/SKSE/Plugins/ArgoniaCarry/apply.txt present on a new game or a load: once the player stands in the
//             world, its lines run one a tick at the pace its waits set (core/carry.h Runner): console lines as the
//             console runs them, native lines by the plugin (tempering, enchantments, map markers, the face); then every
//             expect is read back, PASS or FAIL, into that folder's ArgoniaCarry-apply-<utc>.log, and apply.txt becomes
//             apply.done.txt. The file's own last line saves the game under a new name; his saves are never written.
// No address, hook or offset: forms, the player, the console's script compiler and the messaging interface only.
#include "pch.h"

#include <chrono>
#include <cmath>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <numbers>
#include <thread>

#include "carry.h"

namespace fs = std::filesystem;
using namespace argonia::carry;

namespace {

const fs::path DIR = "Data/SKSE/Plugins/ArgoniaCarry";

// its own folder beside the game's save folders: never his Saves, which the saves sync carries
fs::path SavesDir() {
  auto d = fs::path(std::getenv("USERPROFILE")) / "Documents/My Games/Skyrim Special Edition/ArgoniaCarry";
  std::error_code ec;
  fs::create_directories(d, ec);
  return d;
}

std::string Stamp() {
  auto t = std::time(nullptr);
  char buf[32];
  std::strftime(buf, sizeof buf, "%Y%m%dT%H%M%SZ", std::gmtime(&t));
  return buf;
}

std::string KeyOf(const RE::TESForm* f) {
  if (!f) return "";
  auto* file = f->GetFile(0);
  char buf[16];
  std::snprintf(buf, sizeof buf, "%06X", f->GetLocalFormID());
  return std::string(buf) + ":" + (file ? std::string(file->GetFilename()) : "?");
}

RE::TESForm* FormOf(const std::string& key) {
  auto colon = key.find(':');
  if (colon == std::string::npos) return nullptr;
  auto id = static_cast<RE::FormID>(std::stoul(key.substr(0, colon), nullptr, 16));
  return RE::TESDataHandler::GetSingleton()->LookupForm(id, key.substr(colon + 1));
}

void Log(const fs::path& p, const std::string& s) {
  std::ofstream(p, std::ios::app) << s << "\n";
  SKSE::log::info("{}", s);
}

// ---- capture -----------------------------------------------------------------------------------------------------

void CaptureItems(Json& j, RE::PlayerCharacter* p) {
  j.key("inventory").open('[');
  auto inv = p->GetInventory();
  for (auto& [obj, data] : inv) {
    auto& [count, entry] = data;
    if (!obj || count <= 0) continue;
    std::int32_t plain = count;
    if (entry && entry->extraLists) {
      for (auto* xl : *entry->extraLists) {   // each stack with its own extra data: tempered, enchanted or worn
        if (!xl) continue;
        auto n = static_cast<std::int32_t>(xl->GetCount());
        auto* health = xl->GetByType<RE::ExtraHealth>();
        auto* ench = xl->GetByType<RE::ExtraEnchantment>();
        bool worn = xl->HasType(RE::ExtraDataType::kWorn) || xl->HasType(RE::ExtraDataType::kWornLeft);
        if (!health && !ench && !worn) continue;
        plain -= n;
        j.open('{').key("form").str(KeyOf(obj)).key("count").num(n).key("equipped").boolean(worn);
        if (health) j.key("temper").num(health->health);
        if (ench && ench->enchantment) {
          auto* e = ench->enchantment;
          if (e->GetFile(0)) j.key("enchant").str(KeyOf(e));
          else {   // made by the player: its effects, made again on apply
            j.key("enchant_effects").open('[');
            for (auto* ef : e->effects)
              if (ef && ef->baseEffect)
                j.open('{').key("effect").str(KeyOf(ef->baseEffect)).key("magnitude").num(ef->effectItem.magnitude)
                 .key("area").num(ef->effectItem.area).key("duration").num(ef->effectItem.duration).close('}');
            j.close(']').key("enchant_kind").str(obj->Is(RE::FormType::Weapon) ? "weapon" : "armor");
          }
          j.key("charge").num(ench->charge);
        }
        j.close('}');
      }
    }
    if (plain > 0) j.open('{').key("form").str(KeyOf(obj)).key("count").num(plain).close('}');
  }
  j.close(']');
}

void CaptureQuests(Json& j) {
  j.key("quests").open('[');
  for (auto* q : RE::TESDataHandler::GetSingleton()->GetFormArray<RE::TESQuest>()) {
    if (!q) continue;
    auto stage = q->GetCurrentStageID();
    bool done = q->IsCompleted();
    if (stage == 0 && !done && !q->IsRunning()) continue;
    auto edid = std::string(q->GetFormEditorID());
    if (edid.empty()) continue;   // the console's setstage needs it
    j.open('{').key("edid").str(edid).key("stage").num(stage).key("completed").boolean(done);
    std::vector<int> shown, finished;
    for (auto* o : q->objectives) {
      if (!o) continue;
      using S = RE::QUEST_OBJECTIVE_STATE;
      auto s = o->state.get();
      if (s == S::kCompleted || s == S::kCompletedDisplayed) finished.push_back(o->index);
      else if (s == S::kDisplayed) shown.push_back(o->index);
    }
    j.key("objectives_done").open('[');
    for (int i : finished) j.num(i);
    j.close(']').key("objectives_shown").open('[');
    for (int i : shown) j.num(i);
    j.close(']').close('}');
  }
  j.close(']');
}

// CommonLibSSE-NG v15.2.0's own GetTintList (src/RE/P/PlayerCharacter.cpp:182) is compiled out of the VR-enabled
// prebuilt bundle we link (#ifndef ENABLE_SKYRIM_VR, :160; PREBUILT.md:33): the same reading through the header's
// runtime-data accessor, the overlay list when set, else the base list (include/RE/P/PlayerCharacter.h:904-905, :1082).
RE::BSTArray<RE::TintMask*>* TintList(RE::PlayerCharacter* p) {
  auto& rd = p->GetPlayerRuntimeData();
  return rd.overlayTintMasks ? rd.overlayTintMasks : &rd.tintMasks;
}

void CaptureFace(Json& j, RE::PlayerCharacter* p) {
  auto* npc = p->GetActorBase();
  j.key("face").open('{');
  if (npc) {
    j.key("headparts").open('[');
    for (std::int8_t i = 0; npc->headParts && i < npc->numHeadParts; ++i)
      if (npc->headParts[i]) j.str(KeyOf(npc->headParts[i]));
    j.close(']');
    if (npc->faceData) {
      j.key("morphs").open('[');
      for (float m : npc->faceData->morphs) j.num(m);
      j.close(']').key("parts").open('[');
      for (auto v : npc->faceData->parts) j.num(v);
      j.close(']');
    }
    if (npc->headRelatedData && npc->headRelatedData->hairColor) j.key("haircolor").str(KeyOf(npc->headRelatedData->hairColor));
    j.key("weight").num(npc->weight);
  }
  j.key("tints").open('[');
  if (auto* tints = TintList(p))
    for (auto* t : *tints)
      if (t) j.open('{').key("type").num(static_cast<int>(t->type.get())).key("r").num(t->color.red).key("g").num(t->color.green)
             .key("b").num(t->color.blue).key("alpha").num(t->alpha).close('}');
  j.close(']').close('}');
}

void CaptureWorld(Json& j) {
  std::vector<std::string> dead, markers;
  {
    auto [forms, lock] = RE::TESForm::GetAllForms();
    RE::BSReadLockGuard guard{ lock.get() };
    for (auto& [id, f] : *forms) {
      auto* ref = f ? f->As<RE::TESObjectREFR>() : nullptr;
      if (!ref || ref->IsPlayerRef()) continue;
      if (auto* a = ref->As<RE::Actor>(); a && a->IsDead()) dead.push_back(KeyOf(a));
      if (auto* xm = ref->extraList.GetByType<RE::ExtraMapMarker>(); xm && xm->mapData &&
          xm->mapData->flags.any(RE::MapMarkerData::Flag::kVisible))
        markers.push_back(KeyOf(ref));
    }
  }
  j.key("world").open('{').key("dead").open('[');
  for (auto& d : dead) j.str(d);
  j.close(']');
  if (auto* cal = RE::Calendar::GetSingleton()) j.key("days_passed").num(cal->GetDaysPassed()).key("hour").num(cal->GetHour());
  j.close('}');
  j.key("native").open('{').key("markers").open('[');
  for (auto& m : markers) j.str(m);
  j.close(']');
}

void Capture() {
  auto* p = RE::PlayerCharacter::GetSingleton();
  if (!p) return;
  Json j;
  j.open('{').key("schema").num(1).key("source_save").str("loaded copy");
  j.key("player").open('{').key("name").str(p->GetName()).key("race").str(KeyOf(p->GetRace()))
   .key("race_edid").str(p->GetRace() ? p->GetRace()->GetFormEditorID() : "");
  auto* npc = p->GetActorBase();
  j.key("sex").str(npc && npc->GetSex() == RE::SEX::kFemale ? "female" : "male").key("level").num(p->GetLevel());
  auto* avl = RE::ActorValueList::GetSingleton();
  auto avs = [&](const char* k, const std::vector<std::string>& names) {
    j.key(k).open('{');
    for (auto& n : names) {
      auto av = avl->LookupActorValueByName(n.c_str());
      if (av != RE::ActorValue::kNone) j.key(n).num(p->AsActorValueOwner()->GetBaseActorValue(av));
    }
    j.close('}');
  };
  avs("skills", skill_names());
  avs("attributes", attribute_names());
  j.key("perks").open('[');
  for (auto* perk : RE::TESDataHandler::GetSingleton()->GetFormArray<RE::BGSPerk>())
    if (perk && p->HasPerk(perk)) j.str(KeyOf(perk));
  j.close(']').key("spells").open('[');
  for (auto* sp : RE::TESDataHandler::GetSingleton()->GetFormArray<RE::SpellItem>()) {
    if (!sp || !p->HasSpell(sp)) continue;
    auto t = sp->GetSpellType();
    using T = RE::MagicSystem::SpellType;
    if (t == T::kSpell || t == T::kLesserPower || t == T::kPower || t == T::kVoicePower) j.str(KeyOf(sp));
  }
  j.close(']').close('}');
  CaptureQuests(j);
  CaptureItems(j, p);
  CaptureWorld(j);   // closes "world", opens "native" with its markers
  CaptureFace(j, p);
  j.close('}');      // native
  auto* cell = p->GetParentCell();
  auto pos = p->GetPosition();
  j.key("location").open('{');
  if (cell && cell->IsInteriorCell()) j.key("cell").str(KeyOf(cell)).key("cell_edid").str(cell->GetFormEditorID());
  else if (auto* ws = p->GetWorldspace()) {
    j.key("worldspace").str(KeyOf(ws)).key("worldspace_edid").str(ws->GetFormEditorID());
    if (cell && cell->IsExteriorCell()) {
      auto* c = cell->GetCoordinates();
      if (c) j.key("cx").num(c->cellX).key("cy").num(c->cellY);
    }
  }
  constexpr double D = 180.0 / std::numbers::pi;
  j.key("x").num(pos.x).key("y").num(pos.y).key("z").num(pos.z).key("angle").num(p->GetAngleZ() * D).close('}');
  j.close('}');
  auto out = SavesDir() / ("ArgoniaCarry-" + Stamp() + ".json");
  std::ofstream(out) << j.text() << "\n";
  RE::SendHUDMessage::ShowHUDMessage("Argonia: your playthrough is written down.");
  SKSE::log::info("capture written: {}", out.string());
}

// ---- apply -------------------------------------------------------------------------------------------------------

void RunConsole(const std::string& line) {
  auto* factory = RE::IFormFactory::GetConcreteFormFactoryByType<RE::Script>();
  auto* script = factory ? factory->Create() : nullptr;
  if (!script) return;
  script->SetCommand(line);
  script->CompileAndRun(nullptr);
  delete script;
}

RE::InventoryEntryData* EntryOf(RE::PlayerCharacter* p, RE::TESBoundObject* base) {
  auto* changes = p->GetInventoryChanges();
  if (!changes || !changes->entryList) return nullptr;
  for (auto* e : *changes->entryList)
    if (e && e->object == base) return e;
  return nullptr;
}

// a stack of one that lacks this kind of extra data yet (a tempered sword's stack takes its enchantment too), made
// when the entry holds none
RE::ExtraDataList* PlainStack(RE::InventoryEntryData* e, RE::ExtraDataType kind) {
  if (e->extraLists)
    for (auto* xl : *e->extraLists)
      if (xl && !xl->HasType(kind)) return xl;
  auto* xl = new RE::ExtraDataList();
  e->AddExtraList(xl);
  return xl;
}

std::string Native(const Line& l) {
  auto* p = RE::PlayerCharacter::GetSingleton();
  const auto& a = l.args;
  auto* npc = p ? p->GetActorBase() : nullptr;
  if (l.verb == "temper" && a.size() == 2) {
    auto* base = FormOf(a[0]);
    auto* e = base ? EntryOf(p, base->As<RE::TESBoundObject>()) : nullptr;
    if (!e) return "no item";
    PlainStack(e, RE::ExtraDataType::kHealth)->Add(new RE::ExtraHealth(std::stof(a[1])));
    return "done";
  }
  if ((l.verb == "enchant" || l.verb == "newenchant") && a.size() >= 3) {
    auto* base = FormOf(a[0]);
    auto* e = base ? EntryOf(p, base->As<RE::TESBoundObject>()) : nullptr;
    if (!e) return "no item";
    RE::EnchantmentItem* ench = nullptr;
    if (l.verb == "enchant") ench = FormOf(a[1]) ? FormOf(a[1])->As<RE::EnchantmentItem>() : nullptr;
    else {   // @newenchant ITEM weapon|armor CHARGE EFFECT:MAG:AREA:DUR ...
      RE::BSTArray<RE::Effect> effects;
      for (std::size_t k = 3; k < a.size(); ++k) {
        auto w = a[k];
        std::vector<std::string> f;
        for (std::size_t s = 0, c; s <= w.size(); s = c + 1) { c = w.find('|', s); if (c == std::string::npos) c = w.size(); f.push_back(w.substr(s, c - s)); }
        if (f.size() != 4) continue;
        RE::Effect ef;
        ef.baseEffect = FormOf(f[0]) ? FormOf(f[0])->As<RE::EffectSetting>() : nullptr;
        ef.effectItem.magnitude = std::stof(f[1]);
        ef.effectItem.area = std::stoi(f[2]);
        ef.effectItem.duration = std::stoi(f[3]);
        if (ef.baseEffect) effects.push_back(ef);
      }
      auto* made = RE::BGSCreatedObjectManager::GetSingleton();
      ench = !made || effects.empty() ? nullptr
             : a[1] == "weapon" ? made->AddWeaponEnchantment(effects) : made->AddArmorEnchantment(effects);
    }
    if (!ench) return "no enchantment";
    auto charge = static_cast<std::uint16_t>(std::stof(a[2]));
    PlainStack(e, RE::ExtraDataType::kEnchantment)->Add(new RE::ExtraEnchantment(ench, charge, false));
    return "done";
  }
  if (l.verb == "marker" && a.size() == 1) {
    auto* f = FormOf(a[0]);
    auto* ref = f ? f->As<RE::TESObjectREFR>() : nullptr;
    auto* xm = ref ? ref->extraList.GetByType<RE::ExtraMapMarker>() : nullptr;
    if (!xm || !xm->mapData) return "no marker";
    xm->mapData->SetVisible(true);
    xm->mapData->flags.set(RE::MapMarkerData::Flag::kCanTravelTo);
    return "done";
  }
  if (l.verb == "headpart" && a.size() == 1 && npc) {
    auto* f = FormOf(a[0]);
    auto* hp = f ? f->As<RE::BGSHeadPart>() : nullptr;
    if (!hp) return "no head part";
    npc->ChangeHeadPart(hp);
    return "done";
  }
  if (l.verb == "morph" && a.size() == 2 && npc && npc->faceData) {
    auto i = std::stoul(a[0]);
    if (i >= std::size(npc->faceData->morphs)) return "no such morph";
    npc->faceData->morphs[i] = std::stof(a[1]);
    return "done";
  }
  if (l.verb == "part" && a.size() == 2 && npc && npc->faceData) {
    auto i = std::stoul(a[0]);
    if (i >= std::size(npc->faceData->parts)) return "no such part";
    npc->faceData->parts[i] = static_cast<std::uint32_t>(std::stoul(a[1]));
    return "done";
  }
  if (l.verb == "tint" && a.size() == 6) {   // @tint INDEX TYPE R G B ALPHA
    auto* tints = TintList(p);
    auto i = std::stoul(a[0]);
    if (!tints || i >= tints->size() || !(*tints)[i]) return "no such tint";
    auto* t = (*tints)[i];
    t->color.red = static_cast<std::uint8_t>(std::stoul(a[2]));
    t->color.green = static_cast<std::uint8_t>(std::stoul(a[3]));
    t->color.blue = static_cast<std::uint8_t>(std::stoul(a[4]));
    t->alpha = std::stof(a[5]);
    return "done";
  }
  if (l.verb == "haircolor" && a.size() == 1 && npc && npc->headRelatedData) {
    auto* f = FormOf(a[0]);
    npc->headRelatedData->hairColor = f ? f->As<RE::BGSColorForm>() : nullptr;
    return "done";
  }
  if (l.verb == "weight" && a.size() == 1 && npc) {
    npc->weight = std::stof(a[0]);
    return "done";
  }
  if (l.verb == "face3d" && p) {   // after the face's lines: the player's head made again from them
    p->UpdateSkinColor();
    p->UpdateHairColor();
    p->DoReset3D(true);
    return "done";
  }
  return "unknown native line";
}

std::string Read(const Line& l) {
  auto* p = RE::PlayerCharacter::GetSingleton();
  const auto& a = l.args;
  if (l.verb == "stage" && !a.empty()) {
    auto* q = RE::TESForm::LookupByEditorID<RE::TESQuest>(a[0]);
    return q ? std::to_string(q->GetCurrentStageID()) : "no quest";
  }
  if (l.verb == "av" && !a.empty()) {
    auto av = RE::ActorValueList::GetSingleton()->LookupActorValueByName(a[0].c_str());
    return av == RE::ActorValue::kNone ? "no av" : std::to_string(p->AsActorValueOwner()->GetBaseActorValue(av));
  }
  if (l.verb == "items" && !a.empty()) {
    auto* f = FormOf(a[0]);
    auto counts = p->GetInventoryCounts();
    auto* b = f ? f->As<RE::TESBoundObject>() : nullptr;
    auto it = b ? counts.find(b) : counts.end();
    return std::to_string(it == counts.end() ? 0 : it->second);
  }
  if (l.verb == "perk" && !a.empty()) {
    auto* f = FormOf(a[0]);
    auto* pk = f ? f->As<RE::BGSPerk>() : nullptr;
    return pk && p->HasPerk(pk) ? "yes" : "no";
  }
  if (l.verb == "spell" && !a.empty()) {
    auto* f = FormOf(a[0]);
    auto* sp = f ? f->As<RE::SpellItem>() : nullptr;
    return sp && p->HasSpell(sp) ? "yes" : "no";
  }
  if (l.verb == "level") return std::to_string(p->GetLevel());
  if (l.verb == "pos") {
    auto pos = p->GetPosition();
    return std::to_string(pos.x) + " " + std::to_string(pos.y) + " " + std::to_string(pos.z);
  }
  return "unknown expect";
}

struct Apply {
  std::unique_ptr<Runner> run;
  fs::path log;
  double secs = 0;
  bool finished = false;

  void Start() {
    std::ifstream in(DIR / "apply.txt");
    if (!in) return;
    std::string text((std::istreambuf_iterator<char>(in)), {});
    run = std::make_unique<Runner>(parse(text));
    log = SavesDir() / ("ArgoniaCarry-apply-" + Stamp() + ".log");
    secs = 0;
    finished = false;
    Log(log, "apply: started");
  }

  void Tick(double dt) {
    if (!run || finished) return;
    auto* p = RE::PlayerCharacter::GetSingleton();
    auto* ui = RE::UI::GetSingleton();
    if (!p || !ui || !p->Get3D() || ui->GameIsPaused() || ui->IsMenuOpen(RE::LoadingMenu::MENU_NAME)) return;
    secs += dt;
    if (auto l = run->next(secs)) {
      if (l->kind == Kind::console) {
        std::string miss;
        auto line = substitute(l->text, [](const std::string& k) -> std::optional<std::string> {
          auto* f = FormOf(k);
          if (!f) return std::nullopt;
          char b[16];
          std::snprintf(b, sizeof b, "%08X", f->GetFormID());
          return std::string(b);
        }, &miss);
        if (line) { RunConsole(*line); Log(log, "ran    " + *line); }
        else Log(log, "FAIL   " + l->text + " | no form " + miss);
      }
      else if (l->kind == Kind::native) Log(log, "native " + l->text + " | " + Native(*l));
      else if (l->kind == Kind::comment && !l->text.empty()) Log(log, l->text);
      return;
    }
    if (!run->done(secs)) return;
    int fails = 0;
    for (auto& e : run->expects()) {
      auto v = verdict(e, Read(e));
      if (v.rfind("FAIL", 0) == 0) ++fails;
      Log(log, v);
    }
    Log(log, "apply: " + std::to_string(run->expects().size() - fails) + " of " + std::to_string(run->expects().size()) + " read back");
    std::error_code ec;
    fs::rename(DIR / "apply.txt", DIR / "apply.done.txt", ec);
    RE::DebugMessageBox(fails ? "Argonia: your playthrough is carried over, with faults (see the apply log)."
                              : "Argonia: your playthrough is carried over.");
    finished = true;
  }
} g_apply;

void OnMessage(SKSE::MessagingInterface::Message* m) {
  if (m->type == SKSE::MessagingInterface::kPostLoadGame && fs::exists(DIR / "capture")) {
    SKSE::GetTaskInterface()->AddTask([] {
      Capture();
      std::error_code ec;
      fs::remove(DIR / "capture", ec);
    });
  }
  if ((m->type == SKSE::MessagingInterface::kNewGame || m->type == SKSE::MessagingInterface::kPostLoadGame) &&
      fs::exists(DIR / "apply.txt"))
    g_apply.Start();
}

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  if (!SKSE::GetMessagingInterface()->RegisterListener(OnMessage)) return false;
  std::thread([] {
    for (;;) {
      std::this_thread::sleep_for(std::chrono::milliseconds(250));
      SKSE::GetTaskInterface()->AddTask([] { g_apply.Tick(0.25); });
    }
  }).detach();
  return true;
}
