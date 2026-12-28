"""Which placed bases get LOD and how (tools/newworld/world/lodplan.py), on Skyrim's and DynDOLOD's measured rules."""
import collections
from pathlib import Path

from tools.newworld.world import lodplan


def base(sig, obnd, model="argonia\\trees\\x.nif", copied=True, plugin="King of the Murkmire.esp", edid="X"):
    return {"sig": sig, "obnd": obnd, "model": model, "copied": copied, "plugin": plugin, "edid": edid}


BIG = [-300, -300, -20, 300, 300, 900]  # magnitude ~1150, Z2 900
HUGE = [-900, -900, -50, 900, 900, 900]  # magnitude ~1560
SMALL = [-40, -40, 0, 40, 40, 60]


def test_our_edid_follows_foreigncopy():
    assert lodplan.our_edid(base("TREE", BIG, edid="ArgoniaTreeKapok01")) == "ANW_KotM_ArgoniaTreeKapok01"
    assert lodplan.our_edid(base("TREE", BIG, copied=False, plugin="Black Marsh.esm", edid="01Willow")) == "01Willow"


def test_large_trees_get_billboards_whatever_their_record_path_or_plugin():
    # TexGen's own filter drops a base without "tree" in its model path; ours forces it (the walk-5 fault)
    assert lodplan.classify(base("TREE", BIG, model="landscape\\plants\\fern.nif"), 10, "understorey", set())[0] == "tree"
    assert lodplan.classify(base("STAT", BIG), 10, "canopy_tree", set())[0] == "tree"
    # a master's static tree too: our override of it carries the flag
    assert lodplan.classify(base("STAT", BIG, copied=False, plugin="Black Marsh.esm"), 10, "canopy_tree", set())[0] == "tree"


def test_rocks_and_logs_follow_skyrims_rules():
    assert lodplan.classify(base("STAT", HUGE), 5, "boulder", set())[0] == "object"
    assert lodplan.classify(base("STAT", BIG), 5, "boulder", set())[0] == "none"  # under 1,500: as Skyrim's RockL
    assert lodplan.classify(base("STAT", HUGE, model="Landscape\\Rocks\\RockL01.nif"), 5, "boulder", set())[0] == "none"
    assert lodplan.classify(base("STAT", HUGE), 5, "road_rock_pile", set())[0] == "none"
    assert lodplan.classify(base("STAT", BIG), 5, "log", set())[0] == "object"
    assert lodplan.classify(base("STAT", BIG, model="m\\rock.nif"), 5, "boulder", {"m\\rock.nif"})[0] == "own"
    assert lodplan.classify(base("STAT", SMALL), 5, "boulder", set())[0] == "none"
    assert lodplan.classify(base("FLOR", BIG), 5, "herb", set())[0] == "none"
    assert lodplan.classify(base("STAT", BIG), 0, "boulder", set())[0] == "none"  # not placed


def test_a_trdata_model_gets_no_object_lod_and_no_rule():
    # DynDOLOD reads TRdata\Mushrooms\x.nif as Meshes\mushrooms\x.nif, finds no file, exports no reference
    m = "TRdata\\Mushrooms\\tr_flora_acbranch_04.nif"
    assert lodplan.classify(base("STAT", BIG, model=m), 2, "mushroom", set())[0] == "none"
    assert lodplan.classify(base("STAT", BIG, model="mushrooms\\x.nif"), 2, "mushroom", set())[0] == "object"


def test_cypresses_whose_lod_models_are_another_trees_are_billboards():
    # journey-to-baan-malur's cypress2/4 LOD models are 0.64 as wide as the wider cypress2/4 that wins (lod_models.json)
    own = lodplan.own_lod_models()
    for n in (2, 4):
        m = f"landscape\\trees\\cypress{n}.nif"
        assert m not in own
        assert lodplan.classify(base("STAT", BIG, model=m), 9, "canopy_tree", own)[0] == "tree"


def test_a_lod_model_of_the_same_shape_is_found_where_dyndolod_looks():
    have = {"meshes\\lod\\rocks\\bigrock01_lod_0.nif"}
    read = lambda p: b"x" if p.lower() in have or ("meshes\\" + p.lower()) in have else None  # noqa: E731
    assert lodplan.lod_model("landscape\\rocks\\bigrock01.nif", read) == "lod\\rocks\\bigrock01_lod_0.nif"
    assert lodplan.lod_model("landscape\\rocks\\other.nif", read) is None


def test_full_models_are_refused_past_tamriels_per_block_budget():
    def row(src, model, refs, mag, lod8=False):
        return {"mech": "object", "source": src, "model": model, "refs": refs, "magnitude": mag, "lod8": lod8, "why": ""}
    rows = [row("a", "big.nif", 2, 3000), row("b", "log.nif", 100, 900)]
    blocks = {"a": {4: collections.Counter({(0, 0): 2}), 8: collections.Counter({(0, 0): 2})},
              "b": {4: collections.Counter({(0, 0): 100}), 8: collections.Counter({(0, 0): 100})}}
    lodplan.budget(rows, blocks, {"big.nif": 1000, "log.nif": 4562})  # 456,200 triangles in one block: refused
    assert rows[0]["mech"] == "object" and rows[1]["mech"] == "none" and "past Tamriel's" in rows[1]["why"]
    assert rows[0]["block_peak"][4] == 2000 <= lodplan.BUDGET[4]
    assert rows[1]["heavy"] and not rows[0].get("heavy")  # the refused model is owed a LOD model


