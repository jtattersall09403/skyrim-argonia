#include "naming.h"

#include <cstdio>
#include <cstdlib>

using namespace argonia::naming;

#define CHECK(x) do { if (!(x)) { std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #x); std::exit(1); } } while (0)

int main() {
  CHECK(on_confirm_done(Mode::off) == Act::pass);
  CHECK(on_confirm_done(Mode::shape) == Act::close);
  CHECK(on_confirm_done(Mode::name) == Act::pass);
  CHECK(on_message_box(Mode::shape, true) == Act::close_box);
  CHECK(after(Mode::shape, Act::close_box) == Mode::closing);
  CHECK(on_menu_closed(Mode::closing, true) == Act::close);
  CHECK(on_menu_closed(Mode::closing, false) == Act::pass);
  CHECK(on_menu_closed(Mode::shape, true) == Act::pass);
  CHECK(after(Mode::closing, Act::close) == Mode::off);
  CHECK(on_confirm_done(Mode::closing) == Act::pass);
  CHECK(on_message_box(Mode::closing, true) == Act::pass);
  CHECK(on_message_box(Mode::shape, false) == Act::pass);
  CHECK(on_message_box(Mode::name, true) == Act::pass);
  CHECK(on_message_box(Mode::off, true) == Act::pass);
  CHECK(on_change_name(Mode::off, true) == Act::pass);
  CHECK(on_change_name(Mode::shape, true) == Act::pass);
  CHECK(on_change_name(Mode::name, true) == Act::close_after);
  CHECK(on_change_name(Mode::name, false) == Act::reshow);
  CHECK(after(Mode::shape, Act::close) == Mode::off);
  CHECK(after(Mode::name, Act::close_after) == Mode::off);
  CHECK(after(Mode::name, Act::reshow) == Mode::name);
  std::puts("naming: ok");
  return 0;
}
