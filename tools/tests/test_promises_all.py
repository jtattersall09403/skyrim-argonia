"""A landing is held for the promise faults it brings (any place, any file kind), never for those already on main."""
import json

from tools.places import promises_all


def test_only_new_faults_hold_a_landing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(promises_all, "all_faults", lambda: {"proving-ground": ["p131 None", "old one"]})
    main = tmp_path / "main.json"; main.write_text(json.dumps({"proving-ground": ["old one"]}))
    assert promises_all.main(["--new-against", str(main)]) == 1 and "p131 None" in capsys.readouterr().out
    main.write_text(json.dumps({"proving-ground": ["p131 None", "old one"]}))
    assert promises_all.main(["--new-against", str(main)]) == 0


def test_the_landing_check_runs_it_for_every_landing_not_only_quest_changes():
    from pathlib import Path
    s = (Path(__file__).resolve().parents[2] / "tooling/land_gate.py").read_text()
    i = s.index('"tools.places.promises_all"')
    assert "quest_text_changed" not in s[s.rindex("\n    if", 0, i):i]


def test_an_undrafted_place_is_held_for_stale_rows_not_for_open_ones(tmp_path, monkeypatch):
    for pid, drafted in (("planned", False), ("drafted", True)):
        d = tmp_path / pid; d.mkdir()
        (d / "promises.jsonl").write_text("{}\n")
        if drafted:
            (d / "place.json").write_text("{}")
    faults = ['promise p01 (the Xanmeer (at 0.78)): open: design.md', 'promise p02: says place note look: "x", which is '
              'no longer said (the words changed or went: judge them again)']
    monkeypatch.setattr(promises_all.promises, "faults", lambda pid, pdir: list(faults))
    got = promises_all.all_faults(tmp_path)
    assert got["drafted"] == faults
    assert got["planned"] == faults[1:]
