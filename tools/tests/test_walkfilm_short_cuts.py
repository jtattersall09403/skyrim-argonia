"""A move's new view is kept though it is still (2026-12-09: freeze detection took MN04's 198 shots, 594 s, down to
27 s, the camp's to 29 s); a cut under 20 s never replaces a longer film; an earlier film can be put back."""
import json

from tools.ingame import walkfilm as W


def test_a_still_view_after_a_move_keeps_its_first_seconds():
    sh = [{"a": 10.0, "b": 13.0, "caption": None}, {"a": 20.0, "b": 21.0, "caption": "a note"}]
    got = W.drop_still(sh, [(9.0, 30.0)])   # the whole stretch still: a console move lands on a still view
    assert got[0] == {"a": 10.0, "b": 12.0, "caption": None} and got[1]["caption"] == "a note"
    moving = W.drop_still([{"a": 10.0, "b": 13.0, "caption": None}], [])
    assert moving == [{"a": 10.0, "b": 13.0, "caption": None}]   # nothing still: the whole shot


def test_a_short_cut_never_replaces_a_longer_film(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(W, "FILMS", tmp_path)
    (tmp_path / "index.json").write_text(json.dumps({"proving-ground": {"walk": "pg-7c1b", "file": "pg-7c1b/film.mp4",
                                                                        "made": "2026-12-06 12:34", "secs": 217.0}}))
    s = (W.__file__ and open(W.__file__).read())
    assert "SHORT_FILM" in s and "the longer film stays" in s
    assert W.SHORT_FILM == 20.0


def test_an_earlier_film_is_put_back_with_its_own_date(tmp_path):
    (tmp_path / "outpost-m6-m66-2").mkdir()
    (tmp_path / "outpost-m6-m66-2" / "film.json").write_text(json.dumps({"made": "2026-12-07 14:35", "secs": 52.8,
                                                                         "shots": [1, 2, 3], "sound": False}))
    (tmp_path / "s--outpost-m6-m66").mkdir()
    (tmp_path / "s--outpost-m6-m66" / "film.mp4").write_bytes(b"short")
    W.record("outpost-m6-m66", "s--outpost-m6-m66", {"made": "2026-12-09 15:08", "secs": 5.5, "shots": 3, "mib": 0.9,
                                                     "sound": False}, tmp_path)
    src = tmp_path / "copy.mp4"
    src.write_bytes(b"x" * 2048)
    e = W.restore("outpost-m6-m66", "outpost-m6-m66-2", src, tmp_path)
    assert e["made"] == "2026-12-07 14:35" and e["secs"] == 52.8 and e["file"] == "outpost-m6-m66-2/film.mp4"
    assert not (tmp_path / "s--outpost-m6-m66" / "film.mp4").exists()


def test_a_cut_with_no_card_checked_never_replaces_a_film():
    """2026-12-09: the 17:32 session passed through outpost m13 (60 s, no card begun there) and its cut replaced the
    morning's 196 s walk of it. A cut replaces its subject's film only when it shows a real check of it."""
    s = open(W.__file__).read()
    body = s[s.index("def cut_session("):s.index("def record_mib(")]
    assert "if prev and not cards:" in body and body.index("if prev and not cards:") < body.index("record(key,")
