"""tools/newworld/verify.py: a group that cannot run is a FAIL row naming why, never a crash; the table renders."""
from tools.newworld import verify as v


def test_section_turns_errors_into_fail_rows():
    rep = v.Report()

    @v.section(rep, "lod")
    def _a():
        raise FileNotFoundError("files.txt")

    @v.section(rep, "map")
    def _b():
        raise SystemExit("land manifest and landcover differ")

    @v.section(rep, "land")
    def _c():
        rep.row("land", "every cell has LAND", "3/3", True)

    assert [r["result"] for r in rep.rows] == ["FAIL", "FAIL", "PASS"]
    assert "files.txt" in rep.rows[0]["detail"] and "differ" in rep.rows[1]["detail"]
    md = rep.md()
    assert "1 PASS, 2 FAIL of 3" in md and "| land | every cell has LAND | 3/3 | **PASS** |" in md


def test_nif_textures_and_flow_names():
    raw = b"\x00\x05\x00\x00\x00textures\\landscape\\a.dds\x00junk\x01Data\\Textures\\b_n.DDS"
    assert v.nif_textures(raw) == {"textures\\landscape\\a.dds", "data\\textures\\b_n.dds"}
    assert v.FLOW.search("RiverWaterFlowNE") and v.FLOW.search("ANW_CreekWaterFlowNW") and not v.FLOW.search("DefaultMarshWater")


def test_ecology_rows(tmp_path):
    eco, d = tmp_path / "plugin/ecology", tmp_path / "dump"
    eco.mkdir(parents=True)
    d.mkdir()
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    assert rep.rows[0]["value"] == "no ecology" and rep.rows[0]["result"] == "PASS"
    (eco / "actors.json").write_text('{"actors":[{"name":"a","level":7}]}')
    (eco / "cy+001.jsonl").write_text('{"actor":"a","fid":"F00001","x":4100.0,"y":10.0,"z":5.0}\n')
    (d / "ecology.tsv").write_text("cx\\tcy\\tfid\\tx\\ty\\tz\\trz\\tbase\\tbase_edid\\tsig\n".replace("\\t", "\t")
                                   + "1\t0\tF00001\t4100.5\t10\t5\t0\tK\tANW_Eco_x\tNpc\n")
    (d / "eco_npcs.tsv").write_text("edid\tkey\tlevel_kind\tlevel\tstats_template\tautocalc\nANW_Eco_x\tK\tfixed\t7\tFalse\tFalse\n")
    (eco / "eco_authored.tsv").write_text("edid\taggression\n")   # the writer's record of each author's behaviour
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    assert all(r["result"] == "PASS" for r in rep.rows), rep.md()


def test_ecology_critter_rows(tmp_path):
    eco, d = tmp_path / "plugin/ecology", tmp_path / "dump"
    (eco / "critters").mkdir(parents=True)
    d.mkdir()
    (eco / "actors.json").write_text('{"actors":[]}')
    (eco / "critters/cy+001.jsonl").write_text('{"base":"Skyrim.esm:critterSpawnFirefly24x7","fid":"F00002","x":4100.0,"y":10.0,"z":5.0}\n')
    head = "cx\tcy\tfid\tx\ty\tz\trz\tbase\tbase_edid\tsig\n"
    (d / "eco_npcs.tsv").write_text("edid\tkey\tlevel_kind\tlevel\tstats_template\tautocalc\n")
    (d / "ecology.tsv").write_text(head + "1\t0\tF00002\t4100.5\t10\t5\t0\tK\tcritterSpawnFirefly24x7\tActivator\n")
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    assert all(r["result"] == "PASS" for r in rep.rows if "critter" in r["requirement"]), rep.md()
    (d / "ecology.tsv").write_text(head + "1\t0\tF00002\t4100.5\t10\t5\t0\tK\tSomethingElse\tActivator\n"
                                   + "1\t0\tF00003\t4100.5\t10\t5\t0\tK\tcritterSpawnFirefly24x7\tActivator\n")
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    assert sum(r["result"] != "PASS" for r in rep.rows if "critter" in r["requirement"]) == 2, rep.md()
    (eco / "critters/cy+001.jsonl").write_text('{"base":"Black Marsh.esm:01FleshFly1","fid":"F00002","x":4100.0,"y":10.0,"z":5.0}\n')
    (d / "ecology.tsv").write_text(head + "1\t0\tF00002\t4100.5\t10\t5\t0\tK\tANW_CritterSpawn_01FleshFly1\tActivator\n")
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    assert all(r["result"] == "PASS" for r in rep.rows if "critter" in r["requirement"]), rep.md()


