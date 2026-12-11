"""A walk session survives a crash at any moment: the live record (tools/ingame/walkrecord.py) is rewritten whole
after every step, a step is done only once its verdict is in its ledger, and judging again after a crash writes
nothing twice. The tool is killed (as a crash would) between any two of its writes, then resumed."""
import json

import pytest

from tools.ingame import walklist as L
from tools.ingame import walkrecord as R


class Crash(BaseException):
    pass


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A session of three cards and a two-stage quest, its fault ledger a file, its stills on the build VM."""
    monkeypatch.setattr(R, "HOME", tmp_path / "session")
    monkeypatch.setattr(L, "JUDGED", tmp_path / "judged.jsonl")
    led = tmp_path / "ledger.json"
    led.write_text(json.dumps({"F001": [], "F002": []}))

    class FakeFaults:
        STILLS = tmp_path / "stills"

        @staticmethod
        def check_stands(place, fid=None, places=None):
            return []

        @staticmethod
        def _say_bad(place, bad):
            pass

        @staticmethod
        def read(place, places=None):
            return [{"id": k, "state": "cured", "log": [{"state": "cured"}] + v} for k, v in json.loads(led.read_text()).items()]

        @staticmethod
        def move(place, fid, to, note, still, what, also=None, doubt=None):
            d = json.loads(led.read_text())
            d[fid].append({"state": "seen" if to == "seen" else "reopened", "still": int(still),
                           **({"what": what} if to == "reopen" else {})})
            led.write_text(json.dumps(d))
            return {"state": d[fid][-1]["state"]}

        @staticmethod
        def still(n):
            return f"{int(n):03d}-x", {}
    FakeFaults.STILLS.mkdir()
    for n in range(1, 10):
        (FakeFaults.STILLS / f"{n:03d}-x.json").write_text(json.dumps({"state": {"cell": "ANP_Room 1", "pos": [0, 0, 0]}}))
    import tools.ingame.faults as F
    for k in ("read", "move", "still"):
        monkeypatch.setattr(F, k, getattr(FakeFaults, k))
    monkeypatch.setattr(F, "STILLS", FakeFaults.STILLS)
    ws = []
    judge = L.judge   # every verdict here carries the walker's doubt worked through (place-walk, "Before a verdict")
    monkeypatch.setattr(L, "judge", lambda *a, **k: judge(*a, **{"doubt": "two more angles and nearer: the same", **k}))
    monkeypatch.setattr(L, "ledger_run", None, raising=False)
    monkeypatch.setattr(L, "film_event", lambda ev: None)
    monkeypatch.setattr(L, "film_sync", lambda: None)
    cards = [{"card": "fault:town:F001", "kind": "fault", "place": "town", "title": "a", "stand": ["coc x"]},
             {"card": "fault:town:F002", "kind": "fault", "place": "town", "title": "b", "stand": []},
             {"card": "item:118.9", "kind": "item", "place": None, "title": "c", "stand": []},
             {"card": "quest:MN09", "kind": "quest", "place": "town", "quest": "mn09", "title": "the quest", "stand": []}]
    forms = tmp_path / "forms"
    forms.mkdir()
    (forms / "quest.main.mn09.json").write_text(json.dumps({"quest": {"editor_id": "ARG_MN09"},
                                                            "stages": [{"number": 20, "journal": "two"},
                                                                       {"number": 10, "journal": "one"}]}))
    rec = R.new("s1", cards, forms, "abc")

    def crash_at(point):
        def crash(p):
            if p == point:
                raise Crash(p)
        monkeypatch.setattr(R, "crash", crash)

    status = tmp_path / "work-status.jsonl"
    monkeypatch.setattr(L, "STATUS", status)
    monkeypatch.setattr(L, "pile_check_step", lambda card, P=None: f"{card}:walked")

    def run_ok(args, **kw):                      # work_status: one mark a call, as the real one writes it
        ws.append(args)
        with status.open("a") as h:
            h.write(json.dumps({"item": args[3], "state": "done" if args[2] == "done" else "open",
                                "evidence": args[5]}) + "\n")
        class Done:
            returncode, stdout, stderr = 0, "", ""
        return Done()
    return {"led": led, "rec": rec, "crash_at": crash_at, "run": run_ok, "ws": ws}


def ledger(w):
    return json.loads(w["led"].read_text())


def test_the_steps_are_the_cards_and_each_quest_s_stages_in_order(world):
    rec = R.read()
    assert [(s["card"], s["stage"]) for s in rec["steps"]] == [
        ("fault:town:F001", None), ("fault:town:F002", None), ("item:118.9", None), ("quest:MN09", 10), ("quest:MN09", 20)]
    assert rec["steps"][4]["reach"][1] == "setstage ARG_MN09 10   # the stage before this one, then play on"
    with pytest.raises(SystemExit, match="still open"):
        R.new("s2", [], world["rec"] and R.HOME, None)            # one open session at a time


def test_a_crash_between_the_ledger_and_the_record_is_judged_again_and_written_once(world):
    world["crash_at"]("after-ledger")
    with pytest.raises(Crash):
        L.judge("fault:town:F001", "seen", "1")
    assert ledger(world)["F001"] == [{"state": "seen", "still": 1}]
    assert R.first_open(R.read())["card"] == "fault:town:F001"          # the record did not move: it is next again
    assert "step 1, fault:town:F001" in R.next_text(R.read())
    world["crash_at"](None)
    L.judge("fault:town:F001", "seen", "1")                               # the walker judges it again on resume
    assert ledger(world)["F001"] == [{"state": "seen", "still": 1}]      # nothing doubled
    assert R.read()["steps"][0]["state"] == "seen" and R.first_open(R.read())["card"] == "fault:town:F002"


def test_a_crash_while_the_record_is_written_leaves_the_last_whole_record(world):
    world["crash_at"]("after-tmp")
    with pytest.raises(Crash):
        L.judge("item:118.9", "seen", "2")
    assert R.read()["steps"][2]["state"] == "todo"                       # the old record, whole
    world["crash_at"](None)
    L.judge("item:118.9", "seen", "2")
    L.judge("item:118.9", "seen", "2")                                    # judged twice by a confused walker
    assert len(world["led"].parent.joinpath("judged.jsonl").read_text().splitlines()) == 1


@pytest.mark.parametrize("point", ["after-ledger", "after-tmp"])
def test_killed_between_any_two_steps_the_session_ends_with_every_verdict_once(world, point):
    plan = [("fault:town:F001", "seen", "1", None), ("fault:town:F002", "reopen", "3", None),
            ("item:118.9", "seen", "4", None), ("quest:MN09", "seen", "5", 10), ("quest:MN09", "seen", "6", 20)]
    for card, verdict, still, stage in plan:
        world["crash_at"](point)
        try:
            L.judge(card, verdict, still, "the leaf stands proud" if verdict == "reopen" else "", stage=stage,
                    run=world["run"])
        except Crash:
            pass
        world["crash_at"](None)                                           # resumed: the next open step is this one
        s = R.first_open(R.read())
        if s is not None and s["card"] == card and s.get("stage") == stage:
            L.judge(card, verdict, still, "the leaf stands proud" if verdict == "reopen" else "", stage=stage,
                    run=world["run"])
    rec = R.read()
    assert [s["state"] for s in rec["steps"]] == ["seen", "reopened", "seen", "seen", "seen"]
    assert ledger(world) == {"F001": [{"state": "seen", "still": 1}],
                             "F002": [{"state": "reopened", "still": 3, "what": "the leaf stands proud"}]}
    assert [a[2:4] for a in world["ws"]] == [["done", "quest:MN09:walked"]]   # the quest's verdict once, at its last stage
    assert R.next_text(rec).endswith("hand back.")


def test_a_quest_is_judged_in_its_stage_order_and_nothing_judged_is_done_again(world):
    with pytest.raises(SystemExit, match="stage order"):
        L.judge("quest:MN09", "seen", "5", stage=20)
    L.judge("fault:town:F001", "seen", "1")
    assert "already judged" in L.judge("fault:town:F001", "seen", "1")


def test_resume_starts_what_is_down_and_says_the_next_step(world):
    acts = []
    act = lambda cmd, timeout=None: acts.append((cmd, timeout)) or 0
    out = L.resume(probe=lambda: {"machine": "down", "game": False, "recording": False}, act=act)
    assert [c[-1] for c, _ in acts] == ["up", str(L.REPO / "tools/ingame/walk_ready.sh"), "--continue"]
    assert acts[1][1] == L.GAME_START_S          # the one start routine, within its own time, never --keep
    assert "Next: step 1, fault:town:F001" in out[-1] and "coc x" in out[-1]
    acts.clear()
    L.resume(probe=lambda: {"machine": "up", "game": True, "recording": True}, act=act)
    assert acts == []


def test_resume_with_the_game_down_fails_in_one_plain_line_when_the_start_does(world):
    """2026-12-10 22:19: resume with the game down hung 13 minutes, the first-person step nesting itself."""
    import pytest
    for rc, said in ((124, "ran past 15 minutes"), (3, "failed, exit 3")):
        with pytest.raises(SystemExit, match=said):
            L.resume(probe=lambda: {"machine": "up", "game": False, "recording": True}, act=lambda cmd, timeout=None: rc)


def test_the_first_person_steps_stills_never_call_it_again(monkeypatch, tmp_path):
    """hand.sh's head-in-view retry calls `hand.sh first`; that step's own stills run with the retry spent, so it can
    never nest itself."""
    from tools.ingame import first as F
    sh = (L.REPO / "tools/ingame/hand.sh").read_text()
    assert 'HAND_HEAD_RETRY=1 "$0" first' in sh
    seen = []

    def run(cmd, **k):
        seen.append((k.get("env") or {}).get("HAND_HEAD_RETRY"))
        raise F.subprocess.TimeoutExpired(cmd, k.get("timeout"))
    monkeypatch.setattr(F.subprocess, "run", run)
    import pytest
    with pytest.raises(SystemExit, match="did not answer"):
        F.main()
    assert seen == ["1"]


def test_a_quest_with_a_stage_reopened_is_reopened_once_at_its_last_stage(world):
    L.judge("quest:MN09", "reopen", "5", "Sesk stays in her open cage", stage=10, run=world["run"])
    assert world["ws"] == []                                            # a stage alone writes no ledger
    L.judge("quest:MN09", "seen", "6", stage=20, run=world["run"])
    L.judge("quest:MN09", "seen", "6", stage=20, run=world["run"])      # again: already judged
    assert [a[2:4] for a in world["ws"]] == [["open", "quest:MN09:walked"]]
    assert world["ws"][0][5].startswith("reopened: in the game, still 6: stage 10: Sesk stays in her open cage")



def test_the_film_s_closed_pieces_are_copied_off_as_they_close_and_joined_by_the_record(tmp_path):
    import shutil
    import subprocess
    from tools.ingame import walkfilm as W
    listing = "s1_0000.mkv,0.000000,180.000000\ns1_0001.mkv,180.000000,360.000000\n"
    assert W.to_fetch(listing, {"s1_0000.mkv"}) == ["s1_0001.mkv"]                   # only closed, only new
    assert W.to_fetch("s1_0002.mkv\ns1_0000.mkv\n", {"s1_0000.mkv"}, closing=True) == ["s1_0002.mkv"]
    if not shutil.which("ffmpeg"):
        pytest.skip("no ffmpeg here")
    seg = tmp_path / "s1" / "seg"
    seg.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=64x36:rate=15", "-t", "6",
                    "-c:v", "libx264", "-g", "15", "-f", "segment", "-segment_time", "2", "-reset_timestamps", "1",
                    str(seg / "s1_%04d.mkv")], check=True)
    raw = W.assemble(tmp_path / "s1")
    assert abs(W.probe_secs(raw) - 6.0) < 0.5 and not seg.exists()   # the pieces go once raw.mkv holds them


def test_a_save_is_made_at_each_place_arrival_and_quest_stage_and_offered_on_resume(world, monkeypatch):
    import tools.ingame.walkfilm as W
    made = []
    monkeypatch.setattr(W, "running", lambda: "s1")
    monkeypatch.setattr(W, "log_path", lambda w: world["led"].parent / "film-log.jsonl")
    monkeypatch.setattr(W, "append", lambda w, ev: None)
    (world["led"].parent / "film-log.jsonl").write_text("")

    def hand(args, **kw):
        made.append(args)
        class Done:
            returncode, stdout, stderr = 0, "009-save.jpg\n", ""
        return Done()
    monkeypatch.setattr(L.subprocess, "run", hand)
    L.begin("fault:town:F001")                         # arriving at town: a save
    L.judge("fault:town:F001", "seen", "1")
    L.begin("fault:town:F002")                         # still in town: none
    saves = [a[-2] for a in made if "-Console" in a]
    assert saves == ["save s1_001"]
    rec = R.read()
    assert rec["saves"][0]["after_step"] == 1 and rec["steps"][1]["state"] == "in hand"
    assert "load s1_001" in R.next_text(rec)


def test_a_later_verdict_in_the_session_replaces_the_earlier_and_both_are_kept(world):
    """2026-12-09: the walker had to withdraw a reopening (its stand was outside the room) and save a fuller one."""
    L.judge("fault:town:F001", "reopen", "1", "the walls bare")
    L.judge("fault:town:F001", "seen", "3")                               # withdrawn: seen from the doors' arrivals
    s = R.step_of(R.read(), "fault:town:F001")
    assert s["state"] == "seen" and s["stills"] == ["003-x"] and s["history"][0]["state"] == "reopened"
    assert [e["state"] for e in ledger(world)["F001"]] == ["reopened", "seen"]
    L.judge("fault:town:F002", "reopen", "4", "short")
    L.judge("fault:town:F002", "reopen", "4", "the fuller account of what the still shows")
    assert R.step_of(R.read(), "fault:town:F002")["words"].startswith("the fuller")
    assert len(ledger(world)["F002"]) == 2
    assert "already judged" in L.judge("fault:town:F002", "reopen", "4", "the fuller account of what the still shows")


def test_a_card_blocked_by_another_is_said_so_and_judged_once_unblocked(world):
    L.judge("item:118.9", "skip", None, "blocked by fault:town:F001: the hatch will not open")
    s = R.step_of(R.read(), "item:118.9")
    assert s["state"] == "not judgeable" and s["blocked_by"] == "fault:town:F001"
    L.judge("item:118.9", "seen", "5")
    assert R.step_of(R.read(), "item:118.9")["state"] == "seen"


def test_a_verdict_without_the_walkers_doubt_is_refused(world):
    """2026-12-10, the owner: before a fault or a 'good and done', ask whether the look could be wrong and check."""
    L.session()
    with pytest.raises(SystemExit, match="doubt"):
        L.judge("fault:town:F001", "seen", "1", doubt="")
    with pytest.raises(SystemExit, match="doubt"):
        L.judge("fault:town:F001", "seen", "1", doubt="none")
