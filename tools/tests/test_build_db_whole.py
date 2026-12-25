"""A database build that stops part-way deletes and changes no table (tools/newworld/build_db.py)."""
import json
import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def test_a_build_that_fails_leaves_every_table_as_it_was(tmp_path, monkeypatch):
    from PIL import Image

    from tools.newworld import build_db
    from tools.newworld import frame as f
    root, out = tmp_path / "newworld", tmp_path / "out"
    shutil.copytree(REPO / "newworld/story/data/db", root / "story/data/db")
    shutil.copy(REPO / "newworld/story/data/schema.sql", root / "story/data/schema.sql")
    (out / "raster").mkdir(parents=True)
    (out / "symbols.json").write_text(json.dumps([]))
    (out / "cell_region.json").write_text(json.dumps({}))
    Image.new("L", (4, 4)).save(out / "raster" / "water.png")
    monkeypatch.setattr(f, "ROOT", root)
    monkeypatch.setattr(f, "OUT", out)

    def stop():
        raise RuntimeError("a source row is wrong")
    monkeypatch.setattr(build_db, "load_give_kinds", stop)
    d = root / "story/data/db"
    before = {p.name: p.read_bytes() for p in d.iterdir()}
    with pytest.raises(RuntimeError, match="a source row is wrong"):
        build_db.build()
    assert {p.name: p.read_bytes() for p in d.iterdir()} == before and len(before) > 100


def test_a_record_whose_gives_are_listed_anew_is_refused_until_its_people_follow():
    from tools.newworld import build_db
    people = [{"id": "p.1", "services": [{"seq": 0, "kind": "trader-apothecary"}, {"seq": 1, "kind": "trainer"}]},
              {"id": "p.2"}]
    old = [{"seq": 0, "give_kind_id": "trader-apothecary"}, {"seq": 1, "give_kind_id": "trainer"}]
    new = [{"seq": 0, "give_kind_id": "communion"}, {"seq": 1, "give_kind_id": "trainer"}]
    assert build_db.services_astray("p", old, people) == []
    assert ["p.1 serves give 0" in x for x in build_db.services_astray("p", new, people)] == [True]
    assert len(build_db.services_astray("p", new[:1], people)) == 2


@pytest.fixture
def folders(tmp_path, monkeypatch):
    """This machine's own folder and the small copies' folder, both empty."""
    from tools.newworld import frame as f
    from tools.newworld import made as M
    out, small = tmp_path / "out", tmp_path / "small"
    out.mkdir()
    small.mkdir()
    monkeypatch.setattr(f, "OUT", out)
    monkeypatch.setattr(M, "SMALL", small)
    monkeypatch.setattr(M, "_SAID", set())
    return out, small


def test_the_machines_own_file_is_read_before_the_small_copy(folders, capsys):
    from tools.newworld import made as M
    for d in folders:
        (d / "roads.json").write_text("{}")
    assert M.made("roads.json") == folders[0] / "roads.json"
    assert capsys.readouterr().err == ""


def test_a_small_copy_read_is_said_once_with_its_file(folders, capsys):
    from tools.newworld import made as M
    (folders[1] / "raster").mkdir()
    (folders[1] / "raster/water.png").write_bytes(b"x")
    assert M.made("raster/water.png") == M.made("raster/water.png") == folders[1] / "raster/water.png"
    said = capsys.readouterr()
    assert said.out == "" and len(said.err.splitlines()) == 1 and str(folders[1] / "raster/water.png") in said.err


def test_a_file_in_neither_folder_stops_the_command_and_is_named(folders):
    from tools.newworld import made as M
    with pytest.raises(SystemExit) as stop:
        M.made("borders.json")
    assert str(folders[0] / "borders.json") in str(stop.value) and stop.value.code != 0


def test_every_file_the_build_reads_of_the_map_has_its_small_copy():
    """Each name the build asks `made` for is committed, and the build loads travel through load_travel alone."""
    import re

    from tools.newworld import made as M

    code = {n: (REPO / "tools/newworld" / n).read_text() for n in ("build_db.py", "water_db.py")}
    names = {n for s in code.values() for n in re.findall(r'\bmade\("([^"]+)"\)', s)}
    assert len(names) == 9 and all((M.SMALL / n).is_file() for n in names)
    assert code["build_db.py"].count("travel.load(") == 1 and "    load_travel(w)\n" in code["build_db.py"]


def test_travel_reads_its_water_in_the_folder_it_was_found_in(folders, monkeypatch):
    from tools.newworld import build_db
    from tools.newworld import frame as f
    out, small = folders
    seen = []
    monkeypatch.setattr(build_db.travel, "load", lambda w: seen.append(f.OUT))
    for n in ("water_classified.png", "water_classified.json", "cell_region.json"):
        (small / n).write_text("x")
    build_db.load_travel(None)
    assert seen == [small] and f.OUT == out
    (out / "water_classified.json").write_text("x")      # half of the machine's own: its rows do not number the small raster
    with pytest.raises(SystemExit, match="not all of it"):
        build_db.load_travel(None)
    (out / "water_classified.png").write_text("x")
    build_db.load_travel(None)
    assert seen == [small, out]
    for n in ("water_classified.png", "water_classified.json"):      # its bodies alone: they number another raster
        (out / n).unlink()
    (out / "water_bodies.json").write_text("x")
    with pytest.raises(SystemExit, match="not all of it"):
        build_db.load_travel(None)


def test_a_clone_knows_which_isle_a_place_is_on(tmp_path, monkeypatch):
    """travel.homes reads the cells by region in a folder of its own naming, and answers nothing where they are not there."""
    from types import SimpleNamespace

    from tools.newworld import build_db, travel, worldspaces
    from tools.newworld import frame as f
    monkeypatch.setattr(f, "OUT", tmp_path)
    monkeypatch.setattr(worldspaces, "ROOT", tmp_path)
    rows = map(json.loads, (REPO / "newworld/story/data/db/place.jsonl").read_text().splitlines())
    places = {r["id"]: SimpleNamespace(**r) for r in rows}
    got = []
    monkeypatch.setattr(travel, "load", lambda w: got.append(travel.homes(places)))
    build_db.load_travel(None)
    assert set(got[0]) == set(places) and len(set(got[0].values())) > 1
    assert worldspaces.ROOT == f.OUT == tmp_path


def test_a_zero_is_written_without_a_sign(tmp_path):
    """Bites where SQLite gives a stored -0.0 back as it was (3.55); an older one drops the sign by itself."""
    from tools.argonia_world import db
    from tools.newworld import build_db
    root = tmp_path / "newworld"
    (root / "story/data/db").mkdir(parents=True)
    shutil.copy(REPO / "newworld/story/data/schema.sql", root / "story/data/schema.sql")
    w = db.load(root, db_dir=root / "none")
    w.insert("flora_class", id="tree", tilt_factor=-0.0, tilt_max_deg=5.0, sink_m=-0.25, about="a test")
    build_db.save_whole(w)
    row = (root / "story/data/db/flora_class.jsonl").read_text()
    assert '"tilt_factor":0.0' in row and '"sink_m":-0.25' in row and '"tilt_max_deg":5.0' in row