def test_every_npc_of_the_file_is_judged_for_a_player_level_multiplier(tmp_path):
    eco, d = tmp_path / "plugin/ecology", tmp_path / "dump"
    eco.mkdir(parents=True)
    d.mkdir()
    (eco / "actors.json").write_text('{"actors":[]}')
    (d / "ecology.tsv").write_text("cx\tcy\tfid\tx\ty\tz\trz\tbase\tbase_edid\tsig\n")
    (d / "eco_npcs.tsv").write_text("edid\tkey\tlevel_kind\tlevel\tstats_template\tautocalc\nSomeModActor\tK\tpc_mult\t1\tFalse\tFalse\n")
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    bad = [r for r in rep.rows if "no NPC_ of our file" in r["requirement"]]
    assert len(bad) == 1 and bad[0]["result"] == "FAIL" and "SomeModActor" in bad[0]["detail"]


def test_dressing_rows(tmp_path):
    dr = tmp_path / "plugin/dressing"
    rep = v.Report()
    v.dressing_rows(rep, tmp_path / "plugin")
    assert rep.rows[0]["result"] == "PASS"
    dr.mkdir(parents=True)
    (dr / "manifest.json").write_text('{"refs": 12}')
    (dr / "check.json").write_text('{"fault_count": 0, "faults": []}')
    rep = v.Report()
    v.dressing_rows(rep, tmp_path / "plugin")
    assert [r["result"] for r in rep.rows] == ["PASS", "PASS"]
    (dr / "check.json").write_text('{"fault_count": 2, "faults": ["a", "b"]}')
    rep = v.Report()
    v.dressing_rows(rep, tmp_path / "plugin")
    assert rep.rows[-1]["result"] == "FAIL"


def test_flower_grass_thick():
    from tools.newworld import verify as v
    assert v.flower_grass_thick({"ANW_FF_ESpTulipRed": 100, "ANW_FF_ESuPoppy02Red": 40, "ANW_KotM_ALPAGrassFern01": 90}) == ["ANW_FF_ESpTulipRed"]


# ---- the split world: markers, regions and cells judged per worldspace

def _plan():
    return {"split": True, "places": {"a": "Main", "b": "Isle"},
            "isles": [{"id": "isle", "edid": "Isle", "box": [10, 10, 12, 12]}]}


def _reg(edid, ws=None, weathers=("W",), border=False):
    return {"edid": edid, "weathers": list(weathers), "map_name": "N", "music": "M", "sound_priority": 50, "sounds": 3,
            "worldspace": ws, "border": border}


def test_marker_row_counts_each_worldspace_by_its_places(monkeypatch):
    mks = [{"place": "a"}, {"place": "b"}]
    H = {"worlds": [{"edid": "Main", "map_markers": 1}, {"edid": "Isle", "map_markers": 1}]}
    assert v.marker_row(H, _plan(), mks, "Main")[2]
    H["worlds"][1]["map_markers"] = 0   # the isle's marker lost
    assert not v.marker_row(H, _plan(), mks, "Main")[2]
    H["worlds"] = [{"edid": "Main", "map_markers": 2}, {"edid": "Isle", "map_markers": 0}]   # in the wrong world
    assert not v.marker_row(H, _plan(), mks, "Main")[2]


