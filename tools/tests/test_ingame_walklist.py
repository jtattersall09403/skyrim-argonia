"""tools/ingame/walklist.py: the one list of a session (always-hostile people out of the talk cards, the suggested
order, the one wake of a loop's turn), and the session film cut by its chapters (tools/ingame/walkfilm.py)."""
import json

from tools.ingame import walkfilm as W
from tools.ingame import walklist as L


def test_talk_cards_leave_out_the_always_hostile_and_talk_to_the_joinable_in_their_friendly_state(tmp_path):
    places, talk = tmp_path / "places", tmp_path / "talk"
    (places / "camp").mkdir(parents=True)
    (talk / "camp").mkdir(parents=True)
    rows = [{"id": "camp.A", "name": "Jeeta-Sakka", "aggression": "aggressive"},           # a guard who attacks on sight
            {"id": "camp.B", "name": "Hesseth"},
            {"id": "camp.C", "name": "Ruus", "aggression": "aggressive", "friendly_on_join": "the Naga"},
            {"id": "camp.D", "name": "Mute"}]                                               # no lines of his own
    (places / "camp" / "people.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    for pid in ("camp.A", "camp.B", "camp.C"):
        (talk / "camp" / f"{pid}.tsv").write_text("Greeting\thello\n")
    keep, left = L.talkers("camp", places, talk)
    assert [p["name"] for p in keep] == ["Hesseth", "Ruus"] and left == ["Jeeta-Sakka"]
    assert keep[1]["friendly_on_join"] == "the Naga"


def _c(card, kind, place=None, quest=None, fresh=False, walk=0):
    return {"card": card, "kind": kind, "place": place, "quest": quest, "fresh": fresh, "walk": walk, "stand": [],
            "look": "", "title": card}


def test_the_order_puts_new_game_cards_first_then_place_by_place_then_each_quest_whole():
    cards = [_c("quest:MN05", "quest", "helstrom", "mn05"), _c("talk:helstrom", "talk", "helstrom"),
             _c("fault:helstrom:F009", "fault", "helstrom", walk=2), _c("ask:loose", "ask"),
             _c("fault:helstrom:F001", "fault", "helstrom", walk=1), _c("ask:new-game", "ask", fresh=True),
             _c("fault:jal:F003", "fault", "jal"), _c("quest:MN04", "quest", "jal", "mn04")]
    assert [c["card"] for c in L.order(cards)] == [
        "ask:new-game", "fault:helstrom:F001", "fault:helstrom:F009", "talk:helstrom", "fault:jal:F003",
        "ask:loose", "quest:MN04", "quest:MN05"]


def test_a_card_names_its_place_from_its_words():
    names = {"helstrom": "helstrom", "ashgate landing": "outpost-m13-m65", "outpost-m13-m65": "outpost-m13-m65"}
    assert L.place_in("The trader's disc at Ashgate Landing's jetty", names) == "outpost-m13-m65"
    assert L.place_in("Roads free of grass province-wide", names) is None
    assert L.FRESH.search("A new game opens on the race, face and body screen")


def test_the_lead_is_woken_once_when_nothing_is_being_fixed_and_main_is_ready():
    g = {"cards": [{"card": "fault:a:F001"}], "waiting": ["fault:a:F002", "ask:x"], "fixing": []}
    line = L.wake_line(g, "abc1234567", True, {})
    assert line.startswith("a full update is ready: 3 cards (main at abc123456)")
    assert L.wake_line(g, "abc1234567", True, {"ready": "abc1234567"}) is None           # once per ready commit
    assert L.wake_line({**g, "fixing": ["ask:y"]}, "abc1234567", True, {}) is None       # something still being fixed
    assert L.wake_line(g, "abc1234567", False, {}) is None                               # main not ready
    assert L.wake_line({**g, "waiting": []}, "abc1234567", True, {}) is None             # nothing for an update


def test_the_session_film_is_cut_into_chapters_by_place_and_quest():
    ev = [{"t": 100, "kind": "start", "session": True},
          {"t": 110, "kind": "mark", "place": "jal-veesa"}, {"t": 115, "kind": "card", "card": "fault:jal-veesa:F022"},
          {"t": 120, "kind": "note", "text": "a"}, {"t": 130, "kind": "mark", "place": "jal-veesa"},
          {"t": 200, "kind": "mark", "quest": "mn04"}, {"t": 210, "kind": "note", "text": "b"},
          {"t": 300, "kind": "mark", "place": "jal-veesa"}, {"t": 310, "kind": "move", "label": "m"}]
    chs = W.chapters(ev)
    assert [(c["subject"], c["a"], c["b"]) for c in chs] == [("jal-veesa", 110, 200), ("quest-mn04", 200, 300),
                                                             ("jal-veesa", 300, float("inf"))]
    jal = W.subject_events(ev, chs, "jal-veesa")
    assert [e["t"] for e in jal] == [110, 115, 120, 130, 300, 310]           # both visits, nothing of the quest's
    assert [e["t"] for e in W.subject_events(ev, chs, "quest-mn04")] == [200, 210]


def test_a_card_chapter_falls_at_its_place_in_the_cut_film():
    sh = [{"a": 10.0, "b": 14.0}, {"a": 30.0, "b": 33.0}]
    assert W.cut_time(sh, 12.0) == 2.0 and W.cut_time(sh, 20.0) == 4.0 and W.cut_time(sh, 31.0) == 5.0
    assert W.cut_time(sh, 40.0) is None


def test_cut_session_files_one_film_per_subject_with_its_card_chapters(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    (tmp_path / "s1").mkdir()
    ev = [{"t": 1000.0, "kind": "start", "session": True}, {"t": 1010.0, "kind": "mark", "place": "jal-veesa"},
          {"t": 1011.0, "kind": "card", "card": "fault:jal-veesa:F022", "title": "the walkway's end"},
          {"t": 1012.0, "kind": "note", "text": "The steps meet the deck."},
          {"t": 1100.0, "kind": "mark", "quest": "mn04"}, {"t": 1105.0, "kind": "note", "text": "The quest starts."},
          {"t": 1200.0, "kind": "start", "t_video": 1000.0}]
    (tmp_path / "s1" / "log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    (tmp_path / "s1" / "raw.mkv").write_bytes(b"x")
    monkeypatch.setattr(W, "probe_secs", lambda p: 200.0)
    monkeypatch.setattr(W, "freezes", lambda p: [])
    monkeypatch.setattr(W, "has_audio", lambda p: False)
    made = []
    outs = W.cut_session("s1", render_fn=lambda raw, sh, kbps, out: (made.append(sh), out.write_bytes(b"film")),
                         stills=tmp_path / "no-stills", spots={})
    assert sorted(o.parent.name for o in outs) == ["s1--jal-veesa", "s1--quest-mn04"]
    idx = W.load_index(tmp_path / "index.json")
    assert idx["jal-veesa"]["file"] == "s1--jal-veesa/film.mp4" and idx["quest-mn04"]["quest"] == "mn04"
    film = json.loads((tmp_path / "s1--jal-veesa" / "film.json").read_text())
    assert film["chapters"][0]["card"] == "fault:jal-veesa:F022" and film["chapters"][0]["at"] is not None
    assert all(s["b"] <= 100.0 for s in made[0]) and all(s["a"] >= 100.0 for s in made[1])   # no footage crosses


def test_the_wake_gather_counts_only_cards_still_to_fix_and_leaves_the_last_steps_out():
    class P:
        ROOT = None
        load_pile = staticmethod(lambda r: {})
        pile_items = staticmethod(lambda r, p, n: [])
        cards_of = staticmethod(lambda p: {})
        state = staticmethod(lambda n: {"walk": {"live": False}, "cards": [
            {"id": "fault:a:F1", "state": "queued", "line": "x", "column": "waiting_update", "title": "t"}]})
    g = L.gather(1.0, P)
    assert g["fixing"] == [] and g["waiting"] == ["fault:a:F1"]
    assert L.wake_line(g, "abc1234567", True, {}).startswith("a full update is ready: 1 cards")
    P.state = staticmethod(lambda n: {"walk": {"live": False}, "cards": [
        {"id": "fault:a:F2", "state": "doing", "column": "fixing", "title": "t"},
        {"id": "fault:a:F1", "state": "queued", "column": "waiting_update", "title": "t"}]})
    assert L.wake_line(L.gather(1.0, P), "abc1234567", True, {}) is None

def test_where_the_walker_was_is_read_from_the_session_s_own_stills():
    spots = {"helstrom": (-76463.0, 52896.0), "jal-veesa": (-85560.0, 175700.0)}
    rooms = {"stewpot": "helstrom", "01dock3to4": "outpost-m13-m65"}
    out = {"worldspace": "ArgoniaBlackMarsh 0A000800"}
    assert W.place_at({**out, "pos": [-65200.0, 56680.0, 0]}, spots, rooms) == "helstrom"     # in the city, off its gate
    assert W.place_at({**out, "pos": [-20000.0, 100000.0, 0]}, spots, rooms) is None          # on the road between
    assert W.place_at({"worldspace": "", "cell": "ANP_StewPot 1B0153FE", "pos": [1, 2, 3]}, spots, rooms) == "helstrom"
    assert W._room_key("01dock3to4") == W._room_key("ANP_01dock3to4")
    states = [(10.0, "a", {"worldspace": "", "cell": "ANP_01dock3to4 1C018089", "pos": [0, 0, 0]}),
              (20.0, "b", {**out, "pos": [-85000.0, 175000.0, 0]}), (30.0, "c", {**out, "pos": [-85100.0, 175100.0, 0]}),
              (40.0, "d", {**out, "pos": [-76000.0, 53000.0, 0]})]
    assert [(m["t"], m["place"]) for m in W.auto_marks([], states, spots, rooms)] == [
        (10.0, "outpost-m13-m65"), (20.0, "jal-veesa"), (40.0, "helstrom")]
    # a quest is filmed whole wherever it goes: a place found from a still does not end its chapter; a mark does
    ev = [{"t": 5, "kind": "mark", "quest": "mn04"}, {"t": 20, "kind": "mark", "place": "jal-veesa", "auto": True},
          {"t": 50, "kind": "mark", "place": "helstrom"}]
    assert [c["subject"] for c in W.chapters(ev)] == ["quest-mn04", "helstrom"]


def test_a_session_in_two_parts_is_cut_into_one_film_a_subject_joined_in_order(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    for part, t0, evs in (("s2", 1000.0, [{"t": 1000.0, "kind": "start", "session": True},
                                          {"t": 1010.0, "kind": "mark", "place": "helstrom"},
                                          {"t": 1020.0, "kind": "note", "text": "One."}]),
                          ("s2b", 2000.0, [{"t": 2000.0, "kind": "start", "session": True},
                                           {"t": 2010.0, "kind": "note", "text": "Two."},
                                           {"t": 2050.0, "kind": "mark", "quest": "mn05"},
                                           {"t": 2060.0, "kind": "note", "text": "The quest."}])):
        (tmp_path / part).mkdir()
        (tmp_path / part / "raw.mkv").write_bytes(b"x")
        (tmp_path / part / "log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in
                                                           evs + [{"t": t0 + 99, "kind": "start", "t_video": t0}]))
    monkeypatch.setattr(W, "probe_secs", lambda p: 100.0)
    monkeypatch.setattr(W, "freezes", lambda p: [])
    monkeypatch.setattr(W, "has_audio", lambda p: False)
    rendered, joined = [], []
    outs = W.cut_session("s2", render_fn=lambda raw, sh, kbps, out: (rendered.append((raw.parent.name, out.name)),
                                                                      out.write_bytes(b"f")),
                         concat_fn=lambda parts, out: (joined.append([p.name for p in parts]), out.write_bytes(b"ff")),
                         stills=tmp_path / "none", spots={})
    assert sorted(o.parent.name for o in outs) == ["s2--helstrom", "s2--quest-mn05"]
    assert ("s2", "part-0.mp4") in rendered and ("s2b", "part-1.mp4") in rendered and ["part-0.mp4", "part-1.mp4"] in joined
    assert W.session_parts("s2") == ["s2", "s2b"] and W.next_part("s2") == "s2c"


def test_a_session_is_refused_without_room_for_its_film(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    assert W.recording_rate(tmp_path) == W.RATE_FLOOR
    assert "the play machine has 1.0 GB free" in W.disk_room(machine_free_mb=1000, here=tmp_path)
    monkeypatch.setattr(W, "SESSION_HOURS", 0)
    assert W.disk_room(machine_free_mb=1000, here=tmp_path) is None


def _raw(tmp_path, name, mb, first, **start):
    d = tmp_path / name
    d.mkdir()
    with (d / "raw.mkv").open("wb") as f:   # sparse: only the size is read
        f.truncate(int(mb * 1e6))
    (d / "log.jsonl").write_text(json.dumps({"t": 100, "kind": "start", **first, **start}) + "\n"
                                 + json.dumps({"t": 6100, "kind": "note"}) + "\n")


def test_a_showcase_recording_never_raises_a_sessions_rate(tmp_path):
    _raw(tmp_path, "showcase-x", 18300, {"showcase": True})   # 183 MB a minute over 100 minutes
    assert W.recording_rate(tmp_path) == W.RATE_FLOOR
    _raw(tmp_path, "session-x", 1000, {"session": True})      # 10 MB a minute
    assert W.recording_rate(tmp_path) == 10.0


def test_hours_scale_the_room_a_session_asks_for(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    full, quarter = W.disk_room(machine_free_mb=1000, here=tmp_path), W.disk_room(machine_free_mb=1000, here=tmp_path, hours=2)
    assert "7.7 GB is kept for 8 hours" in full and "1.9 GB is kept for 2 hours" in quarter and "--hours" in full


def test_no_full_update_wake_while_a_walk_session_is_live(tmp_path, monkeypatch):
    """2026-12-09: the walklist job woke the lead with "a full update is ready" in the middle of a live walk."""
    from tools.ingame import walkrecord as R
    g = {"fixing": [], "waiting": ["fault:a:F1"], "cards": []}
    assert L.wake_line(g, "abc1234567", True, {})
    assert L.wake_line({**g, "live": True}, "abc1234567", True, {}) is None
    home = tmp_path / "ws"
    monkeypatch.setattr(R, "HOME", home)
    R.write({"session": "s", "steps": [{"card": "fault:a:F1", "state": "todo"}]}, home)
    state = tmp_path / "state"
    state.mkdir()
    monkeypatch.setattr(L, "ready_commit", lambda st: "abc1234567")
    monkeypatch.setattr(L, "main_ready", lambda r: True)
    assert L.wake_check(g, state) is None and not (state / "agent-wake-pending").exists()


def test_every_ledger_write_in_the_main_tree_is_committed_by_path(tmp_path, monkeypatch):
    """2026-12-09: the walk's verdicts and a new row (F078, by faults add) sat uncommitted in the main tree; the board,
    made from origin/main, did not see them, and the main tree could not be levelled."""
    from tools.ingame import faults as F
    calls = []
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    (tmp_path / ".git").mkdir()
    (tmp_path / "newworld/places/town").mkdir(parents=True)
    monkeypatch.setattr(F, "REPO", tmp_path)
    monkeypatch.setattr(F.subprocess, "run", lambda cmd, **k: calls.append(cmd) or type("R", (), {"returncode": 0})())
    monkeypatch.setattr(F, "board_poke", lambda why: None)
    F.write("town", [], tmp_path / "newworld/places")
    assert calls[0][0].endswith("tooling/lane_commit.sh") and calls[0][-1] == "newworld/places/town/walk-faults.jsonl"


def test_a_still_taken_outside_a_rooms_walls_judges_nothing_in_it():
    """2026-12-09: a stand reached by `moveto` onto a door ref lands outside the room's shell; the walls read bare
    from there and the card was reopened falsely."""
    class Floor:
        def tri_at(self, x, y, z):
            return (0, 0.0) if 0 <= x <= 100 and 0 <= y <= 100 else (-1, None)
    where = dict(place_of=lambda cell: "helstrom", mesh_of=lambda place, space: Floor())
    room = {"cell": "ANP_HR12Pottery 1C0000AA", "worldspace": "", "pos": [50.0, 50.0, 0.0]}
    assert L.outside_room(room, "11500-a", **where) is None
    why = L.outside_room({**room, "pos": [-40.0, 50.0, 0.0]}, "11501-a", **where)
    assert "outside the walls of HR12Pottery" in why and "by its door" in why
    assert L.outside_room({**room, "worldspace": "ArgoniaBlackMarsh 0A000800"}, "x", **where) is None   # outdoors
    assert L.outside_room(room, "x", place_of=lambda c: "helstrom", mesh_of=lambda p, s: None) is None   # no mesh: no word


def test_the_script_log_is_read_for_a_backlog_before_a_script_driven_verdict():
    ok = L.papyrus(run=lambda cmd: "[12/09/2026 - 10:00:00AM] ARG_Quest script ran\n")
    assert "no script backlog" in ok and "now" in ok
    busy = L.papyrus(run=lambda cmd: "Suspended stack count is over our warning threshold\n"
                                       "[ (00012345)].ARG_Spawner.OnUpdate() - \"x.psc\" Line 10\n")
    assert "scripts backed up" in busy and "ARG_Spawner.OnUpdate" in busy


def test_a_stand_on_a_raised_floor_or_in_a_hole_of_the_mesh_is_in_the_room():
    """2026-12-09: stills in the Xanmeer's Runners' Room (the floor 148 over its walking mesh) and in the Seekhat
    Elders' Hut (a hole of the mesh) were refused as outside the walls."""
    from tools.places.look.mesh import Mesh
    # a 400 by 400 floor at z 0 with a 40-wide hole in its middle (two squares of triangles round it)
    V, T = [], []
    def quad(x0, y0, x1, y1):
        n = len(V)
        V.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)])
        T.extend([(n, n + 1, n + 2), (n, n + 2, n + 3)])
    quad(0, 0, 400, 180); quad(0, 220, 400, 400); quad(0, 180, 180, 220); quad(220, 180, 400, 220)
    m = Mesh(V, T, [(-1, -1, -1)] * len(T))
    assert L.inside_room(m, 200, 200, 0)          # in the hole round a table
    assert L.inside_room(m, 100, 100, 148)        # on a floor 148 over the mesh
    assert not L.inside_room(m, -40, 100, 0)      # beyond the wall: mesh on one side only
    assert not L.inside_room(m, 100, 100, 500)    # far over it: another storey


def test_a_walks_heavy_steps_take_the_top_class_unless_the_caller_set_one(monkeypatch):
    """2026-12-10 20:06: the walk's first step (a place's world build) waited ten minutes behind lane work while the
    play machine ran on the meter."""
    from tools.ingame import walklist as W
    monkeypatch.delenv("ARGONIA_HEAVY_PRIORITY", raising=False)
    monkeypatch.setattr(W, "gather", lambda: [])
    monkeypatch.setattr(W, "text", lambda g: "")
    W.main(["list"])
    import os
    assert os.environ["ARGONIA_HEAVY_PRIORITY"] == "1"
    monkeypatch.setenv("ARGONIA_HEAVY_PRIORITY", "3")
    W.main(["list"])
    assert os.environ["ARGONIA_HEAVY_PRIORITY"] == "3"


def test_listing_every_fault_card_of_the_real_ledgers_measures_no_stand_in_seconds(monkeypatch):
    """2026-12-10: every fault card judged every stand of its place twice, each judgement loading the place's game
    files; the listing grew past 12 GB on a 15 GB machine and never finished. The listing reads the stands' marks as
    the ledgers hold them: no stand is judged, every card of every real ledger listed in seconds."""
    import time
    import tracemalloc
    from tools.ingame import faults as F, stand_check as SC
    from tools.ingame import walklist as W
    monkeypatch.setattr(SC, "judge", lambda *a, **k: (_ for _ in ()).throw(AssertionError("a stand judged")))
    W._RETAKES.clear()
    cards = [(p.parent.name, r["id"]) for p in sorted(F.PLACES.glob("*/walk-faults.jsonl"))
             for r in F.read(p.parent.name) if r["state"] in F.RETAKEN]
    tracemalloc.start()
    t = time.time()
    for place, fid in cards:
        W.fault_card(place, fid)
    secs, peak = time.time() - t, tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert cards and secs < 20 and peak < 300 * 2 ** 20, (len(cards), secs, peak)


def test_begin_judges_the_cards_own_stands(monkeypatch):
    from pathlib import Path
    s = (Path(__file__).resolve().parents[2] / "tools/ingame/walklist.py").read_text()
    i = s.index("def begin(")
    assert "F.check_stands(m.group(1), m.group(2))" in s[i:i + 4000]


def test_the_wake_is_silent_without_the_owners_ask_fires_with_it_and_the_walks_end_clears_it(tmp_path, monkeypatch):
    """Owner, chat, 2026-12-13: the wake to update and walk "shouldn't do that unless we're in a planner session where
    I've asked for it"."""
    from tools.ingame import walkrecord as R
    home = tmp_path / "ws"
    monkeypatch.setattr(R, "HOME", home)
    state = tmp_path / "state"
    state.mkdir()
    monkeypatch.setattr(L, "STATE", state)
    monkeypatch.setattr(L, "ready_commit", lambda st: "abc1234567")
    monkeypatch.setattr(L, "main_ready", lambda r: True)
    g = {"fixing": [], "waiting": ["fault:a:F1"], "cards": [], "live": False}
    assert L.wake_check(g, state) is None and not (state / "agent-wake-pending").exists()
    assert "walk asked: no" in L.asked_text(state)
    L.ask("walk it all please", state)
    assert L.wake_check(g, state).startswith("a full update is ready: 1 cards")
    assert "a full update is ready" in (state / "agent-wake-pending").read_text()
    R.write({"session": "s", "steps": [{"card": "fault:a:F1", "state": "seen"}]}, home)
    L.end()
    assert L.asked(state) is None and not (state / "walk-asked.json").exists()
