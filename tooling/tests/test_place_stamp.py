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
    monkeypatch.setattr(S, "files_hash", lambda p, root=S.ROOT, by_bytes=False, raw_rows=False: (r / "newworld/places/helstrom/spaces/exterior/refs.jsonl").read_text())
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
    assert 'if [ "$rc" = 0 ]; then "$py" tooling/place_stamp.py write "$@"' in s and "write-if-only-main-reds" in s


def test_a_red_already_on_main_never_stops_another_lane_and_its_own_red_does(tmp_path, monkeypatch, capsys):
    """2026-12-08: a helper's Helstrom batch could not land for crates LOOK121/122 in walk 7H4P and the Phitt
    entrances 6EZ5AP3A/4SFCW5B5 floating, red on main and owned by another lane."""
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    monkeypatch.setattr(S, "files_hash", lambda p, root=S.ROOT, by_bytes=False, raw_rows=False: "h1")
    lane, main = tmp_path / "lane", tmp_path / "main"
    for root, lines in ((lane / "out/places/shards", ["helstrom.LOOK121 stands in walk 7H4P", "helstrom.6EZ5AP3A floats 40 over"]),
                        (main, ["helstrom.LOOK121 stands in walk 7H4P", "helstrom.6EZ5AP3A floats 40 over"])):
        (root / "helstrom/check_failures").mkdir(parents=True)
        (root / "helstrom/check_failures/footing.txt").write_text("\n".join(lines) + "\n")
    assert S.write_if_only_main_reds(["helstrom"], lane, main) == 0
    out = capsys.readouterr().out
    assert out.count("already on main") == 2 and (tmp_path / "state/place-checked/helstrom.h1").exists()
    (lane / "out/places/shards/helstrom/check_failures/doors.txt").write_text("door helstrom.SAFE1: sunk 30\n")
    (tmp_path / "state/place-checked/helstrom.h1").unlink()
    assert S.write_if_only_main_reds(["helstrom"], lane, main) == 1
    assert "NEW red of this change: helstrom: doors: door helstrom.SAFE1" in capsys.readouterr().out
    assert not (tmp_path / "state/place-checked/helstrom.h1").exists()


def test_the_stamp_stands_over_the_canonical_rewrite_and_a_rebase_that_touches_no_place_file(tmp_path, monkeypatch):
    """hel-land51/52 ran ~15 minutes before the one-second refusal; the stamp must survive the lane check's own
    canonical rewrite (rows reordered, keys reordered, a land row's vertices sorted) and anything outside the place."""
    import json
    import shutil
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    root = tmp_path / "r"
    src = Path(__file__).resolve().parents[2] / "newworld/places/outpost-m6-m66"
    shutil.copytree(src, root / "newworld/places/outpost-m6-m66")
    S.write(["outpost-m6-m66"], root)
    f = root / "newworld/places/outpost-m6-m66/people.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    f.write_text("".join(json.dumps(dict(reversed(list(r.items())))) + "\n" for r in reversed(rows)))   # keys and rows turned
    land = root / "newworld/places/outpost-m6-m66/land.jsonl"
    if land.exists():
        lr = [json.loads(x) for x in land.read_text().splitlines() if x.strip()]
        land.write_text("".join(json.dumps({**r, "verts": list(reversed(r.get("verts", [])))}) + "\n" for r in lr))
    (root / "docs").mkdir()
    (root / "docs/elsewhere.md").write_text("a rebase brought this in\n")             # outside the place
    assert S.stamped("outpost-m6-m66", root)
    f.write_text(f.read_text() + json.dumps({**rows[0], "id": "zz.new"}) + "\n")       # a real change: owed again
    assert not S.stamped("outpost-m6-m66", root)


