// The data file's rows and the comparison of a stored script value with the plugin's (no engine types).
// Written by tools/savecarry/catchup.py; the fields of a line are parted by tabs, a tab, line end or backslash in a
// string escaped. A form is "Plugin.esp|HEXID|alias", alias -1 for the form itself, "-" for none.
//   v <form> <script> <property> <type> <value>...   type b i f s o, its capital for an array of them
//   m <reference> <cell> <quest> <stage>             the reference goes back to its own place while it stands in that
//                                                    cell and the quest is before that stage
#pragma once
#include <charconv>
#include <cstdint>
#include <cstdlib>
#include <optional>
#include <string>
#include <string_view>
#include <variant>
#include <vector>

namespace argonia::catchup {

struct FormKey {
  std::string plugin;
  std::uint32_t id = 0;
  int alias = -1;
  bool operator==(const FormKey&) const = default;
};

// a value as compared: none, bool, int, float, string, a form's handle in the script engine, or an array of them
struct Handle { std::uint64_t h = 0; bool operator==(const Handle&) const = default; };
using One = std::variant<std::monostate, bool, std::int32_t, float, std::string, Handle>;

struct Row {
  FormKey form;
  std::string script, property;
  char type = 0;                       // b i f s o
  bool array = false;
  std::vector<std::string> values;
};
struct Move {
  FormKey ref, cell, quest;
  int before = 0;
};
struct Data {
  std::vector<Row> rows;
  std::vector<Move> moves;
  std::vector<std::string> bad;        // lines that could not be read
};

inline std::vector<std::string> fields(std::string_view line) {
  std::vector<std::string> out(1);
  for (std::size_t i = 0; i < line.size(); ++i) {
    const char c = line[i];
    if (c == '\t') out.emplace_back();
    else if (c == '\\' && i + 1 < line.size()) {
      const char n = line[++i];
      out.back() += n == 't' ? '\t' : n == 'n' ? '\n' : n == 'r' ? '\r' : n;
    } else out.back() += c;
  }
  return out;
}

inline std::optional<FormKey> form_key(std::string_view s) {
  const auto a = s.find('|'), b = s.rfind('|');
  if (a == s.npos || a == b) return std::nullopt;
  FormKey k{std::string(s.substr(0, a))};
  const auto id = s.substr(a + 1, b - a - 1), al = s.substr(b + 1);
  if (std::from_chars(id.data(), id.data() + id.size(), k.id, 16).ptr != id.data() + id.size()) return std::nullopt;
  if (std::from_chars(al.data(), al.data() + al.size(), k.alias).ptr != al.data() + al.size()) return std::nullopt;
  return k;
}

inline Data parse(std::string_view text) {
  Data d;
  while (!text.empty()) {
    const auto e = text.find('\n');
    auto line = text.substr(0, e);
    text = e == text.npos ? std::string_view{} : text.substr(e + 1);
    if (!line.empty() && line.back() == '\r') line.remove_suffix(1);
    if (line.empty() || line[0] == '#') continue;
    const auto f = fields(line);
    if (f[0] == "v" && f.size() >= 5 && f[4].size() == 1) {
      Row r;
      const auto k = form_key(f[1]);
      const char t = f[4][0], low = static_cast<char>(t | 0x20);
      if (k && std::string_view("bifso").find(low) != std::string_view::npos && (t != low || f.size() == 6)) {
        r = {*k, f[2], f[3], low, t != low, {f.begin() + 5, f.end()}};
        d.rows.push_back(std::move(r));
        continue;
      }
    } else if (f[0] == "m" && f.size() == 5) {
      const auto a = form_key(f[1]), b = form_key(f[2]), c = form_key(f[3]);
      if (a && b && c) {
        d.moves.push_back({*a, *b, *c, std::atoi(f[4].c_str())});
        continue;
      }
    }
    d.bad.emplace_back(line);
  }
  return d;
}

// one scalar of the file; a form ('o') is resolved by the plugin, not here
inline One scalar(char type, const std::string& s) {
  switch (type) {
    case 'b': return s == "1";
    case 'i': return static_cast<std::int32_t>(std::strtol(s.c_str(), nullptr, 10));
    case 'f': return std::strtof(s.c_str(), nullptr);
    case 's': return s;
    default: return std::monostate{};
  }
}

// the engine's strings are one whatever their case, and an empty one is stored as none
inline bool same(const One& a, const One& b) {
  const auto* s = std::get_if<std::string>(&a);
  const auto* t = std::get_if<std::string>(&b);
  if (s && !t) return s->empty() && std::holds_alternative<std::monostate>(b);
  if (t && !s) return t->empty() && std::holds_alternative<std::monostate>(a);
  if (!s) return a == b;
  if (s->size() != t->size()) return false;
  const auto low = [](char c) { return c >= 'A' && c <= 'Z' ? static_cast<char>(c + 32) : c; };
  for (std::size_t i = 0; i < s->size(); ++i)
    if (low((*s)[i]) != low((*t)[i])) return false;
  return true;
}
inline bool same(const std::vector<One>& a, const std::vector<One>& b) {
  if (a.size() != b.size()) return false;
  for (std::size_t i = 0; i < a.size(); ++i)
    if (!same(a[i], b[i])) return false;
  return true;
}

// the script engine's handle of the form `id`, from the handle of any other form: the id is the lower half
inline std::uint64_t form_handle(std::uint64_t any, std::uint32_t id) { return (any & 0xFFFFFFFF00000000ull) | id; }

inline bool goes_home(const Move& m, bool in_cell, int stage) { return in_cell && stage < m.before; }

}  // namespace argonia::catchup
