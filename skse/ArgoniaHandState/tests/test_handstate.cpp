#include <cassert>
#include <cstdio>
#include <string>

#include "handstate.h"

using namespace argonia::handstate;

int main() {
  auto c = parse("id=7\r\npos=10,-20.5,300\nangle=5,90\ndrop=1\nview=first\n");
  assert(c && c->id == 7 && c->pos->at(1) == -20.5 && c->angle->at(1) == 90 && c->drop && c->view == "first");
  assert(!parse("pos=1,2,3\n"));                 // no id: nothing to apply
  assert(!parse("id=2\npos=1,2\n"));             // a short position is refused, never half applied
  assert(!parse("id=2\nview=sideways\n"));

  Sample s;
  s.first_person = true; s.eye[2] = 120; s.cam[2] = 120;
  assert(!camera(s).inside && !camera(s).pressed);   // first person: the camera is the head
  s.close_hits = 5;
  assert(camera(s).inside);
  s.close_hits = 0; s.first_person = false; s.cam[1] = 25;
  auto v = camera(s);
  assert(v.pressed && !v.inside && v.why.find("pressed") != std::string::npos);
  s.cam[1] = 250; s.eye_to_cam_blocked = true;
  assert(camera(s).inside && !camera(s).pressed);

  Settle st;
  Sample m; m.done = 3; m.cells_attached = true; m.has3d = true;
  int n = 0;
  for (int i = 0; i < 10 && !st.feed(m, 3); ++i) ++n;
  assert(n == STILL);                              // still for STILL samples after the first
  Settle st2; m.loading = true;
  for (int i = 0; i < 10; ++i) assert(!st2.feed(m, 3));
  Settle st3; m.loading = false; m.done = 2;
  for (int i = 0; i < 10; ++i) assert(!st3.feed(m, 3));   // the command not yet applied

  s.cell = "Jal\"Veesa"; auto j = json(s, true);
  assert(j.find("\"cell\":\"Jal\\\"Veesa\"") != std::string::npos && j.find("\"settled\":true") != std::string::npos);
  std::puts("handstate ok");
  return 0;
}
