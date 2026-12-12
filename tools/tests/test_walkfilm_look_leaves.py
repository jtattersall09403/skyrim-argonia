"""A look said as the walker leaves captions the view looked at, never the next stop's (walk 5, 2026-12-11: the
Mat-Keepers' caption sat over the Causeway Watch's pot, the Boatmen's Lodge's over the Stew Pot's yard fire). Two
recording parts a day apart: each part's shots are in its own recording's seconds."""
from tools.ingame import walkfilm as W


def _part(t0, offset=0.0):
    """A walker arrives by console at a stop (a settled view), looks, says the note, and the console move to the next
    stop begins in the same second."""
    ev = [{"t": t0 + 100, "kind": "move", "label": "arr", "console": True},
          {"t": t0 + 110, "kind": "move-end", "label": "arr"},
          {"t": t0 + 112, "kind": "move", "label": "pot", "console": False},
          {"t": t0 + 120, "kind": "move-end", "label": "pot"},
          {"t": t0 + 130, "kind": "note", "look": True, "text": "The hut: the pot over a lit fire."},
          {"t": t0 + 130.1, "kind": "move", "label": "next", "console": True},
          {"t": t0 + 150, "kind": "move-end", "label": "next"},
          {"t": t0 + 160, "kind": "note", "look": True, "text": "The yard: the pot on its spit."},
          {"t": t0 + 160.05, "kind": "move", "label": "after", "console": True},
          {"t": t0 + 170, "kind": "move-end", "label": "after"}]
    return ev


def test_a_look_said_as_the_walker_leaves_covers_the_view_before_the_note():
    for t0 in (1_000_000.0, 1_000_000.0 + 22 * 3600):   # the first recording and a part started a day later
        sh = W.shots(_part(t0), t0, 300.0)
        hut = next(s for s in sh if s["caption"].startswith("The hut"))
        assert hut["b"] <= 130.0 + 0.01 and hut["a"] >= 110.0   # after the arrival, up to the note; none of the move
        yard = next(s for s in sh if s["caption"].startswith("The yard"))
        assert yard["a"] >= 151.5 and yard["b"] <= 160.01   # the stop the walker reached by console, not the next


def test_a_caption_said_before_a_console_move_still_reads_after_it():
    t0 = 5000.0
    ev = [{"t": t0 + 10, "kind": "note", "text": "Helstrom now. First the temple."},
          {"t": t0 + 10.5, "kind": "move", "label": "go", "console": True},
          {"t": t0 + 20, "kind": "move-end", "label": "go"}]
    sh = W.cut_shots(ev, t0, W.shots(ev, t0, 100.0), [])
    assert sh and sh[0]["a"] >= 20.0


def test_a_subjects_last_shot_never_runs_into_another_subjects_chapter():
    t0 = 1000.0   # the camp's chapter 0-100 s, Helstrom's 100-700 s, the camp's again 700-800 s
    ev = [{"t": t0 + 10, "kind": "note", "text": "The camp: a note near its chapter's end."},
          {"t": t0 + 750, "kind": "note", "text": "The camp again."}]
    chs = [{"subject": "camp", "a": t0, "b": t0 + 100}, {"subject": "helstrom", "a": t0 + 100, "b": t0 + 700},
           {"subject": "camp", "a": t0 + 700, "b": t0 + 800}]
    mine = [e for e in ev if any(c["subject"] == "camp" and c["a"] <= e["t"] < c["b"] for c in chs)]
    sh = W.clip_to_chapters(W.shots(mine, t0, 900.0), chs, "camp", t0)
    assert sh[0]["caption"].startswith("The camp: a note") and sh[0]["b"] <= 100.0
    assert all(not 100.0 < x["a"] < 700.0 and not 100.0 < x["b"] < 700.0 for x in sh)


def test_a_session_continues_only_on_the_update_it_started_on(tmp_path, monkeypatch):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    d = tmp_path / "session-20261210-2017"
    d.mkdir()
    (d / "log.jsonl").write_text('{"t": 1, "kind": "start", "session": true, "update": "aaa"}\n')
    assert W.continues("session-20261210-2017", "aaa")
    assert not W.continues("session-20261210-2017", "bbb")   # a newer update: a walk of its own, a film of its own
    old = tmp_path / "session-old"
    old.mkdir()
    (old / "log.jsonl").write_text('{"t": 1, "kind": "start", "session": true}\n')
    assert W.continues("session-old", "bbb")   # started before the update was recorded: as before


def test_the_newest_part_fills_the_budget_first_and_whole():
    def shot(part, a, check):
        return {"part": part, "a": a, "b": a + 10.0, "caption": "c", "check": check}
    sh = [shot(0, 0.0, "1 old"), shot(0, 200.0, "2 old"), shot(1, 0.0, "1 new"), shot(1, 200.0, "2 new")]
    kept, _ = W.fit(sorted(sh, key=lambda x: -x["part"]), target_mib=0.5)
    assert {x["check"] for x in kept if x["part"] == 1} == {"1 new", "2 new"}
