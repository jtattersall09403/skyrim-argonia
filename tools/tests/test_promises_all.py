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
