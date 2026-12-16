// The pure logic of ArgoniaHandState (no engine types): the hand command file, the camera verdict (inside something,
// pressed against the player's own body), when the game has settled after a move, and the state line as JSON.
#pragma once

#include <cmath>
#include <cstdio>
#include <optional>
#include <cctype>
#include <sstream>
#include <string>
#include <vector>

namespace argonia::handstate {

// A command, one key=value a line, written by tools/ingame/hand.ps1 (-Cmd): the plugin applies each id once.
//   id=7  pos=x,y,z  drop=1 (seat the player on the first surface under pos, cast down from pos's z)
//   angle=ax,az (degrees: x pitch, positive looks down; z heading, 0 north, clockwise)  view=first|third
//   hour=22.5 (set the game's hour)  ref=selected|<hex form id> (read that reference's lock and owner from now on)
//   edits=1 (apply the edit file C:/argonia/logs/hand-edit.txt once: the bench's live change, tools/places/bench.py)
struct Command {
  long id = 0;
  bool edits = false;
  std::optional<std::vector<double>> pos, angle;
  std::optional<double> hour;
  bool drop = false;
  std::string view, ref;
  // a start state read back: these quests' stages (editor ids) and the player's count of these items (form ids, hex)
  std::vector<std::string> stages, items, avs;
};

inline std::vector<std::string> names(const std::string& s, bool hex) {
  std::vector<std::string> out;
  std::stringstream in(s);
  std::string tok;
  while (std::getline(in, tok, ',')) {
    if (tok.empty() || tok.size() > (hex ? 8u : 120u)) return {};
    for (char ch : tok)
      if (hex ? !std::isxdigit((unsigned char)ch) : !(std::isalnum((unsigned char)ch) || ch == '_')) return {};
    out.push_back(tok);
  }
  return out;
}

inline std::vector<double> numbers(const std::string& s) {
  std::vector<double> out;
  std::stringstream in(s);
  std::string tok;
  while (std::getline(in, tok, ',')) {
    try { out.push_back(std::stod(tok)); } catch (...) { return {}; }
  }
  return out;
}

inline std::optional<Command> parse(const std::string& text) {
  Command c;
  std::stringstream in(text);
  std::string line;
  while (std::getline(in, line)) {
    if (!line.empty() && line.back() == '\r') line.pop_back();
    auto eq = line.find('=');
    if (eq == std::string::npos) continue;
    auto k = line.substr(0, eq), v = line.substr(eq + 1);
    if (k == "id") { try { c.id = std::stol(v); } catch (...) { return std::nullopt; } }
    else if (k == "pos") { auto n = numbers(v); if (n.size() != 3) return std::nullopt; c.pos = n; }
    else if (k == "angle") { auto n = numbers(v); if (n.size() != 2) return std::nullopt; c.angle = n; }
    else if (k == "drop") c.drop = v == "1";
    else if (k == "edits") c.edits = v == "1";
    else if (k == "view") { if (v != "first" && v != "third") return std::nullopt; c.view = v; }
    else if (k == "hour") {
      try { c.hour = std::stod(v); } catch (...) { return std::nullopt; }
      if (*c.hour < 0 || *c.hour >= 24) return std::nullopt;
    }
    else if (k == "stages") { c.stages = names(v, false); if (c.stages.empty()) return std::nullopt; }
    else if (k == "items") { c.items = names(v, true); if (c.items.empty()) return std::nullopt; }
    else if (k == "avs") { c.avs = names(v, false); if (c.avs.empty()) return std::nullopt; }
    else if (k == "ref") {
      if (v != "selected" && (v.empty() || v.size() > 8 || v.find_first_not_of("0123456789abcdefABCDEF") != std::string::npos))
        return std::nullopt;
      c.ref = v;
    }
  }
  if (c.id <= 0) return std::nullopt;
  return c;
}

// One line of the edit file (the bench's live change of the running game):
//   set <ref hex> x y z rx ry rz scale     a ref put where the place files now say (angles in radians)
//   place <base hex> x y z rx ry rz scale  a new ref of this base placed so
//   off <ref hex> | on <ref hex>           a ref disabled or enabled
struct Edit {
  std::string op;
  unsigned long form = 0;
  double v[7]{0, 0, 0, 0, 0, 0, 1};
};

inline std::optional<Edit> parse_edit(const std::string& raw) {
  std::string line = raw;
  if (!line.empty() && line.back() == '\r') line.pop_back();
  std::stringstream in(line);
  Edit e;
  std::string hex;
  if (!(in >> e.op >> hex)) return std::nullopt;
  if (hex.empty() || hex.size() > 8 || hex.find_first_not_of("0123456789abcdefABCDEF") != std::string::npos) return std::nullopt;
  e.form = std::stoul(hex, nullptr, 16);
  if (e.op == "off" || e.op == "on") return e;
  if (e.op != "set" && e.op != "place") return std::nullopt;
  for (auto& x : e.v)
    if (!(in >> x)) return std::nullopt;
  if (e.v[6] <= 0) return std::nullopt;
  return e;
}

// One read of the game, filled by the plugin on the main thread.
struct Sample {
  double t = 0;                      // seconds, steady clock
  double pos[3]{}, angle_x = 0, angle_z = 0;
  double cam[3]{}, eye[3]{};         // the camera, the player's head
  bool first_person = false, loading = false, console = false, menu = false, cells_attached = false, has3d = false;
  // which menu: the dialogue and the map do not pause the game (menu stays false under them); the race menu shows the
  // player in the game's own third-person preview
  bool dialogue = false, map = false, race_menu = false;
  bool eye_to_cam_blocked = false;   // a ray from the head to the camera hits something (third person)
  int close_hits = 0;                // of six short rays out from the camera, how many hit within CLOSE
  std::string cell, worldspace, weather;
  double hour = 0;
  double days = -1;                  // the game's days passed (the calendar's), so a wait of 24 hours shows; -1 unread
  // the reference asked for by ref= (empty when none): its lock (level -1 unlocked or no lock; 0 novice .. 4 needs a
  // key) and owner, and its cell's owner; the player's cell's owner, music type and acoustic space; the music playing
  std::string ref, ref_owner, ref_cell_owner, cell_owner, cell_music, acoustic, music;
  // the playing type's current track and every track of it whose conditions hold now (";"-joined)
  std::string music_track, music_can;
  bool ref_found = false, ref_locked = false;
  int ref_lock = -1;
  long done = 0;                     // the last command id applied
  // what the crosshair rests on, as the game's own pick has it (empty when nothing): "<name> <id>" and its base
  std::string pointer, pointer_base;
  bool pointer_picked = false;       // no crosshair pick: the pointer is the console's selected reference (prid)
  // the prompt the crosshair shows, as the game words it ("Open\nThe Feather Exchange"), empty when it shows none
  std::string crosshair;
  // the people of the loaded cells: who, where, what each is doing (filled every couple of seconds)
  struct Person {
    std::string name, id, cell, package, furniture;
    double pos[3]{};
    bool sitting = false, sleeping = false, combat = false, hostile = false, dead = false;
    // the actor's base and race, its aggression and confidence actor values (-1 unread), and whether its combat target
    // is the player (a calm animal in combat with someone else is no fault)
    std::string base, race, killer;   // killer: a dead actor's killer, as the game keeps it (empty when none)
    int aggression = -1, confidence = -1;
    bool targets_player = false;
    // the current package's procedure (the engine's PACKAGE_TYPE: sleep 4, sandbox 12, dialogue 15; -1 none), the
    // scene holding the actor (empty when none) and whether its AI runs
    int procedure = -1;
    std::string scene;
    bool ai = true;
  };
  std::vector<Person> people;
  // the activator references of the attached cells within SPAWNER_RANGE of the player (critter spawners among them,
  // told apart by their base): id, base, position, enabled
  struct Spawner {
    std::string id, base;
    double pos[3]{};
    bool enabled = true;
  };
  std::vector<Spawner> spawners;
  // what a start state's read-back asked for: each quest's current stage (-1: no such quest) and each item's count
  std::vector<std::pair<std::string, int>> stages, items, avs;   // avs: the player's actor values, whole numbers
};

inline std::string pairs_json(const std::vector<std::pair<std::string, int>>& ps) {
  std::string o = "{";
  for (std::size_t i = 0; i < ps.size(); ++i)
    o += (i ? "," : "") + std::string("\"") + ps[i].first + "\":" + std::to_string(ps[i].second);
  return o + "}";
}

constexpr double SPAWNER_RANGE = 6300.0;   // 90 m (70 units a metre): the wildlife reading judges 80 m
constexpr std::size_t SPAWNER_CAP = 512;

constexpr double CLOSE = 48.0;       // a ray this short that hits: the camera is walled in on that side
constexpr int ENCLOSED = 5;          // walled in on this many of six sides: inside an object
constexpr double PRESSED = 40.0;     // third person, the camera this near the head: the game fades the body out

struct Verdict { bool inside = false, pressed = false; std::string why; };

inline double dist(const double a[3], const double b[3]) {
  return std::sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]));
}

