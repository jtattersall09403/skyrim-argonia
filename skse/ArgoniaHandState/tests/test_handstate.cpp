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
  auto h = parse("id=3\nhour=22.5\nref=0001A2B3\n");
  assert(h && *h->hour == 22.5 && h->ref == "0001A2B3");
  assert(parse("id=3\nref=selected\n")->ref == "selected");
  assert(!parse("id=3\nhour=24\n") && !parse("id=3\nref=xyz\n") && !parse("id=3\nref=123456789\n"));

  // a start state read back: quests by editor id, items by form id
  auto r = parse("id=5\nstages=ARG_MN02,ARG_MN04\nitems=0000000F\navs=OneHanded\n");
  assert(r->avs.size() == 1 && r->avs[0] == "OneHanded");
  assert(r && r->stages.size() == 2 && r->stages[0] == "ARG_MN02" && r->items[0] == "0000000F");
  assert(!parse("id=5\nstages=ARG MN02\n") && !parse("id=5\nitems=xyz\n") && !parse("id=5\nstages=\n"));
  {
    Sample st;
    st.dialogue = true;
    auto j = json(st, true);
    assert(j.find("\"menu\":false,\"dialogue\":true,\"map\":false,\"race_menu\":false,") != std::string::npos);
  }
  {
    // the playing track is read beside its type: MUSCombat holds Skyrim's tracks and ours, so the type alone cannot
    // tell which played (owner #128 item 56, walk 128)
    Sample st;
    st.music = "MUSCombat 0003418E";
    st.music_track = "ANW_MUS_battle_hunt 0A09010A";
    st.music_can = "ANW_MUS_battle_hunt 0A09010A;ANW_MUS_battle_war 0A09010D";
    auto j = json(st, true);
    assert(j.find("\"music\":\"MUSCombat 0003418E\",\"music_track\":\"ANW_MUS_battle_hunt 0A09010A\",\"music_can\":\"ANW_MUS_battle_hunt 0A09010A;ANW_MUS_battle_war 0A09010D\"") != std::string::npos);
  }
  {
    Sample st;
    st.stages = {{"ARG_MN02", 90}};
    st.items = {{"0000000F", 120}};
    auto j = json(st, true);
    assert(j.find("\"stages\":{\"ARG_MN02\":90}") != std::string::npos && j.find("\"items\":{\"0000000F\":120}") != std::string::npos);
  }

  assert(parse("id=4\nedits=1\n")->edits);
  auto e = parse_edit("set 1B014F93 7300 -3810 5901 0 0 1.5708 1\r");
  assert(e && e->op == "set" && e->form == 0x1B014F93 && e->v[2] == 5901 && e->v[6] == 1);
  assert(parse_edit("off 1B014F96")->op == "off" && !parse_edit("set 1B014F93 1 2 3") && !parse_edit("move 1B 1 2 3 0 0 0 1"));
  assert(!parse_edit("place 1B0010A7 1 2 3 0 0 0 0") && parse_edit("place 1B0010A7 1 2 3 0 0 0 0.3")->v[6] == 0.3);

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
  assert(j.find("\"ref\":null") != std::string::npos);
  s.ref = "0001A2B3"; s.ref_found = true; s.ref_locked = true; s.ref_lock = 4; s.ref_owner = "Hulzeeth 1B028092";
  j = json(s, false);
  assert(j.find("\"lock_level\":4") != std::string::npos && j.find("\"owner\":\"Hulzeeth 1B028092\"") != std::string::npos);
  assert(j.back() == '}');
  Sample q;
  assert(json(q, true).find("\"pointer\":null,\"crosshair\":null,\"people\":[],\"spawners\":[],\"stages\":{},\"items\":{},\"avs\":{}}") != std::string::npos);
  {
    auto w = q;   // the prompt under the crosshair, and the days passed so a 24-hour wait shows
    w.crosshair = "Open\nThe Feather Exchange"; w.days = 3.5;
    auto jw = json(w, true);
    assert(jw.find("\"crosshair\":\"Open\\nThe Feather Exchange\"") != std::string::npos);
    assert(jw.find("\"days\":3.500,") != std::string::npos);
  }
  q.pointer = "Hesseth's House 0A0012AB"; q.pointer_base = "WRDoor 000123";
  Sample::Person pr; pr.name = "Neeba"; pr.id = "0A00AB12"; pr.cell = "ANP_Longhouse"; pr.package = "ANW_Sleep22";
  pr.pos[0] = 1; pr.sleeping = true; pr.furniture = "BedRoll 0001";
  q.people = {pr, pr};
  auto k = json(q, true);
  assert(k.find("\"pointer\":{\"ref\":\"Hesseth's House 0A0012AB\",\"base\":\"WRDoor 000123\"}") != std::string::npos);
  assert(k.find("{\"name\":\"Neeba\",\"id\":\"0A00AB12\",\"cell\":\"ANP_Longhouse\",\"package\":\"ANW_Sleep22\","
                "\"furniture\":\"BedRoll 0001\",\"pos\":[1,0,0],\"sitting\":false,\"sleeping\":true") != std::string::npos);
  assert(k.find("},{\"name\"") != std::string::npos && k.back() == '}');
  q.pointer_picked = true;   // the console's selection, not the crosshair: said so
  assert(json(q, true).find("\"base\":\"WRDoor 000123\",\"picked\":true}") != std::string::npos);
  // the package's procedure, the scene holding the actor and its AI: a run-time package is told apart by them
  assert(k.find("\"procedure\":-1,\"scene\":\"\",\"ai\":true}") != std::string::npos);
  pr.procedure = 15; pr.scene = "MQ_Scene 00ABCD"; pr.ai = false; q.people = {pr};
  assert(json(q, true).find("\"procedure\":15,\"scene\":\"MQ_Scene 00ABCD\",\"ai\":false}") != std::string::npos);
  Sample w;
  Sample::Person ox; ox.name = "Spike-Ox"; ox.base = "ANW_Eco_Trike_D1 0A012345"; ox.aggression = 0; ox.confidence = 0;
  ox.combat = true; ox.targets_player = false;
  Sample::Spawner sp; sp.id = "0AF00002"; sp.base = "critterSpawnFirefly24x7 000A3A5F"; sp.enabled = false;
  w.people = {ox}; w.spawners = {sp};
  auto wj = json(w, true);
  assert(wj.find("\"base\":\"ANW_Eco_Trike_D1 0A012345\",\"race\":\"\",\"aggression\":0,\"confidence\":0,\"targets_player\":false,\"killer\":\"\",") != std::string::npos);
  assert(wj.find("\"spawners\":[{\"id\":\"0AF00002\",\"base\":\"critterSpawnFirefly24x7 000A3A5F\",\"pos\":[0,0,0],\"enabled\":false}],\"stages\":{},\"items\":{},\"avs\":{}}") != std::string::npos);
  std::puts("handstate ok");
  return 0;
}