def test_a_places_large_buildings_get_full_model_lod_and_its_small_pieces_and_trees_none():
    def ref(base, model, obnd, x=100.0):
        return {"base": base, "edid": base.split(":")[0], "model": model, "obnd": obnd, "pos": [x, 0.0, 0.0]}
    house = [-600, -600, 0, 600, 600, 700]  # diagonal ~1840, 700 high
    refs = [ref("H:KotM.esp", "argonia\\blackwood\\house1.nif", house), ref("H:KotM.esp", "argonia\\blackwood\\house1.nif", house, 5000.0),
            ref("T:KotM.esp", "landscape\\trees\\mangrove.nif", house), ref("P:KotM.esp", "clutter\\post.nif", [-20, -20, 0, 20, 20, 300]),
            ref("C:Skyrim.esm", "landscape\\rocks\\rockcliff02.nif", house), ref("R:Skyrim.esm", "landscape\\rocks\\rockl01.nif", house)]
    read = lambda p: b"x" if p == "landscape\\rocks\\rockcliff02_lod.nif" else None  # noqa: E731
    rows, blocks = lodplan.place_rows(refs, read, set())
    got = {r["edid"]: r["mech"] for r in rows}
    assert got == {"H": "object", "T": "none", "P": "none", "C": "own", "R": "none"}
    h = next(r for r in rows if r["edid"] == "H")
    assert h["refs"] == 2 and h["key"] == "H:KotM.esp" and not h["lod8"]
    assert blocks["places:H:KotM.esp"][4] == collections.Counter({(0, 0): 2})  # both in LOD4 block (0, 0)


def test_a_landmark_gets_its_own_reference_rule_at_three_levels_and_a_heavy_one_its_lod_model(tmp_path):
    hist = {"base": "A:KotM.esp", "edid": "Hist", "model": "argonia\\trees\\hist trees\\histtree01.nif", "sig": "ACTI",
            "obnd": [-900, -900, 0, 900, 900, 3000], "pos": [100.0, 0.0, 0.0], "landmark": True,
            "mask": "argonianwplaces.esp;00012345"}
    rows, blocks = lodplan.place_rows([hist], lambda p: None, set())
    (r,) = rows
    assert (r["mech"], r["lod8"], r["lod16"], r["mask"]) == ("object", True, True, "argonianwplaces.esp;00012345")
    assert "landmark:argonianwplaces.esp;00012345" in blocks   # its own row, apart from the model's other refs
    lodplan.budget(rows, blocks, {r["model"].lower(): 38018})  # the Hist's 38,018 triangles: past the LOD4 budget
    assert r["mech"] == "none" and r["heavy"]                  # owed a derived LOD model, which keeps its levels


def _coverage(tmp_path, plan_rows, billboards, export_rows):
    import json
    plugin, logs = tmp_path / "plugin", tmp_path / "logs"
    (plugin / "map").mkdir(parents=True)
    logs.mkdir()
    (plugin / "map" / "lodplan.json").write_text(json.dumps({"bases": plan_rows}))
    (logs / "DynDOLOD_SSE_BillboardsUsed_ArgoniaBlackMarsh.txt").write_text(
        "".join(f"{e} [TREE:0A000001] Billboard {'found' if ok else 'not found'} x\n" for e, ok in billboards))
    (logs / "LODGen_SSE_Export_ArgoniaBlackMarsh.txt").write_text(
        "".join("\t".join(["x"] * 9 + [e, "x", "x", "meshes\\" + full, lod4, "", "", "x"]) + "\n" for e, full, lod4 in export_rows))
    rc = lodplan.coverage(plugin, logs)
    return rc, json.loads((logs / "coverage.json").read_text())


def test_coverage_holds_each_base_to_the_mechanism_planned(tmp_path):
    def row(edid, mech, model, **kw):
        return {"edid": edid, "mech": mech, "model": model, "refs": 5, **kw}
    plan = [row("Palm", "tree", "t\\palm.nif"), row("Cliff", "object", "r\\cliff.nif"),
            row("Log", "lodmodel", "t\\log.nif", lod_model="lod\\t\\log_lod_0.nif"), row("Fern", "none", "p\\fern.nif")]
    good = [("Cliff", "r\\cliff.nif", "meshes\\r\\cliff.nif"), ("Log", "t\\log.nif", "meshes\\lod\\t\\log_lod_0.nif")]
    rc, doc = _coverage(tmp_path / "a", plan, [("Palm", True)], good)
    assert rc == 0 and doc["missing"] == [] and doc["rules"] == 2 and doc["rules_without_refs"] == []
    # a billboard not made, a rule that matched nothing, a derived model DynDOLOD did not draw from: each is a miss
    rc, doc = _coverage(tmp_path / "b", plan, [("Palm", False)], [("Log", "t\\log.nif", "meshes\\t\\log.nif")])
    assert rc == 1 and len(doc["missing"]) == 3 and doc["rules_without_refs"] == ["r\\cliff.nif"]


