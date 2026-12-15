#include "carry.h"

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>

using namespace argonia::carry;

#define CHECK(x) do { if (!(x)) { std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #x); std::exit(1); } } while (0)

// the apply file tools/savecarry/carry.py writes from sample_state.json (kept beside this test): every line is read
// as the kind its first character means
void check_apply_file(const char* path) {
  std::ifstream in(path);
  CHECK(in.good());
  std::string text((std::istreambuf_iterator<char>(in)), {});
  int n = 0;
  for (auto& l : parse(text)) {
    if (l.text.empty()) continue;
    ++n;
    char c = l.text[0];
    Kind want = c == ';' ? Kind::comment : l.text.rfind("@wait", 0) == 0 ? Kind::wait
              : l.text.rfind("@expect", 0) == 0 ? Kind::expect : c == '@' ? Kind::native : Kind::console;
    CHECK(l.kind == want);
  }
  CHECK(n > 50);
}

int main(int argc, char** argv) {
  if (argc > 1) check_apply_file(argv[1]);
  auto l = parse_line("setstage ARG_MN01 40\r");
  CHECK(l.kind == Kind::console && l.text == "setstage ARG_MN01 40");
  l = parse_line("@expect stage ARG_MN01 40");
  CHECK(l.kind == Kind::expect && l.verb == "stage" && l.args.size() == 2 && l.args[1] == "40");
  l = parse_line("@temper 012EB7:Skyrim.esm 1.4");
  CHECK(l.kind == Kind::native && l.verb == "temper" && l.args[0] == "012EB7:Skyrim.esm");
  CHECK(parse_line("; 1 quests").kind == Kind::comment && parse_line("").kind == Kind::comment);

  Runner r(parse("a\n@wait 2\nb\n@expect av OneHanded 31\nc\n"));
  CHECK(r.next(0)->text == "a");
  CHECK(!r.next(0.5));                // the wait began at 0.5 and holds until 2.5
  CHECK(!r.next(2.0));
  CHECK(r.next(2.6)->text == "b");
  CHECK(r.next(2.7)->text == "c");    // the expect is gathered, not run
  CHECK(!r.next(2.8) && r.done(2.8) && r.expects().size() == 1);

  CHECK(matches("31", "31.3", tolerance("av")) && !matches("31", "32", tolerance("av")));
  CHECK(matches("40", "40", 0) && !matches("40", "30", 0) && matches("shown", "shown", 0));
  CHECK(verdict(parse_line("@expect pos 100 200 300"), "120 180 310").rfind("PASS", 0) == 0);
  CHECK(verdict(parse_line("@expect pos 100 200 300"), "900 180 310").rfind("FAIL", 0) == 0);
  CHECK(verdict(parse_line("@expect items 00000F:Skyrim.esm 120"), "119").rfind("FAIL", 0) == 0);

  Json j;
  j.open('{').key("name").str("Seeks \"Far\"").key("level").num(5).key("perks").open('[').str("a").str("b").close(']')
   .key("dead").boolean(false).close('}');
  CHECK(j.text() == "{\"name\":\"Seeks \\\"Far\\\"\",\"level\":5,\"perks\":[\"a\",\"b\"],\"dead\":false}");
  CHECK(skill_names().size() == 18 && attribute_names().size() == 3);
  auto res = [](const std::string& k) -> std::optional<std::string> {
    if (k == "0184E1:ArgoniaNWPlaces.esp") return "2A0184E1";
    return std::nullopt;
  };
  CHECK(*substitute("{0184E1:ArgoniaNWPlaces.esp}.kill", res) == "2A0184E1.kill");
  CHECK(*substitute("player.additem {0184E1:ArgoniaNWPlaces.esp} 2", res) == "player.additem 2A0184E1 2");
  CHECK(*substitute("set gamehour to 14", res) == "set gamehour to 14");
  std::string miss;
  CHECK(!substitute("player.addperk {000001:Gone.esp}", res, &miss) && miss == "000001:Gone.esp");
  std::printf("carry: all checks passed\n");
  return 0;
}
