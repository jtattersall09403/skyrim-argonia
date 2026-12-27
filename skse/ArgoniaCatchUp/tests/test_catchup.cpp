// ArgoniaCatchUp's logic: the data file read whole, escapes and all, and a stored value compared as the engine has it.
#include <cstdio>

#include "catchup.h"

using namespace argonia::catchup;

static int fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #c); ++fails; } } while (0)

int main() {
  const auto d = parse(
      "# ArgoniaCatchUp 1\n"
      "v\tArgoniaQuests.esp|000801|-1\tARG_QuestStages\tStages\tI\t10\t20\t30\r\n"
      "v\tArgoniaQuests.esp|000801|5\tARG_AliasEffects\tSchool\ts\ta\\tb\\\\c\\nd\n"
      "v\tArgoniaQuests.esp|000801|-1\tARG_QuestStages\tWhat\tO\t-\tSkyrim.esm|000014|-1\n"
      "v\tArgoniaQuests.esp|000801|-1\tARG_QuestStages\tLabels\tS\n"
      "v\tArgoniaQuests.esp|000801|-1\tARG_X\tP\ti\n"            // a single value with no value
      "v\tnonsense\tARG_X\tP\ti\t1\n"
      "m\tArgoniaNWPlaces.esp|011BC9|-1\tArgoniaNWPlaces.esp|078960|-1\tArgoniaQuests.esp|000805|-1\t90\n");
  CHECK(d.rows.size() == 4 && d.moves.size() == 1 && d.bad.size() == 2);
  CHECK(d.rows[0].array && d.rows[0].type == 'i' && d.rows[0].values == (std::vector<std::string>{"10", "20", "30"}));
  CHECK(d.rows[1].form.alias == 5 && !d.rows[1].array && d.rows[1].values[0] == "a\tb\\c\nd");
  CHECK(d.rows[2].values.size() == 2 && !form_key(d.rows[2].values[0]) && form_key(d.rows[2].values[1])->id == 0x14);
  CHECK(d.rows[3].array && d.rows[3].values.empty());
  CHECK(d.moves[0].cell.id == 0x78960 && d.moves[0].before == 90);

  CHECK(same(One{std::string("Gideon")}, One{std::string("gideon")}));
  CHECK(!same(One{std::string("Gideon")}, One{std::string("Archon")}));
  CHECK(same(One{std::string()}, One{}) && same(One{}, One{}));
  CHECK(!same(One{std::int32_t{1}}, One{1.0f}));                 // a value of another type is not the same
  CHECK(same(scalar('f', "0.100000001"), One{0.1f}));
  CHECK(same(scalar('b', "1"), One{true}) && same(scalar('i', "-3"), One{std::int32_t{-3}}));
  CHECK(!same(std::vector<One>{One{std::int32_t{1}}}, std::vector<One>{}));
  CHECK(!same(One{Handle{1}}, One{Handle{2}}) && !same(One{Handle{1}}, One{}));

  CHECK(form_handle(0x0000FFFF00000014ull, 0x1F800143) == 0x0000FFFF1F800143ull);
  CHECK(goes_home(d.moves[0], true, 30) && !goes_home(d.moves[0], true, 90) && !goes_home(d.moves[0], false, 30));
  if (fails) return 1;
  std::puts("catchup: ok");
}
