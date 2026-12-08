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
    outs = W.cut_session("s1", render_fn=lambda raw, sh, kbps, out: (made.append(sh), out.write_bytes(b"film")))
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
        board_data = staticmethod(lambda n: {"checking": {}, "board": [
            {"id": "last:0", "state": "not started"}, {"id": "fault:a:F1", "state": "queued"}]})
    g = L.gather(1.0, P)
    assert g["fixing"] == [] and g["waiting"] == ["fault:a:F1"]
    assert L.wake_line(g, "abc1234567", True, {}).startswith("a full update is ready: 1 cards")
    P.board_data = staticmethod(lambda n: {"checking": {}, "board": [
        {"id": "fault:a:F2", "state": "doing"}, {"id": "fault:a:F1", "state": "queued"}]})
    assert L.wake_line(L.gather(1.0, P), "abc1234567", True, {}) is None