def test_a_base_with_a_texture_repair_is_planned_as_our_copy_of_it(tmp_path):
    import json
    plugin = tmp_path / "plugin"
    (plugin / "refs" / "flora").mkdir(parents=True)
    b = {"key": "11FE76:Black Marsh.esm", "ref": "Black Marsh.esm:01MANGROVE", "copied": False, "sig": "STAT", "edid": "01MANGROVE",
         "plugin": "Black Marsh.esm", "model": "landscape\\trees\\mangrove.nif", "obnd": BIG}
    rows = [dict(b, alt_textures=[{"shape": "s", "index": 1, "slots": ["a.dds"]}]),
            dict(b, ref="Black Marsh.esm:01MANGROVE2", edid="01MANGROVE2", key="11FE77:Black Marsh.esm")]
    (plugin / "refs" / "flora" / "bases.json").write_text(json.dumps({"build_id": "b", "key": "k", "bases": rows}))
    (plugin / "refs" / "flora" / "cy000.jsonl").write_text(
        "".join(json.dumps({"base": r["ref"], "cls": "canopy_tree", "x": 0, "y": 0}) + "\n" for r in rows))
    doc = lodplan.build(plugin, read=lambda p: None)
    got = {r["source"]: r for r in doc["bases"]}
    mine, masters = got["Black Marsh.esm:01MANGROVE"], got["Black Marsh.esm:01MANGROVE2"]
    # NewWorld.cs places the repaired base as ANW_BM_01MANGROVE: the flag and the billboard go to that record
    assert (mine["edid"], mine["plugin"], mine["key"], mine["mech"]) == ("ANW_BM_01MANGROVE", "ArgoniaNewWorld.esm", None, "tree")
    assert (masters["edid"], masters["plugin"], masters["key"], masters["mech"]) == ("01MANGROVE2", "Black Marsh.esm", "11FE77:Black Marsh.esm", "tree")