inline Verdict camera(const Sample& s) {
  Verdict v;
  if (s.close_hits >= ENCLOSED) { v.inside = true; v.why = "the camera is walled in on " + std::to_string(s.close_hits) + " of 6 sides"; }
  else if (!s.first_person && s.eye_to_cam_blocked) { v.inside = true; v.why = "something stands between the head and the camera"; }
  if (!s.first_person && dist(s.cam, s.eye) < PRESSED) {
    v.pressed = true;
    v.why += (v.why.empty() ? "" : "; ") + std::string("the camera is pressed against the player's body (it fades out)");
  }
  return v;
}

// Settled: the command applied, no loading screen, every grid cell attached, the player's 3D loaded, and the player
// still (under a unit's move) for STILL samples in a row.
constexpr int STILL = 4;
struct Settle {
  int still = 0;
  bool have = false;
  double last[3]{};
  bool feed(const Sample& s, long want) {
    bool moved = !have || dist(last, s.pos) > 1.0;
    for (int i = 0; i < 3; ++i) last[i] = s.pos[i];
    have = true;
    bool ok = s.done >= want && !s.loading && s.cells_attached && s.has3d;
    still = ok && !moved ? still + 1 : 0;
    return still >= STILL;
  }
};

inline std::string esc(const std::string& s) {
  std::string o;
  for (char c : s) {
    if (c == '\n') { o += "\\n"; continue; }   // a prompt's two lines kept as JSON's newline
    if (c == '"' || c == '\\') o += '\\';
    if (static_cast<unsigned char>(c) >= 0x20) o += c;
  }
  return o;
}

