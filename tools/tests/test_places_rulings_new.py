"""A ruling row gaining a machine rule lands only when every place it reaches holds it (or owes its findings)."""
import json
import subprocess

from tools.places import rulings as R


def test_a_new_machine_rule_names_each_place_that_breaks_it(tmp_path, monkeypatch):
    root = tmp_path
    places = root / "newworld/places"
    (places / "helstrom").mkdir(parents=True)
    (places / "rulings.jsonl").write_text(json.dumps({"id": "R1", "words": "no Nordic doors"}) + "\n")
    sh = lambda c: subprocess.run(["bash", "-c", c], cwd=root, check=True, capture_output=True)   # noqa: E731
    sh("git init -q -b main && git add -A && git -c user.email=a@b -c user.name=a commit -qm base")
    monkeypatch.setattr(R, "ROOT", root)
    from tools.places import variant
    monkeypatch.setattr(variant, "game_places", lambda p: ["helstrom"])
    monkeypatch.setattr(R, "place_pieces", lambda pid, places=None: [{"id": "helstrom.D1", "base": "b", "model": "x/nordicdoor.nif",
                                                                       "edid": "NordDoor", "kind": "door", "space": "exterior"}])
    monkeypatch.setattr(R, "materials", lambda *a, **k: {"nordic"})
    assert R.new_rule_faults("main", places) == []                     # no rule gained
    (places / "rulings.jsonl").write_text(json.dumps({"id": "R1", "words": "no Nordic doors", "source": "owner",
                                                       "rule": {"ban": {"words": ["nordic"]}}}) + "\n")
    monkeypatch.setattr(R, "breaks", lambda rule, p, mats: "nordic" in mats)
    bad = R.new_rule_faults("main", places)
    assert bad and bad[0].startswith("helstrom: helstrom.D1: breaks ruling R1")