def _regions():
    return [_reg("ANW_Region_sea", "Main"), _reg("ANW_Region_rock", "Main"), _reg("ANW_Region_rock_isle", "Isle"),
            _reg("ANW_RegionMus_town", "Main", weathers=()),
            _reg("MainBorderRegion", "Main", (), True), _reg("IsleBorderRegion", "Isle", (), True)]


def _intent():
    return {"regions": {"sea": {}, "rock": {}}, "cells": {"0,0": {"region": "sea"}, "11,11": {"region": "rock"}}}


def test_region_rows_pass_the_split_by_design():
    rows = v.region_rows({"regions": _regions()}, _intent(), _plan(), "Main")
    assert all(r[2] for r in rows), rows


def test_region_rows_catch_a_copy_that_differs_a_missing_copy_and_a_bad_border():
    rs = _regions(); rs[2]["music"] = "Other"
    assert not all(r[2] for r in v.region_rows({"regions": rs}, _intent(), _plan(), "Main"))
    rs = [r for r in _regions() if r["edid"] != "ANW_Region_rock_isle"]
    assert not v.region_rows({"regions": rs}, _intent(), _plan(), "Main")[0][2]
    rs = _regions(); rs[5]["weathers"] = ["W"]
    assert not v.region_rows({"regions": rs}, _intent(), _plan(), "Main")[-1][2]
    rs = _regions()[:-1]   # the isle has no border
    assert not v.region_rows({"regions": rs}, _intent(), _plan(), "Main")[-1][2]


def test_region_rows_plan_a_copy_for_each_region_of_the_isles_scenery_box():
    # the mainland's sea at 0,0 shows on the isle as scenery: the isle holds its copy, and it is planned, not unplanned
    plan = _plan(); plan["isles"][0]["scenery_box"] = [-2, -2, 14, 14]
    rs = _regions() + [_reg("ANW_Region_sea_isle", "Isle")]
    assert all(r[2] for r in v.region_rows({"regions": rs}, _intent(), plan, "Main"))
    assert not v.region_rows({"regions": _regions()}, _intent(), plan, "Main")[0][2]   # its copy missing
    assert not v.region_rows({"regions": rs}, _intent(), _plan(), "Main")[0][2]        # beyond the scenery box: unplanned


def test_shore_wave_markers_leave_the_catalogue_rows_and_are_counted(tmp_path):
    wave = {"edid": "AMBWaterCoastWavesLP", "sig": "SoundMarker", "base": "0DB6E1:Skyrim.esm", "model": ""}
    tree = {"edid": "TreeX", "sig": "TREE", "base": "1:X.esp", "model": "a.nif"}
    waves, rest = v.shore_split([wave, tree, dict(wave, sig="STAT")])
    assert waves == [wave] and len(rest) == 2
    (tmp_path / "refs/shore").mkdir(parents=True)
    (tmp_path / "refs/shore/manifest.json").write_text('{"refs": 1}')
    rows = []
    rep = type("R", (), {"row": lambda self, *a: rows.append(a)})()
    v.shore_row(rep, waves, tmp_path)
    v.shore_row(rep, [], tmp_path)
    assert rows[0][3] and not rows[1][3]


def test_cover_rows_count_every_worldspace_and_scenery_clean():
    clean = {"navm": 0, "actors": 0, "doors": 0, "markers": 0, "persistent": 0}
    H = {"worlds": [{"edid": "Main", "own_cells": 2, "scenery_cells": 1, "scenery_dirty": clean},
                    {"edid": "Isle", "own_cells": 1, "scenery_cells": 4, "scenery_dirty": dict(clean)}]}
    cells = {(0, 0): {"worldspace": "Main"}, (1, 0): {"worldspace": "Main"}, (11, 11): {"worldspace": "Isle"}}
    assert all(r[2] for r in v.cover_rows(H, cells))
    assert not v.cover_rows(H, {k: c for k, c in cells.items() if k != (11, 11)})[0][2]   # isle cells skipped
    H["worlds"][1]["scenery_dirty"]["navm"] = 1
    assert not v.cover_rows(H, cells)[1][2]


