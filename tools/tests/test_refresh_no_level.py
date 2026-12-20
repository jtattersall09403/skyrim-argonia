"""A check's refresh (`--no-level`, run by tooling/check_my_quests.sh) never writes a tracked file: a place behind the
world is said to be main's to level and is built as committed (2026-12-20: a lane's quest check rewrote 78 of
Helstrom's rows, and the lane could not rebase)."""
import subprocess

from tools.places import refresh as R


def test_a_place_behind_the_world_is_said_and_left_and_git_stays_clean(tmp_path, monkeypatch, capsys):
    repo = tmp_path / "r"
    pdir = repo / "newworld" / "places"
    (pdir / "helstrom").mkdir(parents=True)
    rows = pdir / "helstrom" / "refs.jsonl"
    rows.write_text('{"id": "a"}\n')
    g = ["git", "-C", str(repo), "-c", "user.email=a@b", "-c", "user.name=a"]
    subprocess.run(g + ["init", "-q"], check=True)
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", "b"], check=True)

    def level(ids):   # what bringing it level does: rewrites the place's committed rows
        rows.write_text('{"id": "a", "moved": true}\n')
        return 0, list(ids)
    from tools.places import variant
    monkeypatch.setattr(R, "bring_level", level)
    monkeypatch.setattr(R, "ground_behind", lambda pid: True)
    monkeypatch.setattr(variant, "game_places", lambda p: ["helstrom"])
    monkeypatch.setattr(R, "plan_all", lambda ids, p, o: 1)   # stop after the levelling step
    R.main(["--no-level", "helstrom", "--places-dir", str(pdir), "--out", str(tmp_path / "out")])
    assert "helstrom is behind the world: main's to level" in capsys.readouterr().out
    assert subprocess.run(g + ["status", "--porcelain"], capture_output=True, text=True).stdout == ""
    R.main(["helstrom", "--places-dir", str(pdir), "--out", str(tmp_path / "out")])   # the levelling run does write
    assert subprocess.run(g + ["status", "--porcelain"], capture_output=True, text=True).stdout != ""
