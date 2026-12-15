// A capture-shaped state written by the plugin's own Json writer in the order src/main.cpp Capture writes it, for the
// round trip in tools/tests/test_savecarry.py: what the plugin writes, the Python side reads.
#include "carry.h"

#include <cstdio>

using namespace argonia::carry;

int main() {
  Json j;
  j.open('{').key("schema").num(1).key("source_save").str("loaded copy");
  j.key("player").open('{').key("name").str("Seeks-Far").key("race").str("013746:Skyrim.esm").key("race_edid").str("ArgonianRace");
  j.key("sex").str("male").key("level").num(5);
  j.key("skills").open('{');
  for (auto& n : skill_names()) j.key(n).num(15);
  j.close('}').key("attributes").open('{');
  for (auto& n : attribute_names()) j.key(n).num(100);
  j.close('}');
  j.key("perks").open('[').str("0BABE4:Skyrim.esm").close(']').key("spells").open('[').str("012FCD:Skyrim.esm").close(']').close('}');
  j.key("quests").open('[').open('{').key("edid").str("ARG_MN01").key("stage").num(40).key("completed").boolean(false)
   .key("objectives_done").open('[').num(10).close(']').key("objectives_shown").open('[').num(20).close(']').close('}').close(']');
  j.key("inventory").open('[')
   .open('{').key("form").str("012EB7:Skyrim.esm").key("count").num(1).key("equipped").boolean(true).key("temper").num(1.4)
   .key("enchant_effects").open('[').open('{').key("effect").str("04605A:Skyrim.esm").key("magnitude").num(10).key("area").num(0)
   .key("duration").num(1).close('}').close(']').key("enchant_kind").str("weapon").key("charge").num(500).close('}')
   .open('{').key("form").str("00000F:Skyrim.esm").key("count").num(120).close('}').close(']');
  j.key("world").open('{').key("dead").open('[').str("0184E1:ArgoniaNWPlaces.esp").close(']').key("days_passed").num(3.5).key("hour").num(14).close('}');
  j.key("native").open('{').key("markers").open('[').str("FF0010:ArgoniaNewWorld.esm").close(']');
  j.key("face").open('{').key("headparts").open('[').str("0D6B7A:Skyrim.esm").close(']').key("morphs").open('[').num(0.5).num(-0.25).close(']')
   .key("parts").open('[').num(3).close(']').key("weight").num(50).key("tints").open('[')
   .open('{').key("type").num(6).key("r").num(80).key("g").num(120).key("b").num(60).key("alpha").num(0.8).close('}').close(']').close('}');
  j.close('}');
  j.key("location").open('{').key("worldspace").str("000800:ArgoniaNewWorld.esm").key("worldspace_edid").str("ArgoniaNewWorld")
   .key("cx").num(1).key("cy").num(-2).key("x").num(4100).key("y").num(-8000).key("z").num(120.5).key("angle").num(90).close('}');
  j.close('}');
  std::puts(j.text().c_str());
  return 0;
}
