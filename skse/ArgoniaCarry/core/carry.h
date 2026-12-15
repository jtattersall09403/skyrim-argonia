// ArgoniaCarry's pure logic (no engine types): the apply file's lines, the paced run of them, the read-back
// comparison and the JSON text the capture writes. The game side (src/main.cpp) answers each read from CommonLibSSE;
// the tests answer from tables. docs/design/save-carry.md.
#pragma once

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

namespace argonia::carry {

// One line of the apply file (tools/savecarry/carry.py writes it):
//   ; text            a comment, logged
//   @wait <seconds>   nothing more runs until that much play has passed (a stage's results run in their own time)
//   @expect <kind> <args...> <value>   read back after the lines before it; kinds: stage, av, items, perk, spell, pos
//   @<native> <args...>   done by the plugin itself: temper, enchant, newenchant, marker, headpart, morph, tint,
//                     haircolor, weight
//   anything else     a console line, run as the console runs it
enum class Kind { comment, wait, expect, native, console };

struct Line {
  Kind kind = Kind::comment;
  std::string verb;               // the native or expect kind
  std::vector<std::string> args;  // the words after it
  std::string text;               // the line as written
};

inline std::vector<std::string> words(const std::string& s) {
  std::vector<std::string> out;
  std::istringstream in(s);
  for (std::string w; in >> w;) out.push_back(w);
  return out;
}

inline Line parse_line(const std::string& raw) {
  Line l;
  l.text = raw;
  while (!l.text.empty() && (l.text.back() == '\r' || l.text.back() == '\n' || l.text.back() == ' ')) l.text.pop_back();
  auto w = words(l.text);
  if (w.empty() || w[0][0] == ';') { l.kind = Kind::comment; return l; }
  if (w[0][0] != '@') { l.kind = Kind::console; return l; }
  l.verb = w[0].substr(1);
  l.args.assign(w.begin() + 1, w.end());
  if (l.verb == "wait") l.kind = Kind::wait;
  else if (l.verb == "expect") {
    l.kind = Kind::expect;
    if (!l.args.empty()) { l.verb = l.args[0]; l.args.erase(l.args.begin()); }
  } else l.kind = Kind::native;
  return l;
}

inline std::vector<Line> parse(const std::string& text) {
  std::vector<Line> out;
  std::istringstream in(text);
  for (std::string s; std::getline(in, s);) out.push_back(parse_line(s));
  return out;
}

// The paced run: one line a tick, a wait holding the rest until its seconds of play have passed; expects are
// gathered and read back at the end, when every line has run and the last wait is over.
class Runner {
 public:
  explicit Runner(std::vector<Line> lines) : lines_(std::move(lines)) {}
  // The next line to run at `secs` of play, or none while a wait holds or when done; a wait or expect is consumed here.
  std::optional<Line> next(double secs) {
    while (i_ < lines_.size()) {
      if (secs < until_) return std::nullopt;
      const Line& l = lines_[i_++];
      if (l.kind == Kind::wait) { until_ = secs + std::atof(l.args.empty() ? "0" : l.args[0].c_str()); continue; }
      if (l.kind == Kind::expect) { expects_.push_back(l); continue; }
      return l;
    }
    return std::nullopt;
  }
  bool done(double secs) const { return i_ >= lines_.size() && secs >= until_; }
  const std::vector<Line>& expects() const { return expects_; }

