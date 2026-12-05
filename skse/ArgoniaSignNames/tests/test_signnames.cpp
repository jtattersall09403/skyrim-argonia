// ArgoniaSignNames' logic: only our sign and banner bases are quieted.
#include <cstdio>
#include <cstdlib>

#include "signnames.h"

using namespace argonia::signnames;

static int fails = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #c); ++fails; } } while (0)

int main() {
  CHECK(is_sign("ArgoniaNWPlaces.esp", "Incaendo\\Banners\\banner01.nif"));
  CHECK(is_sign("argonianwplaces.esp", "meshes\\argonia\\still\\gv_meshes\\argoniannest\\sign.nif"));
  CHECK(is_sign("ArgoniaNWPlaces.esp", "JokerinesResources/BlankInnSign/x.nif"));
  CHECK(!is_sign("Skyrim.esm", "Incaendo\\Banners\\banner01.nif"));
  CHECK(!is_sign("ArgoniaNWPlaces.esp", "clutter\\meadery\\spigot01.nif"));   // a harvest activator is left alone
  CHECK(mode_of("HUD") == Mode::hud);
  CHECK(mode_of("flag") == Mode::flag);
  CHECK(mode_of("") == Mode::off);
  if (fails) return EXIT_FAILURE;
  std::printf("signnames: all passed\n");
  return EXIT_SUCCESS;
}