def test_a_creature_built_unlike_its_authors_record_fails(tmp_path):
    eco, d = tmp_path / "plugin/ecology", tmp_path / "dump"
    eco.mkdir(parents=True)
    d.mkdir()
    (eco / "actors.json").write_text('{"actors":[{"name":"ox","level":7,"hostile":false}]}')
    (eco / "cy+001.jsonl").write_text('{"actor":"ox","fid":"F00001","x":4100.0,"y":10.0,"z":5.0}\n')
    (d / "ecology.tsv").write_text("cx\tcy\tfid\tx\ty\tz\trz\tbase\tbase_edid\tsig\n1\t0\tF00001\t4100\t10\t5\t0\tK\tANW_Eco_ox\tNpc\n")
    (eco / "eco_authored.tsv").write_text("edid\taggression\tconfidence\tassistance\taggro_radius\twarn\twarn_or_attack\tattack\t"
                                         "ai_template\toverride\nANW_Eco_ox\tUnaggressive\tCautious\tHelpsNobody\tTrue\t0\t500\t250\tFalse\t\n")
    head = ("edid\tkey\tlevel_kind\tlevel\tstats_template\tautocalc\taggression\taggro_radius\tai_template\tconfidence\trace\t"
            "assistance\twarn\twarn_or_attack\tattack\n")
    for ox, ok in (("Unaggressive\tTrue\tFalse\tCautious\tR\tHelpsNobody\t0\t500\t250", True),      # as its author made it
                   ("Unaggressive\tTrue\tFalse\tCowardly\tR\tHelpsNobody\t0\t0\t1500", False),     # the deer's ring put on
                   ("Unaggressive\tFalse\tFalse\tCautious\tR\tHelpsNobody\t0\t500\t250", False)):  # its ring taken off
        (d / "eco_npcs.tsv").write_text(head + f"ANW_Eco_ox\tK\tfixed\t7\tFalse\tFalse\t{ox}\n")
        rep = v.Report()
        v.ecology_rows(rep, tmp_path / "plugin", d)
        row = next(r for r in rep.rows if "as its author made it" in r["requirement"])
        assert (row["result"] == "PASS") == ok, rep.md()


def test_sign_bases_read_the_signposts_records(tmp_path):
    import json
    d = tmp_path / "refs/signs"
    d.mkdir(parents=True)
    (d / "bases.json").write_text(json.dumps({"bases": [{"ref": "sign:A", "named": {"edid": "A", "model": "m.nif", "shape": "S:0", "diffuse": "t.dds"}}]}))
    assert v.sign_bases(tmp_path)["A"]["shape"] == "S:0"
    assert v.sign_bases(tmp_path / "none") == {}


def test_a_mended_row_moves_its_own_groups_key_alone(tmp_path):
    """verify's groups are keyed by their own code: a row mended in one group reruns that group alone."""
    from pathlib import Path
    from tools.newworld import verify as V
    src = Path(V.__file__).read_text(encoding="utf-8")
    d = tmp_path / "tools/newworld"
    d.mkdir(parents=True)
    for f in (tmp_path / "tools/__init__.py", d / "__init__.py"):
        f.write_text("")
    me = d / "verify.py"
    me.write_text(src)
    groups = sorted(V.GROUPS)
    before = V.group_keys(groups, "build", "dump", me, tmp_path)
    assert len(set(before.values())) == len(groups)
    me.write_text(src.replace('"ESM flag set"', '"ESM flag set (mended)"'))
    after = V.group_keys(groups, "build", "dump", me, tmp_path)
    assert [g for g in groups if before[g] != after[g]] == ["plugin"]
    assert V.group_keys(groups, "another build", "dump", me, tmp_path)["plugin"] != after["plugin"]


