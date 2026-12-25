"""The worldspaces plan (tools/newworld/worldspaces.py): membership, offsets, borders in open water, to_world, the
faults, crossings, and the travel network's refusal of a stop in another worldspace."""
import json
from types import SimpleNamespace

from tools.newworld import travel as T
from tools.newworld import travel_menu as M
from tools.newworld import worldspaces as W

CELL = W.CELL


def square(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


# a mainland of land cells -10..5 inside a limit of 12; an isle region at x 12..15 just past it, six cells of water between
LAND = square(-10, -6, 5, 6) | square(12, -2, 15, 2)
REGIONS = {"isle-r": square(12, -2, 15, 2), "main-r": square(-10, -6, 5, 6)}
CFG = {"mainland": {"edid": "Main", "limit": 12}, "clear_cells": 2, "scenery_cells": 4,
       "isles": [{"id": "isle", "edid": "Isle", "name": "The Isle", "regions": ["isle-r"], "margin_cells": 2}]}
PLACES = [{"id": "town", "world_x": 0.5 * CELL, "world_y": 0.5 * CELL},
          {"id": "keep", "world_x": 13.5 * CELL, "world_y": 1.5 * CELL}]


def inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def plan():
    return W.make(CFG, LAND, REGIONS, PLACES)


def test_membership_offset_and_to_world():
    p = plan()
    assert p["faults"] == []
    s = p["isles"][0]
    assert s["box"] == [10, -4, 17, 4] and s["offset"] == [-14, 0]
    assert p["places"] == {"keep": "Isle", "town": "Main"}
    assert W.of_cell(p, 13, 1) == 0 and W.of_cell(p, 7, 1) == W.MAINLAND   # inside the limit stays the mainland's
    assert W.of_cell(p, 11, 0) == W.MAINLAND and W.of_cell(p, 12, 0) == 0
    assert W.to_world(p, 13.5 * CELL, 100.0) == ("Isle", -0.5 * CELL, 100.0)
    assert W.to_world(p, 1.0, 2.0) == ("Main", 1.0, 2.0)
    assert W.of_place(p, "keep") == "Isle"


def test_borders_stop_in_open_water():
    p = plan()
    main = p["mainland"]["border"]
    # the limit square, notched two cells short of the isle's land at x 12 where the isle lies, whole elsewhere
    assert inside(main, 9.5 * CELL, 0) and not inside(main, 10.5 * CELL, 0) and inside(main, 11.5 * CELL, 10.5 * CELL)
    assert p["mainland"]["water_left_cells"] >= CFG["clear_cells"]
    isle = p["isles"][0]
    assert isle["water_left_cells"] >= CFG["clear_cells"]
    xs = [x / CELL - isle["offset"][0] for x, _ in isle["border"]]
    assert min(xs) == 10 and max(xs) == 18         # the whole box: the mainland's land at x <= 5 is further than two cells


def test_a_place_beyond_the_limit_in_no_isle_is_a_fault():
    p = W.make(CFG, LAND, REGIONS, PLACES + [{"id": "lost", "world_x": -30 * CELL, "world_y": 0}])
    assert any("lost" in f for f in p["faults"])


def test_outline_of_an_l_shape():
    pts = W.outline({(0, 0), (1, 0), (0, 1)})
    assert sorted(map(tuple, pts)) == sorted([(0, 0), (2, 0), (2, 1), (1, 1), (1, 2), (0, 2)])


def test_crossings_and_menu_rows(tmp_path):
    p = plan()
    net = {"routes": [{"a": "town", "b": "keep", "mode": "boat"}, {"a": "town", "b": "town", "mode": "boat"}]}
    assert W.crossings(p, net) == [{"a": "town", "b": "keep", "mode": "boat", "worlds": ["Main", "Isle"]}]
    (tmp_path / "map").mkdir()
    (tmp_path / "worldspaces.json").write_text(json.dumps(p))
    (tmp_path / "map/teleports.json").write_text(json.dumps({"teleports": [
        {"coc": "ANWKeep", "cell": [13, 1]}, {"coc": "ANWTown", "cell": [0, 0]}]}))
    (tmp_path / "net.json").write_text(json.dumps(net))
    (tmp_path / "menu.json").write_text(json.dumps({"root": "root", "pages": {"root": {"buttons": [{"page": "isle-isle"}]}}}))
    header = {"worlds": [{"edid": "Main", "borders": [8], "named": ["ANWTown"]}, {"edid": "Isle", "borders": [4], "named": ["ANWKeep"]}]}
    rows = W.readback_rows(tmp_path, header, tmp_path / "net.json", tmp_path / "menu.json")
    assert all(ok for _, _, ok, _ in rows), rows
    header["worlds"][1]["named"] = []
    assert not all(ok for _, _, ok, _ in W.readback_rows(tmp_path, header, tmp_path / "net.json", tmp_path / "menu.json"))


def test_the_travel_network_never_takes_a_stop_in_another_worldspace(monkeypatch):
    P = lambda x, y, **k: SimpleNamespace(world_x=x * CELL, world_y=y * CELL, siting="dry", on_water=False, name="n", **k)
    places = {"quay": P(4, 0), "keep": P(13, 1), "cove": P(14, 0)}
    monkeypatch.setattr(T, "homes", lambda pl: {"quay": "Main", "keep": "Isle", "cove": "Isle"})
    monkeypatch.setattr(T, "road_graph", lambda w, c: ({}, {}))
    N = {"stops": [{"place": "quay", "mode": "boat"}, {"place": "cove", "mode": "boat"}], "remote": []}
    rows = {r["place_id"]: r for r in T.approaches(None, N, places)}
    assert rows["keep"]["stop_place_id"] == "cove"
    monkeypatch.setattr(T, "homes", lambda pl: {"quay": "Main", "keep": "Isle", "cove": "Main"})
    places["cove"] = P(40, 0)       # the isle's only stop gone: the nearer mainland quay is still never its approach
    N["stops"] = [{"place": "quay", "mode": "boat"}]
    import pytest
    with pytest.raises(ValueError):
        T.approaches(None, N, places)


def test_the_travel_menu_pages_each_isle(monkeypatch, tmp_path):
    monkeypatch.setattr(M, "isles", lambda plugin, place: [({"id": "isle", "name": "The Isle"}, {"keep"})])
    tele = [{"kind": "place", "id": "keep", "what": "Keep", "coc": "ANWKeep"}, {"kind": "place", "id": "town", "what": "Town", "coc": "ANWTown"}]
    rows = {"region.jsonl": [{"id": "r", "name": "R"}], "place.jsonl": [{"id": "keep", "region_id": "r"}, {"id": "town", "region_id": "r"}]}
    for n, rs in rows.items():
        (tmp_path / n).write_text("\n".join(json.dumps(r) for r in rs))
    monkeypatch.setattr(M, "DB", tmp_path)
    doc = M.generate(tmp_path, tele)
    assert {"label": "Isles", "page": "isles"} in doc["pages"]["root"]["buttons"]      # one page for all of them: the first page's row is full
    assert {"label": "The Isle", "page": "isle-isle"} in doc["pages"]["isles"]["buttons"]
    assert [b["cell"] for b in doc["pages"]["isle-isle"]["buttons"] if "cell" in b] == ["ANWKeep"]


def test_an_isles_lod_settings_cover_its_worldspace_from_the_level_32_grid():
    s = plan()["isles"][0]                      # scenery box 6..21 x -8..8 in the mainland's numbering, offset -14
    x0, y0, stride, lo, hi = W.lod_settings(s)
    assert (x0, y0) == (-32, -32) and stride == 64 and x0 % 32 == 0
    sx0, sy0, sx1, sy1 = s["scenery_box"]
    assert x0 <= sx0 - 14 and x0 + stride > sx1 - 14 and y0 <= sy0 and y0 + stride > sy1


def test_exterior_names_the_isles_worldspace_and_its_numbers(tmp_path):
    p = plan()
    (tmp_path / "plugin").mkdir()
    (tmp_path / "plugin/worldspaces.json").write_text(json.dumps(p))
    W._PLAN.clear()
    assert W.exterior(13.5 * CELL, 7.0, tmp_path) == ("E00010:ArgoniaNewWorld.esm", -0.5 * CELL, 7.0)
    assert W.exterior(1.0, 2.0, tmp_path) == ("000800:ArgoniaNewWorld.esm", 1.0, 2.0)
    W._PLAN.clear()
    assert W.exterior(13.5 * CELL, 7.0, tmp_path / "none") == ("000800:ArgoniaNewWorld.esm", 13.5 * CELL, 7.0)


def test_the_split_follows_the_origin_one_worldspace_at_the_maps_own(tmp_path, monkeypatch):
    cfg = tmp_path / "ws.json"
    cfg.write_text(json.dumps(CFG))
    p = W.build(tmp_path, cfg, tmp_path, shift=(0, 0))       # reads no land, cells or places: none are there
    assert p["split"] is False and p["isles"] == [] and p["faults"] == []
    assert W.of_cell(p, 13, 1) == W.MAINLAND and W.to_world(p, 13.5 * CELL, 0.0) == ("Main", 13.5 * CELL, 0.0)
    (tmp_path / "plugin").mkdir()
    (tmp_path / "plugin/worldspaces.json").write_text(json.dumps(p))
    rows = W.readback_rows(tmp_path, {"worlds": [{"edid": "Main"}]})
    assert len(rows) == 1 and rows[0][2]
    from tools.newworld import frame
    monkeypatch.setattr(frame, "SHIFT", (0, 0))
    monkeypatch.setattr(W, "CONFIG", cfg)
    assert not W.split_now(cfg) and T.homes({}) == {}


def test_a_config_box_is_in_the_maps_numbering_and_takes_the_shift():
    from tools.newworld import worldspaces as w
    cfg = {"mainland": {"edid": "M", "limit_box": [4, -134, 9, -119]}, "isles": [{"id": "t", "box": [10, -134, 19, -119]}, {"id": "r", "regions": ["x"]}]}
    out = w._boxes_in_world(cfg, (-8, 166))
    assert out["mainland"]["limit_box"] == [-4, 32, 1, 47] and out["isles"][0]["box"] == [2, 32, 11, 47]
    assert "box" not in out["isles"][1] and cfg["mainland"]["limit_box"] == [4, -134, 9, -119]


def test_wrld_bounds_are_their_cells_as_skyrims_are():
    """NewWorldWorldspaces.cs `selftest`: a WRLD's NAM0/NAM9 (cells in Mutagen, x4096 on disk) enclose its grid cells,
    an isle's exactly (Skyrim.esm: Tamriel's cells x -57..61 -> -57..62); bounds written in units (4096 times too
    wide: DynDOLOD's Worldspace-Bounds error on the isles) or missing a cell fail."""
    import os
    import subprocess
    from pathlib import Path
    import pytest
    dotnet = Path.home() / ".dotnet"
    if not dotnet.exists():
        pytest.skip("~/.dotnet is absent")
    env = {**os.environ, "DOTNET_ROOT": str(dotnet), "PATH": f"{dotnet}:{os.environ['PATH']}",
           "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}
    repo = Path(__file__).resolve().parents[2]
    out = repo / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=repo, env=env,
                       capture_output=True, text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "newworld", "worldspaces", "selftest"], cwd=repo, env=env,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "worldspaces selftest: PASS" in r.stdout


def test_border_cells_by_bethesdas_rule():
    """NewWorldBorders.cs: a cell lists its worldspace's border when its square meets the border's inside; a square
    whose side or corner only touches the line from outside does not (`nwborders selftest`). With the game's data,
    the rule names exactly Bethesda's own border cells (Tamriel 5,610, Solstheim 599: `nwborders bethesda`)."""
    import os
    import subprocess
    from pathlib import Path
    import pytest
    dotnet = Path.home() / ".dotnet"
    if not dotnet.exists():
        pytest.skip("~/.dotnet is absent")
    env = {**os.environ, "DOTNET_ROOT": str(dotnet), "PATH": f"{dotnet}:{os.environ['PATH']}",
           "DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1"}
    repo = Path(__file__).resolve().parents[2]
    out = repo / "build" / "tests" / "ArgoniaPlugin"
    b = subprocess.run(["dotnet", "build", "-c", "Release", "-o", str(out), "tools/ArgoniaPlugin"], cwd=repo, env=env,
                       capture_output=True, text=True)
    assert b.returncode == 0, b.stdout[-2000:]
    r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "nwborders", "selftest"], cwd=repo, env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "nwborders selftest: PASS" in r.stdout, r.stdout + r.stderr
    data = Path(os.environ.get("ARGONIA_GAME_ROOT", Path.home() / "games/skyrimse")) / "Data"
    if (data / "Dragonborn.esm").exists():
        r = subprocess.run(["dotnet", str(out / "ArgoniaPlugin.dll"), "nwborders", "bethesda", str(data)], cwd=repo, env=env,
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr


def test_a_patch_run_never_takes_in_the_stages_before_it():
    """`run --patch border`: the border stage, the tools it waits for, and the stages that read the world file after
    it; never `esm` or any stage before it, however stale."""
    from tools.newworld import rebuild as R
    tree = R.Tree.__new__(R.Tree)
    tree.stages = R.STAGES
    tree.by_name = {s.name: s for s in R.STAGES}
    todo = list(R.order(R.STAGES))
    got = R.patch_todo(tree, todo, "border")
    assert got == ["tools", "border", "markers", "readback", "upload"], got   # the marker plugin is written over the new file
    assert "border" in [s.name for s in R.STAGES if s.patch]   # with the ecology and flora patches beside it


def test_the_place_deploy_holds_its_plugins_to_their_borders():
    """places_deploy.sh runs `nwborders check` over the world file, the place layer and the proving ground's plugin
    before anything is sent: a cell override or marker outside its border is a red of the run's one table, and
    nothing is saved or sent while it stands."""
    from pathlib import Path
    s = (Path(__file__).resolve().parents[2] / "infra/gpu-box/places_deploy.sh").read_text()
    i = s.index('nwborders check "${borders[@]}"')        # the run itself, never the line that says it was skipped
    assert '"$esm" "$esp"' in s and "ArgoniaProvingGround.esp" in s
    assert i < s.index('stream_raw') and 'red "borders:' in s[i:i + 300]
    assert i < s.index("reds_out || exit 1\n") < s.index("seal_make \"$lay_key\"")


def test_others_same_lets_a_regions_areas_alone_differ():
    from tools.argonia_world.esm import Record
    from tools.newworld.worldspaces import _kept
    a = Record("REGN", 0, 1, [("EDID", b"r\0"), ("RPLI", b"\0"), ("RPLD", b"1"), ("RDAT", b"m")])
    b = Record("REGN", 0, 1, [("EDID", b"r\0"), ("RPLI", b"\0"), ("RPLD", b"2"), ("RPLD", b"3"), ("RDAT", b"m")])
    assert _kept(a) == _kept(b)
    assert _kept(Record("REGN", 0, 1, [("EDID", b"r\0"), ("RDAT", b"x")])) != _kept(a)
    w = Record("WEAP", 0, 2, [("RPLD", b"1")])
    assert _kept(w) != _kept(Record("WEAP", 0, 2, [("RPLD", b"2")]))