def test_coverage_reads_every_worldspace_and_fails_one_without_its_lists(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(lodplan, "far_form", lambda *a, **k: ([], []))
    plugin, logs = tmp_path / "plugin", tmp_path / "logs"
    (plugin / "map").mkdir(parents=True)
    logs.mkdir()
    (plugin / "worldspaces.json").write_text(json.dumps({"mainland": {"edid": "ArgoniaBlackMarsh"}, "isles": [{"edid": "ArgoniaAphonIsle"}]}))
    plan = [{"edid": "Palm", "mech": "tree", "model": "t\\palm.nif", "refs": 5},
            {"edid": "Cliff", "mech": "object", "model": "r\\cliff.nif", "refs": 5}]
    (plugin / "map" / "lodplan.json").write_text(json.dumps({"bases": plan}))

    def lists(world, bills, rows):
        (logs / f"DynDOLOD_SSE_BillboardsUsed_{world}.txt").write_text("".join(f"{e} [TREE:0A000001] Billboard found x\n" for e in bills))
        (logs / f"LODGen_SSE_Export_{world}.txt").write_text(
            "".join("\t".join(["x"] * 9 + [e, "x", "x", "meshes\\r\\cliff.nif", "meshes\\r\\cliff.nif", "", "", "x"]) + "\n" for e in rows))
    # the isle sorts first and holds none of the mainland's bases: they still count, from the mainland's lists
    lists("ArgoniaAphonIsle", ["Other"], ["Other"])
    lists("ArgoniaBlackMarsh", ["Palm"], ["Cliff"])
    assert lodplan.coverage(plugin, logs) == 0
    assert json.loads((logs / "coverage.json").read_text())["missing"] == []
    # an isle whose lists the run did not make or fetch is a fault of its own
    for f in logs.glob("*_ArgoniaAphonIsle.txt"):
        f.unlink()
    assert lodplan.coverage(plugin, logs) == 1


def test_preflight_matches_a_landmarks_reference_rule_and_plans_with_the_places(tmp_path, monkeypatch):
    import json
    plugin = tmp_path / "plugin"
    for d in ("map", "land", "refs/flora"):
        (plugin / d).mkdir(parents=True)
    (plugin / "land" / "manifest.json").write_text(json.dumps({"build_id": "b"}))
    (plugin / "refs" / "flora" / "bases.json").write_text(json.dumps({"build_id": "b"}))
    rows = [{"edid": "Hist", "mech": "object", "model": "h\\hist.nif", "refs": 1, "mask": "argonianwplaces.esp;00012345"},
            {"edid": "Hut", "mech": "object", "model": "h\\hut.nif", "refs": 3}]
    (plugin / "map" / "lodplan.json").write_text(json.dumps({"build_id": "b", "bases": rows}))
    (plugin / "map" / "DynDOLOD_SSE_argonianewworldesm.ini").write_text(
        "[Skyrim LODGen]\nLODGen1=argonianwplaces.esp;00012345,Full,Full,Full,None\nLODGen2=h\\hut.nif,Full,None,None,None\nLODGen3=h\\hist.nif,Full,None,None,None\n")
    seen = []
    monkeypatch.setattr(lodplan, "build_rows", lambda p, read, lm, places=None: seen.append(places) or rows)
    places = tmp_path / "ArgoniaNWPlaces.esp"
    assert lodplan.preflight(plugin, tmp_path / "none.json", read=lambda m: b"x", places=places) == 0
    assert seen == [places]


def test_far_form_expects_a_places_own_tree_billboards_and_lod_models(tmp_path):
    from tools.newworld.world import lodplan as L
    plan = {"bases": [
        {"edid": "Gland", "mech": "tree", "refs": 5, "model": "t\\gland.nif", "cls": "canopy_tree"},
        {"edid": "Gland", "mech": "none", "refs": 3, "model": "t\\gland.nif", "cls": "place"},
        {"edid": "Cypress", "mech": "own", "refs": 2, "model": "t\\cypress.nif", "cls": "place"}]}
    (tmp_path / "DynDOLOD_SSE_BillboardsUsed_W.txt").write_text(
        "Gland [STAT:0A00250E] Billboard found textures\\terrain\\lodgen\\black marsh.esm\\gland_0000250e.dds X 100x200 1\n"
        "Jungle [TREE:1B001074] Billboard found textures\\terrain\\lodgen\\argonianwplaces.esp\\jungle_00001074.dds X 100x200 1\n"
        "Gone [TREE:0A001111] Billboard found textures\\terrain\\lodgen\\argonianewworld.esm\\gone_00001111.dds X 100x200 1\n")
    stale, far = L.far_form(plan, tmp_path, read=lambda m: b"", extent=lambda m, r: (100.0, 200.0), names=["W"])
    assert stale == ["Gone: a billboard is drawn, the plan has no such base"]   # the world's own stale tree still fails
    assert far == []


def test_a_landmarks_model_gets_a_model_rule_so_dyndolod_draws_its_base():
    # DynDOLOD applies a reference rule only over the model rule that drew the base: the landmark's model needs one
    rows = [{"edid": "Hist", "mech": "object", "model": "H\\Hist.nif", "refs": 1, "mask": "ArgoniaNWPlaces.esp;00012345"},
            {"edid": "Hut", "mech": "own", "model": "h\\hut.nif", "refs": 3}]
    assert set(lodplan.rule_masks(rows)) == {"argonianwplaces.esp;00012345", "h\\hist.nif"}
    places = Path("ArgoniaNWPlaces.esp")
    assert lodplan.reference_rule_faults(rows, ["ArgoniaNWPlaces.esp;00012345", "h\\hist.nif"], places) == []
    f = lodplan.reference_rule_faults(rows, ["ArgoniaNWPlaces.esp;00012345"], places)
    assert len(f) == 1 and "passes its base over" in f[0]
    f = lodplan.reference_rule_faults(rows, ["ArgoniaNewWorld.esm;00012345", "h\\hist.nif"], places)
    assert any("not the places plugin" in x for x in f) and any("no planned landmark" in x for x in f)


def test_a_landmark_sharing_a_trees_model_is_drawn_whole_under_the_one_rule_for_all_trees():
    def mark(edid, model, n, t, **kw):
        return {"edid": edid, "mech": "object", "model": model, "refs": 1, "cls": "place", "landmark": True, "lod16": True, "lod8": True,
                "mask": f"ArgoniaNWPlaces.esp;0001234{n}", "triangles": t, **kw}
    rows = [mark("Hist", "h\\hist.nif", 5, 7000), mark("Temple", "t\\temple.nif", 6, 9000), mark("Great", "h\\great.nif", 7, 38018),
            {"edid": "HistTree", "mech": "tree", "sig": "TREE", "model": "H\\Hist.nif", "refs": 250, "lod16": "billboard"},
            {"edid": "GreatTree", "mech": "tree", "sig": "TREE", "model": "h\\great.nif", "refs": 9, "lod16": "billboard"},
            {"edid": "Oak", "mech": "tree", "sig": "TREE", "model": "t\\oak.nif", "refs": 9, "lod16": "billboard"}]
    lodplan.shared_tree_models(rows)
    assert [r["mech"] for r in rows[:3]] == ["object", "object", "none"] and rows[0]["tree_shared"] and rows[0]["lod16"]
    # the Hist's reference rule and its model's; its trees under the rule for all trees, which never names a model
    assert set(lodplan.rule_masks(rows)) == {"argonianwplaces.esp;00012345", "h\\hist.nif", "argonianwplaces.esp;00012346", "t\\temple.nif"}
    assert lodplan.ruled_trees(rows) == {"h\\great.nif": "billboard", "t\\oak.nif": "billboard", "tree": "billboard"}
    assert lodplan.reference_rule_faults(rows, ["ArgoniaNWPlaces.esp;00012345", "h\\hist.nif"], Path("ArgoniaNWPlaces.esp")) == []


def test_the_small_worlds_probe_is_a_landmark_beside_the_most_placed_billboarded_tree(tmp_path, monkeypatch):
    import json
    plugin = tmp_path / "newworld-small" / "plugin"
    (plugin / "refs" / "flora").mkdir(parents=True)
    (plugin / "refs" / "flora" / "bases.json").write_text(json.dumps({"bases": [
        {"ref": "K.esp:Shrub", "obnd": [-300, -300, 0, 300, 300, 500]}, {"ref": "K.esp:Palm", "obnd": [0, 0, 0, 1, 1, 1]}]}))
    (plugin / "refs" / "flora" / "cy+032.jsonl").write_text("\n".join(json.dumps(r) for r in [
        {"base": "K.esp:Shrub", "fid": "200010", "x": 5000.0, "y": 9000.0, "z": 10.0},
        {"base": "K.esp:Shrub", "fid": "200002", "x": 100.0, "y": 200.0, "z": 30.0}]))
    monkeypatch.setattr(lodplan, "triangles", lambda m, read: 3000)
    rows = [{"edid": "Shrub", "mech": "tree", "sig": "TREE", "model": "t\\Shrub.nif", "refs": 70, "source": "K.esp:Shrub"},
            {"edid": "Palm", "mech": "tree", "sig": "TREE", "model": "t\\palm.nif", "refs": 2, "source": "K.esp:Palm"}]
    blocks = {}
    lodplan.probe_row(plugin, rows, blocks, {}, read=None)
    lodplan.shared_tree_models(rows)
    p = rows[-1]
    assert p["edid"] == lodplan.PROBE_EDID and p["model"] == "t\\Shrub.nif" and p["probe"]["refs"] == [{"fid": lodplan.PROBE_REF, "pos": [356.0, 200.0, 30.0], "scale": 1.0}]
    assert p["mask"] == "ArgoniaNewWorld.esm;00000804" and p["tree_shared"] and p["mech"] == "object"
    assert set(lodplan.rule_masks(rows)) == {"argonianewworld.esm;00000804", "t\\shrub.nif"}
    assert blocks["probe:landmark"][4] == {(0, 0): 1}


def _place_row(src, model, refs, mag, tris, at):
    return {"mech": "object", "cls": "place", "source": src, "model": model, "refs": refs, "magnitude": mag, "lod8": False,
            "why": "", "triangles": tris, "edid": src}


def test_a_places_large_buildings_also_get_lod16_within_the_measured_budget():
    assert lodplan.BUDGET[16] == 14748  # Tamriel's LOD16 .bto p90 (48 blocks: p50 4,301, max 24,508)
    rows = [_place_row("a", "house.nif", 2, 1800, 1000, 0), _place_row("b", "hall.nif", 1, 1500, 7000, 0)]
    blocks = {s: {4: collections.Counter({(0, 0): n}), 8: collections.Counter({(0, 0): n}), 16: collections.Counter({(0, 0): n})}
              for s, n in (("a", 2), ("b", 1))}
    load = lodplan.budget(rows, blocks, {"house.nif": 1000, "hall.nif": 7000})
    lodplan.far_levels(rows, blocks, load, {}, {})
    a, b = rows
    assert a["mech"] == b["mech"] == "object" and a["lod8"] and a["lod16"]  # 7,000 then 9,000 in the one LOD16 block
    assert b["lod8"] and b["lod16"] and b["block_peak"][16] == 9000 <= lodplan.BUDGET[16]


def test_a_crowded_block_drops_its_smallest_buildings_lod16_first_and_keeps_their_lod4():
    big = _place_row("a", "tower.nif", 1, 2500, 9000, 0)
    small = _place_row("b", "hut.nif", 1, 1100, 6000, 0)
    rows = [small, big]
    blocks = {s: {4: collections.Counter({(i * 4, 0): 1}), 8: collections.Counter({(0, 0): 1}), 16: collections.Counter({(0, 0): 1})}
              for i, s in enumerate(("a", "b"))}  # two LOD4 blocks, one LOD8 and LOD16 block
    load = lodplan.budget(rows, blocks, {"tower.nif": 9000, "hut.nif": 6000})
    lodplan.far_levels(rows, blocks, load, {}, {})  # 15,000 in the far block, past 14,263 and 14,748
    assert big["lod16"] and big["lod8"]
    assert small["mech"] == "object" and not small["lod8"] and not small.get("lod16")  # LOD4 rule stays


def test_leafy_trees_get_a_lod16_billboard_and_bare_ones_none_but_the_mangroves_are_the_world_lanes():
    def tree(edid, model):
        return {"edid": edid, "mech": "tree", "model": model}
    rows = [tree("Kapok", "landscape\\trees\\kapok01.nif"), tree("Snag1", "landscape\\trees\\treesnag01.nif"),
            tree("DeadWillow", "landscape\\trees\\willow02.nif"), tree("01MANGROVEDEAD", "landscape\\trees\\mangrove01.nif"),
            tree("Leafless", "landscape\\trees\\oak.nif"), {"edid": "Rock", "mech": "object", "model": "r.nif"}]
    lodplan.tree_lod16(rows)
    assert [r.get("lod16") for r in rows] == ["billboard", "None", "None", "billboard", "None", None]
    assert "world_lane_owns" in rows[3]


def _far(rows, blocks, targets=None, made=None):
    load = {4: collections.Counter(), 8: collections.Counter()}
    lodplan.far_levels(rows, blocks, load, targets if targets is not None else {}, made or {})
    return load


def test_a_building_under_the_large_static_floor_is_drawn_at_lod16_alone():
    assert lodplan.is_building("argonia\\blackwood\\thatchhouse07.nif", 600, 300)
    assert lodplan.is_building("argonia\\blackwood\\plankwall02b.nif", 788, 150)
    assert not lodplan.is_building("argonia\\blackwood\\boat01.nif", 765, 300)
    assert not lodplan.is_building("architecture\\docks\\dockstrsol01.nif", 792, 69)
    assert not lodplan.is_building("argonia\\blackwood\\house1.nif", 300, 300)  # under the floor
    assert not lodplan.is_building("landscape\\trees\\treehouse.nif", 900, 500)


def _hut(src, model, mag, tris, refs=1):
    r = _place_row(src, model, refs, mag, tris, 0)
    r["lod4"] = False
    return r


def test_a_far_only_building_takes_its_full_model_when_the_block_has_room_else_a_derived_model_owed():
    a, b = _hut("a", "hut1.nif", 600, 3000), _hut("b", "hut2.nif", 500, 4000, refs=3)
    blocks = {s: {4: collections.Counter(), 8: collections.Counter(), 16: collections.Counter({(0, 0): n})} for s, n in (("a", 1), ("b", 3))}
    targets = {}
    load = _far([b, a], blocks, targets)
    assert a["mech"] == "object" and a["lod16"] and a["lod4"] is False and not a["lod8"]  # 3,000 fits
    # hut2: 3 x 4,000 = 12,000 beside 3,000 is past 14,748: its derived model, shrunk to the room left
    assert b["mech"] == "none" and b["far16"] == targets["hut2.nif"] and "owed" in b["why"]
    assert 12 <= targets["hut2.nif"] <= lodplan.LOD_MAX and load[16][(0, 0)] <= lodplan.BUDGET[16]
    made = {"hut2.nif": {"lod": "lod\\hut2_lod_0.nif", "target": targets["hut2.nif"], "triangles": targets["hut2.nif"]}}
    a2, b2 = _hut("a", "hut1.nif", 600, 3000), _hut("b", "hut2.nif", 500, 4000, refs=3)
    _far([b2, a2], blocks, {}, made)
    assert b2["mech"] == "lodmodel" and b2["lod_model"] == "lod\\hut2_lod_0.nif" and b2["lod4"] is False and b2["lod16"]


def test_a_block_with_no_room_drops_the_building():
    full = _hut("a", "tower.nif", 900, 14745)
    late = _hut("b", "hut.nif", 500, 4000)
    blocks = {s: {4: collections.Counter(), 8: collections.Counter(), 16: collections.Counter({(0, 0): 1})} for s in ("a", "b")}
    load = _far([late, full], blocks)
    assert full["lod16"] and late["mech"] == "none" and not late["lod16"] and "no room" in late["why"]
    assert load[16][(0, 0)] <= lodplan.BUDGET[16]


def test_a_kit_citys_merged_squares_share_its_blocks_and_its_unseen_carriers_take_nothing():
    def ref(model, obnd, x):
        return {"base": f"{abs(hash(model)) & 0xFFFFFF:06X}:P.esp", "edid": model.rsplit("\\", 1)[-1], "model": model, "obnd": obnd, "pos": [x, 100.0, 0.0]}
    big = [-1500, -1500, 0, 1500, 1500, 900]
    refs = [ref(f"Argonia\\Gideon\\blocks\\gideon_{i}_0.nif", big, 2800.0 * i) for i in range(20)]
    refs += [ref("Argonia\\Gideon\\solids\\ARGWall.nif", big, 10.0)] * 50 + [ref("Argonia\\Joined\\ab12.nif", big, 10.0)]
    rows, blocks = lodplan.place_rows(refs, lambda m: None, set())
    for r in rows:
        if r.get("square"):
            r["triangles"] = 90000
    sq = [r for r in rows if r.get("square")]
    assert len(sq) == 20 and all(r["mech"] == "none" for r in rows)         # nothing of the carriers or the joined things
    load, targets = lodplan.squares_first(rows, blocks, {})
    assert set(targets.values()) == {lodplan.SQUARE_MAX}                    # six of them in the fullest LOD4 block
    assert all(load[lvl][k] <= lodplan.CITY[lvl] for lvl in load for k in load[lvl])
    m = "argonia\\gideon\\blocks\\gideon_0_0.nif"
    lodplan.squares_first(rows, blocks, {m: {"lod": "lod\\x_lod_0.nif", "triangles": 580}})
    made = next(r for r in rows if lodplan._model(r) == m)
    assert made["mech"] == "lodmodel" and made["lod8"] and made["lod16"]    # its skyline and its look on the map
    city = lodplan.city_blocks(rows, blocks)
    assert lodplan.most(16, (0, 0), city) == lodplan.CITY[16] and lodplan.most(16, (9, 9), city) == lodplan.BUDGET[16]


def test_a_tree_whose_own_far_model_is_bark_alone_is_a_billboard_tree(monkeypatch):
    cut = {"t\\trees\\cyp.nif": 1.0, "t\\trees\\cyp_lod.nif": 0.0, "t\\trees\\knee.nif": 0.34, "t\\trees\\knee_lod.nif": 0.0,
           "t\\trees\\fir.nif": 0.9, "t\\trees\\fir_lod.nif": 0.8, "t\\rocks\\cliff.nif": 0.6, "t\\rocks\\cliff_lod.nif": 0.0}
    monkeypatch.setattr(lodplan, "cut_out", lambda m, read: cut.get(m))
    lodplan._lost.clear()
    read = lambda m: b"x" if m in cut else None  # noqa: E731
    assert [m for m in cut if "_lod" not in m and lodplan.lost_leaves(m, read)] == ["t\\trees\\cyp.nif"]
    lodplan._lost.clear()


def test_preflight_takes_a_plan_as_written_and_reads_each_trees_billboard_rule(tmp_path, monkeypatch, capsys):
    import json
    plugin = tmp_path / "plugin"
    for d in ("map", "land", "refs/flora"):
        (plugin / d).mkdir(parents=True)
    (plugin / "land" / "manifest.json").write_text(json.dumps({"build_id": "b"}))
    (plugin / "refs" / "flora" / "bases.json").write_text(json.dumps({"build_id": "b"}))
    rows = [{"edid": "Oak", "mech": "tree", "model": "t\\oak.nif", "refs": 9, "lod16": "billboard"},
            {"edid": "Hut", "mech": "object", "model": "h\\hut.nif", "refs": 3, "block_peak": {4: 10, 8: 0, 16: 10}}]   # numbers as the plan builds them
    (plugin / "map" / "lodplan.json").write_text(json.dumps({"build_id": "b", "bases": rows}))
    (plugin / "map" / "DynDOLOD_SSE_TexGen_Billboards_x.txt").write_text("x.esm;00000801;Oak,True\n")
    ini = plugin / "map" / "DynDOLOD_SSE_argonianewworldesm.ini"
    rule = "[Skyrim LODGen]\nLODGen1=t\\oak.nif,Billboard1,Billboard1,{},None\nLODGen2=h\\hut.nif,Full,None,Full,None\n"
    monkeypatch.setattr(lodplan, "build_rows", lambda *a, **k: rows)
    monkeypatch.setattr(lodplan, "leaf_kept", lambda *a: None)
    def run():
        return lodplan.preflight(plugin, tmp_path / "none.json", read=lambda m: b"x", names=[], tex=lambda t: None)
    ini.write_text(rule.format("Billboard1"))
    assert run() == 0, capsys.readouterr().out
    ini.write_text(rule.format("None"))                 # a leafy tree the map would not show
    assert run() == 1 and "the plan draws billboard on the map" in capsys.readouterr().out
    ini.write_text("[Skyrim LODGen]\nLODGen1=h\\hut.nif,Full,None,Full,None\n")
    assert run() == 1


def test_the_billboards_are_read_from_this_runs_object_lists_and_never_a_list_left_behind(tmp_path):
    import json
    plugin, logs = tmp_path / "plugin", tmp_path / "logs"
    (plugin / "map").mkdir(parents=True)
    logs.mkdir()
    (plugin / "map" / "lodplan.json").write_text(json.dumps({"bases": [
        {"edid": e, "mech": "tree", "refs": 10, "model": f"t\\{e.lower()}.nif", "cls": "canopy_tree"} for e in ("Oak", "Cypress", "Few")]}))
    (logs / "DynDOLOD_SSE_BillboardsUsed_ArgoniaBlackMarsh.txt").write_text(        # an earlier run's, every tree in it
        "".join(f"{e} [TREE:0A000001] Billboard found x\n" for e in ("Oak", "Cypress", "Few")))
    def row(e):
        t = f"textures\\terrain\\lodgen\\argonianewworld.esm\\{e.lower()}_00000001.dds"
        return "\t".join(["x"] * 9 + [e, "40", "", f"Meshes\\t\\{e.lower()}.nif", t, t, t, ""]) + "\n"
    (logs / "LODGen_SSE_Export_ArgoniaBlackMarsh.txt").write_text(row("Oak") * 10 + row("Few") * 3)
    (logs / "billboards.tsv").write_text("".join(f"textures\\terrain\\lodgen\\argonianewworld.esm\\{e}_00000001.dds\t100.5\t200\n" for e in ("oak", "few")))
    assert lodplan.main(["drawn", str(logs)]) == 0
    assert lodplan.coverage(plugin, logs, read=lambda m: None) == 1
    miss = json.loads((logs / "coverage.json").read_text())["missing"]
    assert len(miss) == 2 and "Cypress" in miss[0] and "got none" in miss[0] and "drawn for 3" in miss[1]


def test_a_tree_with_an_lod_model_dyndolod_would_find_is_a_fault():
    held = ["meshes\\landscape\\trees\\cypress1_lod.nif", "meshes\\lod\\t\\oak_0a1b2c3dpassthru_lod.nif", "meshes\\x\\ash2_lod_0.nif"]
    trees = [{"model": "argonia\\trees\\cypress1.nif"}, {"model": "t\\Oak.nif"}, {"model": "t\\ash.nif"}]
    f = lodplan.tree_lod_faults(trees, held, "\\landscape\\trees\\cypress1_lod,.mohidden")
    assert len(f) == 1 and "oak" in f[0]
    assert lodplan.tree_lod_faults(trees[:1], held) == []      # the settings as they stand


def test_a_tree_with_golden_leaves_is_not_bare_for_its_textures_name():
    def bare(m):
        return lodplan.is_bare({"edid": "ANW_X", "model": m})
    assert not bare("landscape\\trees\\gkbjungletreenew2v2browntwigs.nif") and not bare("landscape\\trees\\gkbjungletreenew11browntwigs.nif")
    assert bare("landscape\\trees\\gkbjungletreenew9v2twigs.nif") and bare("landscape\\trees\\leafless04.nif")


def test_a_building_dyndolod_would_draw_as_another_mods_of_the_same_file_name_is_a_fault(tmp_path):
    dome = {"edid": "Dome", "mech": "object", "model": "architecture\\Phitt\\Stronghold\\dome.nif", "refs": 9}
    farm = {"edid": "Farm", "mech": "object", "model": "Architecture\\Solitude\\Farms\\SFarmhouse01.nif", "refs": 1}
    ship = {"edid": "Ship", "mech": "lodmodel", "model": "Dungeons\\Ship\\Kat.nif", "lod_model": "lod\\dungeons\\ship\\kat_lod.nif", "refs": 1}
    held = ["meshes\\morrowind\\dome_lod.nif", "meshes\\lod\\solitude\\sfarmhouse01_lod.nif", "meshes\\lod\\ships\\kat_lod.nif"]
    f = lodplan.stranger_faults([dome, farm, ship], held, "")
    assert len(f) == 1 and f[0].startswith("Dome ")
    assert not lodplan.stranger_faults([dome, farm, ship], held)                 # the settings as they stand keep it out
    rc, doc = _coverage(tmp_path, [dome, farm, ship], [], [("Dome", "architecture\\phitt\\stronghold\\dome.nif", "meshes\\morrowind\\dome_lod.nif"),
                                                          ("Farm", "architecture\\solitude\\farms\\sfarmhouse01.nif", held[1]), ("Ship", "dungeons\\ship\\kat.nif", held[2])])
    assert len(doc["missing"]) == 1 and "another mod's" in doc["missing"][0]


def test_kelp_has_no_place_on_the_map_and_a_quest_states_piece_owes_no_far_form(tmp_path):
    rows = [{"edid": "Kelp", "mech": "tree", "model": "t\\kelp.nif", "cls": "seabed_plant"}, {"edid": "Oak", "mech": "tree", "model": "t\\oak.nif", "cls": "tree"}]
    lodplan.tree_lod16(rows)
    assert [r["lod16"] for r in rows] == ["None", "billboard"]
    hist = {"edid": "HistDead", "mech": "object", "model": "t\\hist.nif", "refs": 1, "landmark": True}
    assert _coverage(tmp_path / "a", [hist], [], [])[1]["missing"]
    assert not _coverage(tmp_path / "b", [{**hist, "state": True}], [], [])[1]["missing"]
    ref = {"base": "H:P.esp", "edid": "H", "model": "a\\hut.nif", "obnd": [-600, -600, 0, 600, 600, 700], "pos": [0.0, 0.0, 0.0]}
    assert lodplan.place_rows([{**ref, "state": True}], lambda p: None, set())[0][0]["state"]
    assert "state" not in lodplan.place_rows([{**ref, "state": True}, ref], lambda p: None, set())[0][0]


def test_a_places_hist_stands_in_as_the_forests_tree_of_its_model_whatever_a_quest_shows():
    m = "argonia\\trees\\Hist trees\\HistTree01.nif"
    forest = {"mech": "tree", "lod16": "billboard", "refs": 9, "edid": "ForestHist", "model": m, "source": "w"}

    def ref(n, pos, state):
        return {"model": m, "obnd": [0, 0, 0, 900, 900, 1700], "scale": 1.0, "pos": pos, "state": state, "mask": f"P.esp;00000{n}", "base": "b", "edid": n}
    got = lodplan.stand_ins([ref("901", [0, 0, 0], True), ref("902", [0, 0, 0], True), ref("903", [9e3, 0, 0], True), ref("904", [2e4, 0, 0], False)], [forest])
    assert [(s["ref"], s["as"]) for s in got] == [("p.esp:000901", "ForestHist"), ("p.esp:000904", "ForestHist")]      # 903: there only after its quest


def test_a_kit_ruin_with_far_models_of_its_own_is_on_the_map_where_its_block_has_room(monkeypatch):
    import collections
    monkeypatch.setattr(lodplan, "triangles", lambda m, read: 300)
    row = lambda e, m: {"edid": e, "cls": "place", "mech": "own", "model": m, "lod_model": "x_lod_0.nif", "high": 500, "magnitude": 800, "source": e}      # noqa: E731
    rows = [row("Ruin", "argonia\\gideon\\arggidruinfall.nif"), row("Rock", "argonia\\rock01.nif")]
    blocks = {e: {16: collections.Counter({(0, 0): 2})} for e in ("Ruin", "Rock")}
    lodplan.own_on_map(rows, blocks, {}, None, None)
    assert rows[0]["lod16"] is True and rows[0]["lod_triangles"] == 300 and not rows[1].get("lod16")
    full = [row("Ruin", "argonia\\gideon\\arggidruinfall.nif")]
    lodplan.own_on_map(full, blocks, {16: collections.Counter({(0, 0): lodplan.BUDGET[16]})}, None, None)
    assert not full[0].get("lod16")


def test_a_large_building_the_map_has_no_room_for_is_drawn_there_by_a_light_model_and_no_other_is_lost():
    def rows():
        return [dict(_place_row("a", "bighouse.nif", 1, 1500, 8000, 0), high=700), dict(_place_row("b", "farmhouse.nif", 1, 1400, 8000, 0), high=700)]
    blocks = {s: {4: collections.Counter({(i * 4, 0): 1}), 8: collections.Counter({(i * 8, 0): 1}), 16: collections.Counter({(0, 0): 1})}
              for i, s in enumerate(("a", "b"))}
    (big, late), targets = (rs := rows()), {}
    load = _far(rs, blocks, targets)
    assert big["lod16"] and big["mech"] == "object"
    assert late["mech"] == "object" and not late.get("lod16") and "owed for LOD16" in late["why"] and list(targets) == ["farmhouse.nif"]
    made = {"farmhouse.nif": {"lod": "lod\\farmhouse_lod.nif", "target": 741, "triangles": 200}}
    (big, late) = rs = rows()
    load = _far(rs, blocks, {}, made)
    assert big["lod16"] and big["mech"] == "object" and late["lod16"] and late["mech"] == "lodmodel" and late.get("lod4", True)
    assert load[16][(0, 0)] == 8200


def test_a_tree_only_a_quest_shows_takes_no_room_on_the_map():
    hist = dict(_place_row("h", "histtree.nif", 1, 2000, 9000, 0), tree_shared=True, landmark=True, lod16=True, state=True)
    blocks = {"h": {lvl: collections.Counter({(0, 0): 1}) for lvl in (4, 8, 16)}}
    load, _ = lodplan.squares_first([hist], blocks, {})
    assert load[4][(0, 0)] == 9000 and not load[16][(0, 0)]
    del hist["state"]
    assert lodplan.squares_first([hist], blocks, {})[0][16][(0, 0)] == 9000
