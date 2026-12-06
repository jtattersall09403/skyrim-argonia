// The proving ground's expected state: a station's steps, what each step waits for and what must then hold.
// Pure C++ (no engine types), so it is compiled and tested on Linux; src/main.cpp gives it the game's reads.
//
// A station file (written by tools/questform/provingground/stations.py, one per station) is lines of words:
//   station <id> <quest editor id> <title...>
//   step <n> <what the player does, in words...>
//   when <check>          the step starts once this holds (the player's own pace: no time limit)
//   expect <check>        each must hold within `settle` seconds of the step starting, or the step fails
//   settle <seconds>      (optional, default 5) for the steps after it
//   eye <n> <words...>    a step the walker judges by eye from his stills: the recorder reads nothing for it, and
//                         its verdict names it as still to judge, never as passed
// A step whose expect only restates its when passes the moment it starts and proves nothing: the file is refused.
// A check is one of:
//   stage <quest> <op> <n>                 the quest's current stage (op: = >= <=)
//   done <quest> <n>                       the stage has been set (GetStageDone)
//   objective <quest> <n> shown|completed|hidden
//   alias <quest> <alias> filled|empty|<form>
//   items <player|form> <item form> <op> <n>
//   package <actor form> <package form>    the actor's current package
//   spell <spell form> known|unknown       on the player
//   enabled <form> yes|no
//   quest <quest> running|completed|failed|stopped
// A form is "XXXXXX:Plugin.esp" (its local id and its plugin), resolved by the game side.
#pragma once

#include <charconv>
#include <cstdint>
#include <optional>
#include <sstream>
#include <string>
#include <string_view>
#include <vector>