// The people as a JSON array: one object per person, what each is doing as the engine's own states say it.
inline std::string people_json(const std::vector<Sample::Person>& ps) {
  std::string o = "[";
  for (const auto& p : ps) {
    char b[200];
    std::snprintf(b, sizeof b,
      "\"pos\":[%.0f,%.0f,%.0f],\"sitting\":%s,\"sleeping\":%s,\"combat\":%s,\"hostile\":%s,\"dead\":%s",
      p.pos[0], p.pos[1], p.pos[2], p.sitting ? "true" : "false", p.sleeping ? "true" : "false",
      p.combat ? "true" : "false", p.hostile ? "true" : "false", p.dead ? "true" : "false");
    if (o.size() > 1) o += ",";
    o += "{\"name\":\"" + esc(p.name) + "\",\"id\":\"" + esc(p.id) + "\",\"cell\":\"" + esc(p.cell) +
         "\",\"package\":\"" + esc(p.package) + "\",\"furniture\":\"" + esc(p.furniture) + "\"," + b +
         ",\"base\":\"" + esc(p.base) + "\",\"race\":\"" + esc(p.race) + "\",\"aggression\":" + std::to_string(p.aggression) +
         ",\"confidence\":" + std::to_string(p.confidence) + ",\"targets_player\":" + (p.targets_player ? "true" : "false") + ",\"killer\":\"" + esc(p.killer) + "\",\"procedure\":" + std::to_string(p.procedure) +
         ",\"scene\":\"" + esc(p.scene) + "\",\"ai\":" + (p.ai ? "true" : "false") + "}";
  }
  return o + "]";
}

