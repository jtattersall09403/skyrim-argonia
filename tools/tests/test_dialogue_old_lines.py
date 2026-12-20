"""Lines on main before the owner's ruling of 2026-12-20 are never judged ("I don't ever want to rewrite them.
Rulings apply to new dialogue going forward"); a new or changed line is judged by every dialogue check."""
import importlib.util
import pathlib
import sys

from tools.argonia_world import old_lines, personality

DIR = pathlib.Path(__file__).resolve().parents[2] / ".claude/skills/dialogue-write"
sys.path.insert(0, str(DIR))
spec = importlib.util.spec_from_file_location("dlint_old", DIR / "lint.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)

OLD = "Nobody comes here, and nobody leaves, and the walk is long, traveller."
NEW = "Nobody fishes there, and no one asks why, traveller."


def _old(monkeypatch, *texts):
    keys = frozenset(old_lines.line_key(t) for t in texts)
    monkeypatch.setattr(old_lines, "baseline", lambda: keys)
    monkeypatch.setattr(lint, "is_old", lambda t: old_lines.line_key(t) in keys)


def _store(tmp_path, rows):
    d = tmp_path / "newworld/story/talk/fen"
    d.mkdir(parents=True)
    for person, lines in rows.items():
        (d / f"fen.{person}.tsv").write_text("\n".join(f"{t}\t{x}" for t, x in lines) + "\n")
    return tmp_path


def test_the_set_rules_pass_over_old_lines_and_judge_new_ones(tmp_path, monkeypatch):
    root = _store(tmp_path, {"A": [("talk.work", OLD), ("talk.place", OLD)], "B": [("talk.work", NEW), ("talk.place", NEW)]})
    _old(monkeypatch, OLD)
    _counts, fails, _warns = lint.set_findings(root)
    assert fails and all("fen.A" not in f for f in fails)
    assert any("fen.B" in f for f in fails)


def test_the_per_line_lint_passes_over_an_old_line(tmp_path, monkeypatch, capsys):
    f = tmp_path / "lines.tsv"
    f.write_text("talk.work\tWe sell bread, fish, and salt.\n")
    _old(monkeypatch, "We sell bread, fish, and salt.")
    monkeypatch.setattr(sys, "argv", ["lint.py", str(f), "--race", "argonian"])
    assert lint.main() == 0
    f.write_text("talk.work\tWe sell reed, rope, and oil.\n")
    assert lint.main() == 1


def test_gimmicks_judge_only_a_speakers_new_replies(monkeypatch):
    by = {"talk.work": "Mind you, the nets are torn.", "talk.place": "Mind you, the weir is old."}
    monkeypatch.setattr(personality, "is_old", lambda t: True)
    assert personality.gimmicks("A", by) == []
    monkeypatch.setattr(personality, "is_old", lambda t: t == by["talk.work"])
    assert personality.gimmicks("A", by)