namespace argonia::recorder {

enum class Kind { Stage, Done, Objective, Alias, Items, Package, Spell, Enabled, Quest };
enum class Op { Eq, Ge, Le };

struct Check {
  Kind kind{};
  std::vector<std::string> args;  // the words after the kind, the wanted value last
  Op op{Op::Eq};                  // stage and items only
  long want_n{0};                 // stage and items: the wanted number
  std::string text;               // the check as written, for the log
};

struct Step {
  int number{0};
  std::string does;               // what the player does, in words
  std::vector<Check> when;        // all hold: the step starts
  std::vector<Check> expect;      // all hold within settle seconds
  double settle{5.0};
};

struct Station {
  std::string id, quest, title;
  std::vector<Step> steps;
  std::vector<std::string> eye;   // "step <n>: <words>", each judged by the walker's eye, never by the recorder
};

struct Parsed {
  Station station;
  std::vector<std::string> errors;  // "line 4: ..." in plain words; empty when the file is good
};

inline std::vector<std::string> words(std::string_view line) {
  std::vector<std::string> out;
  std::istringstream in{std::string(line)};
  for (std::string w; in >> w;) out.push_back(w);
  return out;
}

inline std::optional<long> number(std::string_view s) {
  long v{};
  auto [p, ec] = std::from_chars(s.data(), s.data() + s.size(), v);
  if (ec != std::errc{} || p != s.data() + s.size()) return std::nullopt;
  return v;
}

inline std::optional<Op> op_of(std::string_view s) {
  if (s == "=") return Op::Eq;
  if (s == ">=") return Op::Ge;
  if (s == "<=") return Op::Le;
  return std::nullopt;
}

inline const char* op_word(Op o) { return o == Op::Eq ? "=" : o == Op::Ge ? ">=" : "<="; }

// One check from its words (the kind first); an error in words, or the check.
inline std::optional<Check> parse_check(const std::vector<std::string>& w, std::size_t from, std::string& err) {
  if (from >= w.size()) { err = "a check names nothing"; return std::nullopt; }
  Check c;
  const std::string& k = w[from];
  c.args.assign(w.begin() + static_cast<long>(from) + 1, w.end());
  for (std::size_t i = from; i < w.size(); ++i) c.text += (i > from ? " " : "") + w[i];
  auto need = [&](std::size_t n) {
    if (c.args.size() != n) { err = "'" + k + "' takes " + std::to_string(n) + " words, not " + std::to_string(c.args.size()); return false; }
    return true;
  };
  auto one_of = [&](const std::string& v, std::initializer_list<const char*> ok) {
    for (auto o : ok) if (v == o) return true;
    err = "'" + k + "' cannot want '" + v + "'";
    return false;
  };
  if (k == "stage") {
    c.kind = Kind::Stage;
    if (!need(3)) return std::nullopt;
    auto o = op_of(c.args[1]); auto n = number(c.args[2]);
    if (!o || !n) { err = "'stage' needs an operator (= >= <=) and a whole number"; return std::nullopt; }
    c.op = *o; c.want_n = *n;
    return c;
  }
  if (k == "done") { c.kind = Kind::Done; if (!need(2) || !number(c.args[1])) { if (err.empty()) err = "'done' needs a stage number"; return std::nullopt; } return c; }
  if (k == "objective") { c.kind = Kind::Objective; if (!need(3) || !number(c.args[1]) || !one_of(c.args[2], {"shown", "completed", "hidden"})) { if (err.empty()) err = "'objective' needs a number"; return std::nullopt; } return c; }
  if (k == "alias") { c.kind = Kind::Alias; if (!need(3)) return std::nullopt; return c; }
  if (k == "package") { c.kind = Kind::Package; if (!need(2)) return std::nullopt; return c; }
  if (k == "spell") { c.kind = Kind::Spell; if (!need(2) || !one_of(c.args[1], {"known", "unknown"})) return std::nullopt; return c; }
  if (k == "enabled") { c.kind = Kind::Enabled; if (!need(2) || !one_of(c.args[1], {"yes", "no"})) return std::nullopt; return c; }
  if (k == "quest") { c.kind = Kind::Quest; if (!need(2) || !one_of(c.args[1], {"running", "completed", "failed", "stopped"})) return std::nullopt; return c; }
  err = "no check called '" + k + "'";
  return std::nullopt;
}

// items has four words; handled apart so parse_check stays one shape per kind
inline std::optional<Check> parse_items(const std::vector<std::string>& w, std::size_t from, std::string& err) {
  Check c;
  c.kind = Kind::Items;
  c.args.assign(w.begin() + static_cast<long>(from) + 1, w.end());
  for (std::size_t i = from; i < w.size(); ++i) c.text += (i > from ? " " : "") + w[i];
  if (c.args.size() != 4) { err = "'items' takes <player|form> <item> <op> <n>"; return std::nullopt; }
  auto o = op_of(c.args[2]); auto n = number(c.args[3]);
  if (!o || !n) { err = "'items' needs an operator (= >= <=) and a whole number"; return std::nullopt; }
  c.op = *o; c.want_n = *n;
  return c;
}

inline Parsed parse(std::string_view text) {
  Parsed p;
  std::istringstream in{std::string(text)};
  int ln = 0;
  double settle = 5.0;
  for (std::string line; std::getline(in, line);) {
    ++ln;
    if (auto h = line.find('#'); h != std::string::npos) line.erase(h);
    auto w = words(line);
    if (w.empty()) continue;
    auto bad = [&](const std::string& why) { p.errors.push_back("line " + std::to_string(ln) + ": " + why); };
    if (w[0] == "station") {
      if (w.size() < 3) { bad("'station' needs an id and a quest"); continue; }
      p.station.id = w[1]; p.station.quest = w[2];
      for (std::size_t i = 3; i < w.size(); ++i) p.station.title += (i > 3 ? " " : "") + w[i];
    } else if (w[0] == "step") {
      auto n = w.size() > 1 ? number(w[1]) : std::nullopt;
      if (!n) { bad("'step' needs a number"); continue; }
      Step s; s.number = static_cast<int>(*n); s.settle = settle;
      for (std::size_t i = 2; i < w.size(); ++i) s.does += (i > 2 ? " " : "") + w[i];
      p.station.steps.push_back(std::move(s));
    } else if (w[0] == "eye") {
      auto n = w.size() > 2 ? number(w[1]) : std::nullopt;
      if (!n) { bad("'eye' needs a step number and its words"); continue; }
      std::string does;
      for (std::size_t i = 2; i < w.size(); ++i) does += (i > 2 ? " " : "") + w[i];
      p.station.eye.push_back("step " + w[1] + ": " + does);
    } else if (w[0] == "settle") {
      auto n = w.size() == 2 ? number(w[1]) : std::nullopt;
      if (!n || *n <= 0) { bad("'settle' needs a number of seconds"); continue; }
      settle = static_cast<double>(*n);
      if (!p.station.steps.empty()) p.station.steps.back().settle = settle;
    } else if (w[0] == "when" || w[0] == "expect") {
      if (p.station.steps.empty()) { bad("'" + w[0] + "' before any step"); continue; }
      std::string err;
      auto c = w.size() > 1 && w[1] == "items" ? parse_items(w, 1, err) : parse_check(w, 1, err);
      if (!c) { bad(err); continue; }
      (w[0] == "when" ? p.station.steps.back().when : p.station.steps.back().expect).push_back(std::move(*c));
    } else {
      bad("no line called '" + w[0] + "'");
    }
  }
  if (p.station.id.empty()) p.errors.push_back("no 'station' line");
  if (p.station.steps.empty()) p.errors.push_back("no steps");
  for (const auto& s : p.station.steps)
    if (s.when.empty()) p.errors.push_back("step " + std::to_string(s.number) + " has no 'when'");
  for (const auto& s : p.station.steps) {
    bool restated = !s.expect.empty();
    for (const auto& e : s.expect) {
      bool in_when = false;
      for (const auto& c : s.when) in_when = in_when || c.text == e.text;
      restated = restated && in_when;
    }
    if (restated) p.errors.push_back("step " + std::to_string(s.number) + " only expects what it waits on: it proves nothing");
  }
  return p;
}

}  // namespace argonia::recorder