def test_the_lane_check_never_demands_a_whole_place_build():
    """Owner, chat 2026-12-19: a place change joins main on its first lane check: the lane check judges the rows the
    branch changed (tools/places/lanecheck.py); the place's whole build and built checks run after landing."""
    gate = (Path(__file__).resolve().parents[1] / "land_gate.py").read_text()
    main = gate[gate.index("def main("):]
    assert "\"tooling/place_stamp.py\", \"check\"" not in main and "draft_check(pid" not in main
    assert "tools.places.lanecheck" in main


def test_a_refusal_says_which_file_and_row_changed_since_the_check_that_passed(tmp_path, monkeypatch):
    """Owner, 2026-12-09: a check that passed on the same content counts whatever rewrote the files; where content
    really changed, say which file and row, in the first second."""
    import json
    import shutil
    monkeypatch.setenv("ARGONIA_STATE", str(tmp_path / "state"))
    root = tmp_path / "r"
    shutil.copytree(Path(__file__).resolve().parents[2] / "newworld/places/outpost-m6-m66", root / "newworld/places/outpost-m6-m66")
    assert "no check of this place has passed" in S.changed_since("outpost-m6-m66", root)
    S.write(["outpost-m6-m66"], root)
    f = root / "newworld/places/outpost-m6-m66/people.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    rows[0]["name"] = rows[0].get("name", "") + " Jr"
    f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    said = S.changed_since("outpost-m6-m66", root)
    assert "people.jsonl: changed " + rows[0]["id"] in said


def test_a_change_of_a_services_words_owes_no_built_check_and_a_moved_ref_or_a_trainers_skill_still_does(tmp_path):
    """The guard of the place-check-by-inputs cure: the lane check demands the place's built check (a build, the
    geometry, doors, navmesh and footing checks) only for a change of what the build reads; a give's words in
    people.jsonl reach no build (tooling/place_stamp.as_built), and are judged by the draft check and services match."""
    import json
    r = tmp_path / "r"
    p = r / "newworld/places/helstrom"
    (p / "spaces/exterior").mkdir(parents=True)
    (p / "spaces/exterior/refs.jsonl").write_text('{"id":"a","pos":[0,0,0]}\n')
    row = lambda svc, start=8: json.dumps({"id": "h.1", "routine": [{"start": start}], "services": [svc]}) + "\n"  # noqa: E731
    (p / "people.jsonl").write_text(row({"seq": 25, "kind": "trader-apothecary", "detail": "balms and combs"}))
    sh = lambda c: subprocess.run(["bash", "-c", c], cwd=r, check=True, capture_output=True)   # noqa: E731
    sh(f"git init -q -b main && git add -A && {G} commit -qm base && git checkout -qb lane")
    (p / "people.jsonl").write_text(row({"seq": 25, "kind": "trader-apothecary", "detail": "balms, combs and oils"}))
    sh(f"git add -A && {G} commit -qm reword")
    assert S.risky("main", r) == []                                         # words alone: no build, no geometry
    (p / "people.jsonl").write_text(row({"seq": 25, "kind": "trader-apothecary"}))
    sh(f"git add -A && {G} commit -qm reference")
    assert S.risky("main", r) == []                                         # the copy dropped for the reference
    (p / "people.jsonl").write_text(row({"seq": 25, "kind": "trader-apothecary"}, start=9))
    sh(f"git add -A && {G} commit -qm day")
    assert S.risky("main", r) == ["helstrom"]                               # a person's day: built
    sh(f"git reset -q --hard HEAD~1 && {G} commit -q --allow-empty -m x")
    (p / "people.jsonl").write_text(row({"seq": 25, "kind": "trainer", "detail": "Journeyman Archery"}))
    sh(f"git add -A && {G} commit -qm trainer")
    assert S.risky("main", r) == ["helstrom"]                               # a trainer's skill is built from its words
    sh("git reset -q --hard HEAD~2")
    (p / "spaces/exterior/refs.jsonl").write_text('{"id":"a","pos":[0,0,64]}\n')
    sh(f"git add -A && {G} commit -qm mesh")
    assert S.risky("main", r) == ["helstrom"]                               # a moved piece: the whole built check
