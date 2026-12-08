"""A change to a place's doors, units, land or people lands only when the place's own check passed on these files."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import place_stamp as S  # noqa: E402

G = "git -c user.email=a@b -c user.name=a"


def test_a_risky_change_asks_for_its_places_check_until_its_stamp_is_of_these_files(tmp_path, monkeypatch):
    r = tmp_path / "r"
    (r / "newworld/places/helstrom/spaces/exterior").mkdir(parents=True)
    (r / "newworld/places/helstrom/spaces/exterior/refs.jsonl").write_text("a\n")
    (r / "newworld/places/helstrom/notes.md").write_text("x\n")
    sh = lambda c: subprocess.run(["bash", "-c", c], cwd=r, check=True, capture_output=True)   # noqa: E731
    sh(f"git init -q -b main && git add -A && {G} commit -qm base && git checkout -qb lane")
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    monkeypatch.setattr(S, "files_hash", lambda p, root=S.ROOT: (r / "newworld/places/helstrom/spaces/exterior/refs.jsonl").read_text())
    (r / "newworld/places/helstrom/notes.md").write_text("y\n")
    sh(f"git add -A && {G} commit -qm notes")
    assert S.check("main", r) == []                               # not a door, unit, land or people row
    (r / "newworld/places/helstrom/spaces/exterior/refs.jsonl").write_text("b\n")
    sh(f"git add -A && {G} commit -qm door")
    bad = S.check("main", r)
    assert len(bad) == 1 and bad[0].startswith("helstrom:") and "check_my_place.sh helstrom" in bad[0]
    S.write(["helstrom"], r)
    assert S.check("main", r) == []                               # passed on exactly these files
    (r / "newworld/places/helstrom/spaces/exterior/refs.jsonl").write_text("c\n")
    sh(f"git add -A && {G} commit -qm again")
    assert len(S.check("main", r)) == 1                           # other files since: run it again


def test_check_my_place_stamps_on_green():
    s = (Path(__file__).resolve().parents[1] / "check_my_place.sh").read_text()
    assert '[ "$rc" = 0 ] && "$py" tooling/place_stamp.py write "$@"' in s