// The spawner reading as a JSON array: one object per activator reference near the player.
inline std::string spawners_json(const std::vector<Sample::Spawner>& ss) {
  std::string o = "[";
  for (const auto& r : ss) {
    char b[96];
    std::snprintf(b, sizeof b, "\"pos\":[%.0f,%.0f,%.0f],\"enabled\":%s", r.pos[0], r.pos[1], r.pos[2], r.enabled ? "true" : "false");
    if (o.size() > 1) o += ",";
    o += "{\"id\":\"" + esc(r.id) + "\",\"base\":\"" + esc(r.base) + "\"," + b + "}";
  }
  return o + "]";
}

inline std::string json(const Sample& s, bool settled) {
  auto v = camera(s);
  char b[1024];
  std::snprintf(b, sizeof b,
    "{\"pos\":[%.1f,%.1f,%.1f],\"facing\":{\"x\":%.1f,\"z\":%.1f},\"camera\":[%.1f,%.1f,%.1f],\"camera_to_head\":%.1f,"
    "\"hour\":%.2f,\"first_person\":%s,\"loading\":%s,\"console\":%s,\"menu\":%s,\"dialogue\":%s,\"map\":%s,\"race_menu\":%s,"
    "\"cells_attached\":%s,\"settled\":%s,"
    "\"close_hits\":%d,\"inside\":%s,\"pressed\":%s,\"done\":%ld,\"days\":%.3f,",
    s.pos[0], s.pos[1], s.pos[2], s.angle_x, s.angle_z, s.cam[0], s.cam[1], s.cam[2], dist(s.cam, s.eye), s.hour,
    s.first_person ? "true" : "false", s.loading ? "true" : "false", s.console ? "true" : "false", s.menu ? "true" : "false",
    s.dialogue ? "true" : "false", s.map ? "true" : "false", s.race_menu ? "true" : "false", s.cells_attached ? "true" : "false", settled ? "true" : "false", s.close_hits, v.inside ? "true" : "false",
    v.pressed ? "true" : "false", s.done, s.days);
  return std::string(b) + "\"cell\":\"" + esc(s.cell) + "\",\"worldspace\":\"" + esc(s.worldspace) + "\",\"weather\":\"" +
         esc(s.weather) + "\",\"why\":\"" + esc(v.why) + "\",\"cell_owner\":\"" + esc(s.cell_owner) +
         "\",\"cell_music\":\"" + esc(s.cell_music) + "\",\"acoustic\":\"" + esc(s.acoustic) + "\",\"music\":\"" + esc(s.music) + "\",\"music_track\":\"" + esc(s.music_track) +
         "\",\"music_can\":\"" + esc(s.music_can) +
         "\",\"ref\":" + (s.ref.empty() ? std::string("null") :
           "{\"id\":\"" + esc(s.ref) + "\",\"found\":" + (s.ref_found ? "true" : "false") + ",\"locked\":" +
           (s.ref_locked ? "true" : "false") + ",\"lock_level\":" + std::to_string(s.ref_lock) + ",\"owner\":\"" +
           esc(s.ref_owner) + "\",\"cell_owner\":\"" + esc(s.ref_cell_owner) + "\"}") +
         ",\"pointer\":" + (s.pointer.empty() ? std::string("null") :
           "{\"ref\":\"" + esc(s.pointer) + "\",\"base\":\"" + esc(s.pointer_base) + "\"" +
           (s.pointer_picked ? std::string(",\"picked\":true") : std::string()) + "}") +
         ",\"crosshair\":" + (s.crosshair.empty() ? std::string("null") : "\"" + esc(s.crosshair) + "\"") +
         ",\"people\":" + people_json(s.people) + ",\"spawners\":" + spawners_json(s.spawners) +
         ",\"stages\":" + pairs_json(s.stages) + ",\"items\":" + pairs_json(s.items) + ",\"avs\":" + pairs_json(s.avs) + "}";
}

}  // namespace argonia::handstate
