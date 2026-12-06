#include <cstdio>
#include <map>

#include "recorder.h"

using namespace argonia::recorder;

static int failed = 0;
#define CHECK(c) do { if (!(c)) { std::fprintf(stderr, "FAIL %s:%d %s\n", __FILE__, __LINE__, #c); ++failed; } } while (0)

static const char* kStation = R"(# a take inside
station pg-take-inside ARG_PG_TakeInside Take a thing in a room
step 1 speak to the keeper
when stage ARG_PG_TakeInside >= 10
expect objective ARG_PG_TakeInside 10 shown
expect alias ARG_PG_TakeInside bowl 000A01:ArgoniaProvingGround.esp
expect items player 000A02:ArgoniaProvingGround.esp = 0
step 2 take the bowl from the table
settle 3
when stage ARG_PG_TakeInside >= 20
expect done ARG_PG_TakeInside 20
expect objective ARG_PG_TakeInside 10 completed
expect items player 000A02:ArgoniaProvingGround.esp >= 1
expect quest ARG_PG_TakeInside completed
)";

int main() {
  // parsing
  auto p = parse(kStation);
  CHECK(p.errors.empty());
  CHECK(p.station.id == "pg-take-inside");
  CHECK(p.station.quest == "ARG_PG_TakeInside");
  CHECK(p.station.title == "Take a thing in a room");
  CHECK(p.station.steps.size() == 2);
  CHECK(p.station.steps[0].settle == 5.0);
  CHECK(p.station.steps[1].settle == 3.0);
  CHECK(p.station.steps[1].expect.size() == 4);
  CHECK(p.station.steps[1].expect[2].kind == Kind::Items && p.station.steps[1].expect[2].op == Op::Ge);
  // bad files say where and why
  auto bad = parse("station x Q t\nstep 1 a\nexpect objective Q ten shown\nexpect spell 01:A.esp maybe\nfrob\n");
  CHECK(bad.errors.size() == 4);  // three bad lines and the step with no 'when'
  CHECK(bad.errors[0].rfind("line 3:", 0) == 0);
  CHECK(parse("").errors.size() == 2);

  // the state, as a table the test changes
  std::map<std::string, std::string> state{
      {"stage ARG_PG_TakeInside >= 10", "0"}, {"objective ARG_PG_TakeInside 10 shown", "hidden"},
      {"alias ARG_PG_TakeInside bowl 000A01:ArgoniaProvingGround.esp", "000A01:ArgoniaProvingGround.esp"},
      {"items player 000A02:ArgoniaProvingGround.esp = 0", "0"}};
  auto read = [&](const Check& c) {
    // one answer per thing read, whatever the check wants of it
    std::string key = c.text;
    if (c.kind == Kind::Stage) key = "stage ARG_PG_TakeInside >= 10";
    if (c.kind == Kind::Objective) key = "objective ARG_PG_TakeInside 10 shown";
    if (c.kind == Kind::Items) key = "items player 000A02:ArgoniaProvingGround.esp = 0";
    auto it = state.find(key);
    return it == state.end() ? std::string() : it->second;
  };
  auto set = [&](const char* k, const char* v) { state[k] = v; };

  Walk w(p.station);
  // waits as long as the player takes: no time limit before the step begins
  CHECK(w.tick(0, read) == Status::Waiting);
  CHECK(w.tick(1000, read) == Status::Waiting);
  set("stage ARG_PG_TakeInside >= 10", "10");
  // began, the objective not yet shown: settling, not failed
  CHECK(w.tick(1001, read) == Status::Settling);
  CHECK(w.tick(1003, read) == Status::Settling);
  set("objective ARG_PG_TakeInside 10 shown", "shown");
  CHECK(w.tick(1004, read) == Status::Waiting);  // step 1 passed; step 2 waits
  CHECK(w.banner().find("step 2 of 2") != std::string::npos);
  // step 2: the take sets 20 but the item count never comes: fails after its 3 seconds, saying so
  set("stage ARG_PG_TakeInside >= 10", "20");
  state["done ARG_PG_TakeInside 20"] = "done";
  set("objective ARG_PG_TakeInside 10 shown", "completed");
  state["quest ARG_PG_TakeInside completed"] = "completed";
  CHECK(w.tick(2000, read) == Status::Settling);
  CHECK(w.tick(2002.9, read) == Status::Settling);
  CHECK(w.tick(2003.1, read) == Status::Fail);
  CHECK(w.first_mismatch() ==
        "Step 2 (take the bowl from the table): you should hold >= 1 of 000A02:ArgoniaProvingGround.esp, but hold 0.");
  CHECK(w.banner().rfind("FAIL: Take a thing in a room. Step 2", 0) == 0);
  CHECK(w.tick(3000, read) == Status::Fail);  // a failed walk stays failed
  // the log holds every check of each finished step, wanted and actual
  int ok = 0, fail = 0;
  for (const auto& l : w.lines()) { ok += l.find(" ok   ") != std::string::npos; fail += l.find(" FAIL ") != std::string::npos; }
  CHECK(ok == 6);    // three in step 1, three in step 2
  CHECK(fail == 2);  // the item line, and the closing FAIL line
  CHECK(w.lines().back().rfind("pg-take-inside FAIL Step 2", 0) == 0);

  // a clean walk passes
  Walk w2(p.station);
  set("objective ARG_PG_TakeInside 10 shown", "shown");
  set("stage ARG_PG_TakeInside >= 10", "10");
  set("items player 000A02:ArgoniaProvingGround.esp = 0", "0");
  CHECK(w2.tick(0, read) == Status::Waiting);
  set("stage ARG_PG_TakeInside >= 10", "20");
  set("objective ARG_PG_TakeInside 10 shown", "completed");
  set("items player 000A02:ArgoniaProvingGround.esp = 0", "1");
  CHECK(w2.tick(1, read) == Status::Pass);
  CHECK(w2.banner() == "PASS: Take a thing in a room");
  CHECK(w2.lines().back() == "pg-take-inside PASS pg-take-inside");

  // holds and plain words per kind
  Check alias = *parse("station a Q t\nstep 1 x\nwhen alias Q who filled\n").station.steps[0].when.begin();
  CHECK(holds(alias, "00ABCD:X.esp") && !holds(alias, "") && !holds(alias, "empty"));
  Check spell = parse("station a Q t\nstep 1 x\nwhen spell 0001:X.esp known\n").station.steps[0].when[0];
  CHECK(plain(spell, "unknown") == "you should know 0001:X.esp, but you do not");
  Check en = parse("station a Q t\nstep 1 x\nwhen enabled 0002:X.esp no\n").station.steps[0].when[0];
  CHECK(plain(en, "yes") == "0002:X.esp should be gone, but it is there");
  // the play clock stands still while the game is paused: a stage held by a message box for 30 s is not a miss
  PlayClock clock;
  CHECK(clock.advance(100, false) == 0);
  CHECK(clock.advance(100.25, false) == 0.25);
  CHECK(clock.advance(100.5, true) == 0.25);
  CHECK(clock.advance(100.75, false) == 0.5);
  // no tick for 30 s (a message box held the game, the ticks waiting behind it): not play
  CHECK(clock.advance(130.75, false) == 1.0);
  Walk w3(p.station);
  set("stage ARG_PG_TakeInside >= 10", "20");
  set("objective ARG_PG_TakeInside 10 shown", "shown");
  set("items player 000A02:ArgoniaProvingGround.esp = 0", "0");
  set("done ARG_PG_TakeInside 20", "not done");
  CHECK(w3.tick(clock.advance(131, false), read) != Status::Fail);
  CHECK(w3.tick(clock.advance(131.25, false), read) != Status::Fail);
  CHECK(w3.tick(clock.advance(170, false), read) != Status::Fail);
  double t = 170;
  for (int i = 0; i < 20; ++i) w3.tick(clock.advance(t += 0.25, false), read);  // 5 s of play with stage 20 not done
  CHECK(w3.tick(clock.advance(t += 0.25, false), read) == Status::Fail);
  // a step that only expects what it waits on proves nothing: the file is refused
  auto restated = parse("station a Q t\nstep 1 x\nwhen stage Q = 10\nexpect stage Q = 10\n");
  CHECK(restated.errors.size() == 1 && restated.errors[0].find("proves nothing") != std::string::npos);
  CHECK(parse("station a Q t\nstep 1 x\nwhen stage Q >= 10\nexpect stage Q = 10\n").errors.empty());
  // a station with steps judged by eye ends recorded, never a bare PASS
  auto eyed = parse("station a Q Talk in order\nstep 1 x\nwhen stage Q >= 10\nexpect done Q 10\neye 2 only the report is offered\n");
  CHECK(eyed.errors.empty() && eyed.station.eye.size() == 1);
  Walk w4(eyed.station);
  set("stage Q >= 10", "10");
  set("done Q 10", "done");
  CHECK(w4.tick(200, read) == Status::Pass);
  CHECK(w4.banner() == "RECORDED (not yet a pass): Talk in order. Still to judge by eye: step 2: only the report is offered.");
  CHECK(w4.lines().back() == "a RECORDED a");
  CHECK(log_name("pg-take-inside", "20261129T120000Z") == "ArgoniaProof-pg-take-inside-20261129T120000Z.log");

  if (failed) std::fprintf(stderr, "%d failed\n", failed);
  else std::puts("recorder: all passed");
  return failed ? 1 : 0;
}
