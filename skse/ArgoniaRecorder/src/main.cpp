// ArgoniaRecorder: the game side of the proving ground's recorder (docs/design/block-test.md).
// Reads every station file in Data/SKSE/Plugins/ArgoniaRecorder/, and on a new game walks each station whose quest
// is running: four times a second a task on the main thread reads the state each check names, core/recorder.h
// decides, the owner sees the step and PASS or FAIL as a notification and a message box, and every line goes to
// Saves/ArgoniaProof-<station>-<utc>.log, which the Saves sync carries to the pool. Written fresh against
// CommonLibSSE-NG (DevBench's idea of a state bridge, none of its code). Built on Windows at the deploy.
#include "pch.h"

#include <atomic>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <map>
#include <thread>

#include "recorder.h"

namespace fs = std::filesystem;
using namespace argonia::recorder;

namespace {

RE::TESQuest* QuestOf(const std::string& edid);

RE::TESForm* FormOf(const std::string& key) {  // "XXXXXX:Plugin.esp", or "alias:<quest>:<alias>" for a quest's ref
  if (key.rfind("alias:", 0) == 0) {
    auto second = key.find(':', 6);
    auto* q = second == std::string::npos ? nullptr : QuestOf(key.substr(6, second - 6));
    if (!q) return nullptr;
    for (auto* al : q->aliases)
      if (al && al->aliasName == key.substr(second + 1).c_str())
        if (auto* ra = skyrim_cast<RE::BGSRefAlias*>(al)) return ra->GetReference();
    return nullptr;
  }
  auto colon = key.find(':');
  if (colon == std::string::npos) return nullptr;
  auto id = static_cast<RE::FormID>(std::stoul(key.substr(0, colon), nullptr, 16));
  return RE::TESDataHandler::GetSingleton()->LookupForm(id, key.substr(colon + 1));
}

std::string KeyOf(const RE::TESForm* f) {
  if (!f) return "";
  auto* file = f->GetFile(0);
  char buf[16];
  std::snprintf(buf, sizeof buf, "%06X", f->GetLocalFormID());
  return std::string(buf) + ":" + (file ? std::string(file->GetFilename()) : "?");
}

RE::TESQuest* QuestOf(const std::string& edid) { return RE::TESForm::LookupByEditorID<RE::TESQuest>(edid); }

// a stage is done as the game itself says it, by its GetStageDone condition (the console's getstagedone): the quest's
// own stage lists do not hold every stage the game counts as done (a stage set from an alias's script or a scene)
bool StageDone(RE::TESQuest* q, std::uint16_t stage) {
  RE::TESConditionItem c;
  c.data.object = RE::CONDITIONITEMOBJECT::kSelf;
  c.data.functionData.function = RE::FUNCTION_DATA::FunctionID::kGetStageDone;
  c.data.functionData.params[0] = q;
  c.data.functionData.params[1] = reinterpret_cast<void*>(static_cast<std::uintptr_t>(stage));
  c.data.flags.opCode = RE::CONDITION_ITEM_DATA::OpCode::kEqualTo;
  c.data.comparisonValue.f = 1.0f;
  auto* player = RE::PlayerCharacter::GetSingleton();
  RE::ConditionCheckParams params(player, player);
  return c.IsTrue(params);
}

std::string ReadState(const Check& c) {
  const auto& a = c.args;
  switch (c.kind) {
    case Kind::Stage: {
      auto* q = QuestOf(a[0]);
      return q ? std::to_string(q->GetCurrentStageID()) : "no quest";
    }
    case Kind::Done: {
      auto* q = QuestOf(a[0]);
      return q && StageDone(q, static_cast<std::uint16_t>(std::stoi(a[1]))) ? "done" : "not done";
    }
    case Kind::Objective: {
      auto* q = QuestOf(a[0]);
      if (!q) return "no quest";
      for (auto* o : q->objectives) {
        if (o && o->index == std::stoi(a[1])) {
          using S = RE::QUEST_OBJECTIVE_STATE;
          auto s = o->state.get();
          return s == S::kCompleted || s == S::kCompletedDisplayed ? "completed"
                 : s == S::kDisplayed                              ? "shown"
                                                                   : "hidden";
        }
      }
      return "no such objective";
    }
    case Kind::Alias: {
      auto* q = QuestOf(a[0]);
      if (!q) return "no quest";
      for (auto* al : q->aliases) {
        if (al && al->aliasName == a[1].c_str()) {
          auto* ra = skyrim_cast<RE::BGSRefAlias*>(al);
          auto* r = ra ? ra->GetReference() : nullptr;
          return r ? KeyOf(r) : "empty";
        }
      }
      return "no such alias";
    }
    case Kind::Items: {
      RE::TESObjectREFR* who = a[0] == "player" ? RE::PlayerCharacter::GetSingleton() : FormOf(a[0])->As<RE::TESObjectREFR>();
      auto* item = FormOf(a[1]);
      if (!who || !item) return "not found";
      auto inv = who->GetInventory([item](RE::TESBoundObject& o) { return &o == item; });
      std::int32_t n = 0;
      for (auto& [obj, data] : inv) n += data.first;
      return std::to_string(n);
    }
    case Kind::Package: {
      auto* ref = FormOf(a[0]);
      auto* actor = ref ? ref->As<RE::Actor>() : nullptr;
      return actor ? KeyOf(actor->GetCurrentPackage()) : "not found";
    }
    case Kind::Spell: {
      auto* sp = FormOf(a[0]);
      auto* spell = sp ? sp->As<RE::SpellItem>() : nullptr;
      return spell && RE::PlayerCharacter::GetSingleton()->HasSpell(spell) ? "known" : "unknown";
    }
    case Kind::Enabled: {
      auto* ref = FormOf(a[0]);
      auto* r = ref ? ref->As<RE::TESObjectREFR>() : nullptr;
      return r && !r->IsDisabled() ? "yes" : "no";
    }
    case Kind::Quest: {
      auto* q = QuestOf(a[0]);
      if (!q) return "no quest";
      // a failed ending (a log entry flagged Fail Quest) also completes the quest: the failed flag says which it was
      if (q->data.flags.any(RE::QuestFlag::kFailed)) return "failed";
      if (q->IsCompleted()) return "completed";
      if (q->IsRunning()) return "running";
      return q->IsStopped() ? "stopped" : "stopped";
    }
  }
  return "";
}

struct Recorder {
  std::vector<Station> stations;
  std::map<std::string, Walk> walks;  // by station id, from the first moment its quest runs
  std::map<std::string, std::string> shown;
  std::string stamp;
  std::atomic<bool> armed{false};
  PlayClock clock;  // the walk's seconds of play: still while a menu pauses the game