def test_landing_markers_read_back_apart_from_the_actors(tmp_path):
    eco, d = tmp_path / "plugin/ecology", tmp_path / "dump"
    (eco / "landing").mkdir(parents=True)
    d.mkdir()
    (eco / "actors.json").write_text('{"actors":[]}')
    (eco / "landing/cy+000.jsonl").write_text('{"base":"M","fid":"F00004","x":10.0,"y":10.0,"z":45.0}\n')
    head = "cx\tcy\tfid\tx\ty\tz\trz\tbase\tbase_edid\tsig\n"
    (d / "eco_npcs.tsv").write_text("edid\tkey\tlevel_kind\tlevel\tstats_template\tautocalc\n")
    (d / "ecology.tsv").write_text(head + "0\t0\tF00004\t10\t10\t45.5\t0\tK\tCritterLandingMarker_Small\tStatic\n")
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    assert all(r["result"] == "PASS" for r in rep.rows if "ACHR in the ESM" in r["requirement"] or "landing" in r["requirement"]), rep.md()
    assert any("landing marker" in r["requirement"] for r in rep.rows)
    (d / "ecology.tsv").write_text(head)
    rep = v.Report()
    v.ecology_rows(rep, tmp_path / "plugin", d)
    assert any(r["result"] != "PASS" for r in rep.rows if "landing marker" in r["requirement"]), rep.md()


def test_a_failing_row_says_what_is_there():
    """The owner, 2026-12-10: "This check should be made to record what is there": a failing read-back row names its
    items (refs, cells, pairs, with ids and positions), capped with a count of the rest."""
    from tools.newworld import verify as V
    assert V.listed(range(3)) == "0, 1, 2"
    assert V.listed(range(20)).endswith("(+8 more)") and V.listed(range(20)).startswith("0, 1")
    c = {"refs_on_road_surface": 2, "refs_on_road_surface_at": ["Skyrim.esm:1 at 1,2,3", "Skyrim.esm:2 at 4,5,6"],
         "seating_worst": "x at [1, 2, 3]"}
    v = {"jaccard_max_pair": "a|b", "distinct_bases_per_region": {"a": 4, "b": 30}}
    assert V.refs_detail(c, "no refs on roads", v) == "Skyrim.esm:1 at 1,2,3, Skyrim.esm:2 at 4,5,6 (of 2)"
    assert V.refs_detail(c, "regional variety: distinct bases in every region >= 10", v) == "regions under 10: a 4"
    assert "a|b" in V.refs_detail(c, "regional variety: Jaccard max <= 0.5", v)
    assert V.failing_lines("level 4: ok\nlevel 8: 3 missing\n") == ["level 8: 3 missing"]


def test_a_shard_thing_off_the_grid_is_not_judged_absent(tmp_path, monkeypatch):
    """The small world's block: a verge plant over the block's edge sits in a shard but has no cell in the file; it is
    counted apart, while a thing in the grid that the file lacks still fails."""
    import json
    from tools.newworld.place import place as P
    monkeypatch.setattr(P, "REFS", tmp_path)
    (tmp_path / "cy+032.jsonl").write_text("\n".join(json.dumps(o) for o in (
        {"fid": "A", "cell": [0, 32], "x": 1.0, "y": 2.0}, {"fid": "B", "cell": [-5, 32], "x": 0.0, "y": 0.0})) + "\n")
    grid = {"cx0": -4, "cx1": 11, "cy_bottom": 32, "cy_top": 47}
    rep = v.Report()
    v.edit_rows(rep, [{"fid": "A", "x": "1.0", "y": "2.0"}], [], grid)
    row = next(r for r in rep.rows if "where the shards put it" in r["requirement"])
    assert row["result"] == "PASS" and "1 off the file's grid" in row["detail"]
    rep = v.Report()
    v.edit_rows(rep, [{"fid": "Z", "x": "1.0", "y": "2.0"}], [], grid)
    assert next(r for r in rep.rows if "where the shards put it" in r["requirement"])["result"] == "FAIL"
