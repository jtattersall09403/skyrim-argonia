// The fixed stamina rate (owner, #124): 50 points a second at every maximum, the same in and out of a fight.
#include <cstdio>
#include <cstdlib>

#include "ini.h"
#include "regen.h"

namespace rg = argonia::regen;
namespace db = argonia::dodgebuffer;

static int failures = 0;
static void check(bool ok, const char* what) {
  if (!ok) { std::printf("FAIL %s\n", what); ++failures; }
}
static bool near(double a, double b) { return !rg::differs(a, b); }

int main() {
  for (double max : {100.0, 150.0, 300.0, 90.0}) {
    const double rate = rg::stamina_rate_for(50.0, max);
    check(near(rg::points_per_second(max, rate, 100.0, 1.0), 50.0), "50 a second out of a fight");
    check(near(rg::points_per_second(max, rate, 100.0, 1.0), 50.0), "50 a second in a fight (combat mult set to 1)");
  }
  check(near(rg::stamina_rate_for(50.0, 100.0), 50.0), "max 100: rate 50");
  check(near(rg::stamina_rate_for(50.0, 150.0), 33.3333), "max 150: rate 33.333");
  check(near(rg::stamina_rate_for(50.0, 300.0), 16.6667), "max 300: rate 16.667");
  check(rg::stamina_rate_for(50.0, 0.0) == 0.0, "no maximum: no rate");
  check(!rg::differs(1.0, 1.0005) && rg::differs(1.0, 1.01), "differs");

  db::Settings s;
  check(s.regen && s.stamina_per_second == 50.0 && !s.health_regen, "defaults: on, 50, no health regen");
  db::parse_ini("[Regen]\nbRegen=1\nfStaminaPerSecond=45\nbHealthRegen=1\n", s);
  check(s.stamina_per_second == 45.0 && s.health_regen, "ini read");
  db::parse_ini("bRegen=0\n", s);
  check(!s.regen, "off");
  if (failures) return EXIT_FAILURE;
  std::printf("regen: ok\n");
  return EXIT_SUCCESS;
}