  void Load() {
    for (auto& e : fs::directory_iterator("Data/SKSE/Plugins/ArgoniaRecorder")) {
      if (e.path().extension() != ".txt") continue;
      std::ifstream in(e.path());
      std::string text((std::istreambuf_iterator<char>(in)), {});
      auto p = parse(text);
      if (p.errors.empty()) stations.push_back(std::move(p.station));
      else for (auto& err : p.errors) SKSE::log::error("{}: {}", e.path().filename().string(), err);
    }
  }

  fs::path LogPath(const std::string& id) const {
    auto docs = fs::path(std::getenv("USERPROFILE")) / "Documents/My Games/Skyrim Special Edition/Saves";
    return docs / log_name(id, stamp);
  }

  void Tick() {
    if (!armed) return;
    auto real = std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
    bool paused = RE::UI::GetSingleton()->GameIsPaused();
    auto secs = clock.advance(real, paused);
    if (paused) return;  // nothing is read or judged under a menu: a stage's fragment may be waiting on it
    for (auto& s : stations) {
      auto* q = QuestOf(s.quest);
      if (!q || !q->IsRunning()) { if (!walks.contains(s.id)) continue; }
      auto [it, fresh] = walks.try_emplace(s.id, s);
      auto& w = it->second;
      auto before = w.lines().size();
      auto st = w.tick(secs, ReadState);
      if (w.lines().size() != before) {
        std::ofstream out(LogPath(s.id), std::ios::app);
        for (auto i = before; i < w.lines().size(); ++i) out << w.lines()[i] << "\n";
      }
      auto b = w.banner();
      if (shown[s.id] != b) {
        shown[s.id] = b;
        RE::SendHUDMessage::ShowHUDMessage(b.c_str());
        if (st == Status::Pass || st == Status::Fail) RE::DebugMessageBox(b.c_str());
      }
      // a station walked again (its keeper's "Again" line restarts the quest at its first stage) is a new walk
      if ((st == Status::Pass || st == Status::Fail) && q && q->IsRunning() && q->GetCurrentStageID() < 10)
        walks.erase(s.id);
    }
  }
} g;

void OnMessage(SKSE::MessagingInterface::Message* m) {
  if (m->type == SKSE::MessagingInterface::kDataLoaded) g.Load();
  if (m->type == SKSE::MessagingInterface::kNewGame) {  // the walk is always on a new game
    auto t = std::time(nullptr);
    char buf[32];
    std::strftime(buf, sizeof buf, "%Y%m%dT%H%M%SZ", std::gmtime(&t));
    g.stamp = buf;
    g.walks.clear();
    g.clock = {};
    g.armed = true;
  }
  if (m->type == SKSE::MessagingInterface::kPostLoadGame) {
    g.armed = false;  // a loaded save may hold old script instances: no proof is recorded on it
    RE::SendHUDMessage::ShowHUDMessage("Proving ground: records only on a new game.");
  }
}

}  // namespace

SKSEPluginLoad(const SKSE::LoadInterface* skse) {
  SKSE::Init(skse);
  if (!SKSE::GetMessagingInterface()->RegisterListener(OnMessage)) return false;
  std::thread([] {
    for (;;) {
      std::this_thread::sleep_for(std::chrono::milliseconds(250));
      SKSE::GetTaskInterface()->AddTask([] { g.Tick(); });
    }
  }).detach();
  return true;
}