 private:
  std::vector<Line> lines_;
  std::size_t i_ = 0;
  double until_ = 0;
  std::vector<Line> expects_;
};

// The wanted value of an expect is its last word; numbers match within `tol` (an actor value within half a point, a
// position within 64 units, as a moved player settles on the ground), anything else exactly.
inline bool matches(const std::string& want, const std::string& got, double tol) {
  char* e1 = nullptr;
  char* e2 = nullptr;
  double a = std::strtod(want.c_str(), &e1), b = std::strtod(got.c_str(), &e2);
  if (e1 && *e1 == 0 && e2 && *e2 == 0 && !want.empty() && !got.empty()) return std::fabs(a - b) <= tol;
  return want == got;
}

inline double tolerance(const std::string& kind) { return kind == "pos" ? 64.0 : kind == "av" ? 0.5 : 0.0; }

// one line of the apply log: PASS or FAIL, the expect as written, and what was read
inline std::string verdict(const Line& l, const std::string& got) {
  const std::string want = l.args.empty() ? "" : l.args.back();
  bool ok = true;
  if (l.verb == "pos") {
    auto g = words(got);
    ok = g.size() == 3 && l.args.size() == 3;
    for (std::size_t k = 0; ok && k < 3; ++k) ok = matches(l.args[k], g[k], tolerance("pos"));
  } else ok = matches(want, got, tolerance(l.verb));
  return std::string(ok ? "PASS " : "FAIL ") + l.text + " | read " + got;
}

// The capture's JSON, written by hand so the format is the one the tests read: objects and arrays with commas placed.
class Json {
 public:
  static std::string quote(const std::string& s) {
    std::string o = "\"";
    for (unsigned char c : s) {
      if (c == '"' || c == '\\') { o += '\\'; o += static_cast<char>(c); }
      else if (c == '\n') o += "\\n";
      else if (c < 0x20) { char b[8]; std::snprintf(b, sizeof b, "\\u%04x", c); o += b; }
      else o += static_cast<char>(c);
    }
    return o + "\"";
  }
  Json& open(char c) { sep(); out_ += c; first_.push_back(true); return *this; }
  Json& close(char c) { out_ += c; first_.pop_back(); return *this; }
  Json& key(const std::string& k) { sep(); out_ += quote(k) + ":"; keyed_ = true; return *this; }
  Json& str(const std::string& v) { sep(); out_ += quote(v); return *this; }
  Json& num(double v) { sep(); char b[40]; std::snprintf(b, sizeof b, "%.6g", v); out_ += b; return *this; }
  Json& boolean(bool v) { sep(); out_ += v ? "true" : "false"; return *this; }
  const std::string& text() const { return out_; }

 private:
  void sep() {
    if (keyed_) { keyed_ = false; return; }
    if (!first_.empty()) { if (!first_.back()) out_ += ','; first_.back() = false; }
  }
  std::string out_;
  std::vector<bool> first_;
  bool keyed_ = false;
};

// A console line's forms are written "{XXXXXX:Plugin.esp}" (the plugin's own id and name); each becomes the form id
// the running game gives it (`resolve`, e.g. "2A0184E1"), so the load order is never guessed. An unknown form leaves
// the line unrun (nullopt) and the log says which.
template <class Resolve>
std::optional<std::string> substitute(const std::string& line, Resolve resolve, std::string* missing = nullptr) {
  std::string out;
  std::size_t i = 0;
  while (i < line.size()) {
    auto b = line.find('{', i);
    if (b == std::string::npos) { out += line.substr(i); break; }
    auto e = line.find('}', b);
    if (e == std::string::npos) { out += line.substr(i); break; }
    out += line.substr(i, b - i);
    auto key = line.substr(b + 1, e - b - 1);
    std::optional<std::string> id = resolve(key);
    if (!id) { if (missing) *missing = key; return std::nullopt; }
    out += *id;
    i = e + 1;
  }
  return out;
}

// The skills and attributes carried, by the console's actor value names (player.setav takes them).
inline const std::vector<std::string>& skill_names() {
  static const std::vector<std::string> v{ "OneHanded", "TwoHanded", "Marksman", "Block", "Smithing", "HeavyArmor",
    "LightArmor", "Pickpocket", "Lockpicking", "Sneak", "Alchemy", "Speechcraft", "Alteration", "Conjuration",
    "Destruction", "Illusion", "Restoration", "Enchanting" };
  return v;
}
inline const std::vector<std::string>& attribute_names() {
  static const std::vector<std::string> v{ "Health", "Magicka", "Stamina" };
  return v;
}

}  // namespace argonia::carry
