// The roll distance slider (owner, 2026-12-13): 10% to 150% of the stack's roll, z untouched.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <utility>

#include "roll.h"

namespace rl = argonia::roll;

static int failures = 0;
static void check(bool ok, const char* what) {
  if (!ok) { std::printf("FAIL %s\n", what); ++failures; }
}
static bool near(double a, double b) { return std::fabs(a - b) < 1e-4; }

int main() {
  const rl::Vel v{300.0f, -400.0f, -50.0f};  // 500 units a second across the ground, falling 50
  for (auto [pct, f] : {std::pair{10.0, 0.1}, std::pair{100.0, 1.0}, std::pair{150.0, 1.5}}) {
    check(near(rl::factor(pct), f), "factor");
    const auto s = rl::scale(v, rl::factor(pct));
    check(near(std::hypot(s.x, s.y), 500.0 * f), "ground speed, so distance over the same time, scales");
    check(near(s.z, -50.0), "z untouched");
  }
  check(near(rl::factor(0.0), 0.1) && near(rl::factor(1000.0), 1.5), "held inside 10..150");
  check(near(rl::percent_from_ini("[Main]\nbQuestMarkers = 0\nfRollDistance = 35.0000\n", 100.0), 35.0), "ini read");
  check(near(rl::percent_from_ini("[Main]\nfRollDistanceX = 5\n", 100.0), 100.0), "absent: fallback");
  // MCM Helper writes through CSimpleIni: "key = value" with six decimals, CRLF line ends on Windows.
  check(near(rl::percent_from_ini("[Main]\r\nbQuestMarkers = 0\r\nfRollDistance = 75.000000\r\n", 100.0), 75.0),
        "MCM Helper's file (CRLF)");
  check(near(rl::kDefaultPercent, 75.0) && near(rl::factor(rl::kDefaultPercent), 0.75), "default 75%");
  struct P { float x, y, z; };
  check(near(rl::ground(P{0, 0, 0}, P{30, 40, 99}), 50.0), "ground ignores height");
  const auto w = rl::scale({100.0f, -40.0f, -9.8f}, rl::factor(75.0));
  check(near(w.x, 75.0) && near(w.y, -30.0) && near(w.z, -9.8), "every direction scaled, fall kept");
  if (failures) return EXIT_FAILURE;
  std::printf("roll: ok\n");
  return EXIT_SUCCESS;
}
