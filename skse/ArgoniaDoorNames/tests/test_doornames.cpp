// ArgoniaDoorNames' logic: a door into a city's cell of our world reads the city; any other door is left alone.
#include <cstdio>
#include <cstdlib>

#include "doornames.h"

using namespace argonia::doornames;

static int fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #c); ++fails; } } while (0)

int main() {
  // Helstrom: its location is a city, under its region
  const std::vector<Loc> helstrom{{"Helstrom", true}, {"Thornmarsh", false}};
  CHECK(city_of(helstrom) == "Helstrom");
  CHECK(renamed("Open\nArgonia", "Argonia", city_of(helstrom)) == "Open\nHelstrom");
  // a town (Riverwood's kind) reads the world's name
  const std::vector<Loc> town{{"Riverwood", false}, {"Falkreath Hold", false}};
  CHECK(!city_of(town));
  CHECK(!renamed("Open\nArgonia", "Argonia", city_of(town)));
  // a house inside a city's location: the city is found up the chain
  CHECK(city_of({{"", false}, {"Helstrom", true}}) == "Helstrom");
  // a nameless city location is no city to read
  CHECK(!city_of({{"", true}}));
  // the world's name appears twice: the last one, after the verb, is the destination
  CHECK(renamed("Argonia: Open Argonia", "Argonia", std::string("Helstrom")) == "Argonia: Open Helstrom");
  // text without the world's name (a locked door's own wording) is left alone
  CHECK(!renamed("Open\nHelstrom", "Argonia", std::string("Helstrom")));
  CHECK(!renamed("Open\nArgonia", "", std::string("Helstrom")));
  // only our worldspaces
  CHECK(ours("ArgoniaBlackMarsh"));
  CHECK(!ours("Tamriel"));
  CHECK(!ours("WhiterunWorld"));
  if (fails) return EXIT_FAILURE;
  std::printf("doornames: all passed\n");
  return EXIT_SUCCESS;
}
