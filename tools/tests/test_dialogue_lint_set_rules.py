"""Set rules B06-contractions (warning), B76-address-only-in-greeting (error) and B77-nobody (counted like B42)."""
import importlib.util
import json
import pathlib
import sys

DIR = pathlib.Path(__file__).resolve().parents[2] / ".claude/skills/dialogue-write"
spec = importlib.util.spec_from_file_location("dlint2", DIR / "lint.py")
sys.path.insert(0, str(DIR))
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


def store(tmp_path, people, formal=()):
    d = tmp_path / "newworld/story/talk/town"
    d.mkdir(parents=True)
    for s, rows in people.items():
        (d / f"town.{s}.tsv").write_text("".join(f"{t}\t{x}\n" for t, x in rows))
    p = tmp_path / "newworld/places/town"
    p.mkdir(parents=True)
    (p / "people.jsonl").write_text("".join(json.dumps({"id": f"town.{s}", "register": "formal"}) + "\n" for s in formal))
    return tmp_path


def test_old_full_forms_ban_is_gone():
    ids = {b["id"] for b in lint._bans()}
    assert "B06-full-forms" not in ids and "B06-contractions" in ids


def test_contractions_warn_only_for_speakers_without_any(tmp_path):
    root = store(tmp_path, {"A": [("talk.x", "I do not know.")], "B": [("talk.x", "I don't know.")]})
    _c, fails, warns = lint.set_findings(root)
    assert fails == [] and len(warns) == 1 and "town.A " in warns[0] and "town.B" not in warns[0]


def test_formal_register_is_exempt(tmp_path):
    root = store(tmp_path, {"A": [("talk.x", "I do not know.")]}, formal=["A"])
    assert lint.set_findings(root)[2] == []


def test_address_fails_in_topic_not_in_greeting(tmp_path):
    root = store(tmp_path, {"A": [("talk.greet-stranger", "Good day, traveller."), ("talk.work", "The dock is east, traveller.")]})
    _c, fails, _w = lint.set_findings(root)
    assert len(fails) == 1 and "talk.work" in fails[0] and fails[0].startswith("B76")


def test_address_shapes():
    b = next(x for x in lint._bans() if x["id"].startswith("B76"))
    for t in ("Stranger, sit.", "Welcome, my friend.", "Friend. The ferry leaves.", "Go on, outlander, go."):
        assert lint.matches(b, t), t
    for t in ("I have a sister.", "Ask my brother Nakhoo.", "A stranger came."):
        assert not lint.matches(b, t), t


def test_nobody_once_per_person_and_one_in_three_per_place(tmp_path):
    n = ("talk.x", "Nobody goes there, I don't think.")
    p = ("talk.x", "I don't go.")
    _c, fails, _w = lint.set_findings(store(tmp_path / "a", {"A": [n, ("talk.y", "No one comes.")], "B": [p], "C": [p], "D": [p]}))
    assert any("B77" in f and "A uses it 2 times" in f for f in fails)
    _c, fails, _w = lint.set_findings(store(tmp_path / "b", {"A": [n], "B": [n], "C": [p], "D": [p], "E": [p]}))
    assert any("B77" in f and "2 of 5" in f for f in fails)
    _c, fails, _w = lint.set_findings(store(tmp_path / "c", {"A": [n], "B": [p], "C": [p]}))
    assert not any("B77" in f for f in fails)
