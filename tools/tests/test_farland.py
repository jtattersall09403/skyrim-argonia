"""The far landscape once made (tools/newworld/world/farland.py): an edit's files are exactly those over its cells, every
other file stays as made whatever else has changed, and one changed outside an edit is found by file."""
import json
import struct
from pathlib import Path

import numpy as np
import pytest

from tools.newworld.world import farland as F
from tools.tests.test_newworld_lodkeys import grup, rec, sub

W, FLAT = "ArgoniaBlackMarsh", b"\0" * 1096
CELLS = {(x, y) for x in range(-34, -24) for y in range(4, 9)}
TREE, ROCK, HUT, FERN = 0x800, 0x801, 0x802, 0x803
REFS = {0x900: (TREE, -31.5, 5.5), 0x901: (ROCK, -26.5, 6.5), 0x902: (HUT, -33.5, 4.5), 0x903: (TREE, -26.2, 6.2), 0x904: (FERN, -31.4, 5.4)}


def world(refs=REFS, ground=None, paint=None, models=None, junk=b"a", scale=None):
    """A world file: a cell each of CELLS, REFS {id: (base, x, y) in cells}; ground {cell: VHGT}, paint {cell: bytes}."""
    ground, paint, models, scale = ground or {}, paint or {}, models or {}, scale or {}
    body = b""
    for n, (x, y) in enumerate(sorted(CELLS)):
        inside = b"".join(rec(b"REFR", i, sub(b"NAME", struct.pack("<I", b)) + sub(b"DATA", struct.pack("<6f", rx * 4096, ry * 4096, 7, 0, 0, 1.5))
                              + (sub(b"XSCL", struct.pack("<f", scale[i])) if i in scale else b""))
                          for i, (b, rx, ry) in sorted(refs.items()) if (F._cell_of(rx * 4096), F._cell_of(ry * 4096)) == (x, y))
        land = rec(b"LAND", 0x5000 + n, sub(b"VHGT", ground.get((x, y), FLAT)) + sub(b"BTXT", struct.pack("<I", 0x500) + paint.get((x, y), b"\0\0\0\0")), compress=True)
        fid = 0x4000 + n
        body += rec(b"CELL", fid, sub(b"DATA", b"\x02\0") + sub(b"XCLC", struct.pack("<iiI", x, y, 0)) + sub(b"XCLW", struct.pack("<f", -50.0)))
        body += grup(struct.pack("<I", fid), 6, grup(struct.pack("<I", fid), 9, land + inside))
    wrld = rec(b"WRLD", 0x600, sub(b"EDID", W.encode() + b"\0") + sub(b"DNAM", struct.pack("<ff", 0, -50)))
    stats = b"".join(rec(b"STAT", b, sub(b"EDID", e.encode() + b"\0") + sub(b"MODL", models.get(b, e.lower() + ".nif").encode() + b"\0"))
                     for b, e in ((TREE, "Tree"), (ROCK, "Rock"), (HUT, "Hut"), (FERN, "Fern")))
    ltex = grup(b"LTEX", 0, rec(b"LTEX", 0x500, sub(b"EDID", b"Mud\0")))
    return (rec(b"TES4", 0, sub(b"HEDR", b"\0" * 12)) + ltex + grup(b"STAT", 0, stats) + grup(b"MISC", 0, rec(b"MISC", 0x40, sub(b"EDID", junk)))
            + grup(b"WRLD", 0, wrld + grup(struct.pack("<I", 0x600), 1, body)))


HEAD = ["GameMode=SSE", f"Worldspace={W}", "CellSW=-64 -64", rf"TerrainData=C:\t\Export\LODGen_SSE_LODGen_Terrain_{W}.bin",
        rf"TextureAtlasMap=C:\t\Export\LODGen_SSE_FlatTextures_{W}.txt", r"PathGrass=C:\g\Data\Grass", r"PathOutput=C:\o\meshes"]
TAILS = {TREE: ["Tree", "00000040", "", "tree.nif"], ROCK: ["Rock", "0", "", "rock.nif", r"lod\rock_lod_0.nif"], HUT: ["Hut", "0", "", "hut.nif", r"lod\hut_lod_0.nif"]}


def export(folder: Path, look: F.Look, refs=REFS):
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, (b, *_) in sorted(refs.items()):
        if b in TAILS:
            k = f"argonianewworld.esm:{i:06x}"
            rows.append("\t".join(F.line_of(k, look.refs[k][5], ["00000000", *TAILS[b]], "1B")))
    (folder / f"LODGen_SSE_Export_{W}.txt").write_bytes("\r\n".join([*HEAD, *rows, ""]).encode())
    (folder / f"LODGen_SSE_LODGen_Terrain_{W}.bin").write_bytes(b"".join(
        struct.pack("<iifi", c[1], c[2], h[0], h[1]) + h[2].ljust(1096, b"\0") for c, h in look.heights.items()))
    (folder / f"LODGen_SSE_FlatTextures_{W}.txt").write_bytes(b"rock.dds\t1\r\n")


@pytest.fixture
def made(tmp_path):
    esm = tmp_path / "ArgoniaNewWorld.esm"
    esm.write_bytes(world())
    now = F.look([esm])
    export(tmp_path / "export", now)
    home = F.Home(tmp_path / "home")
    F.begin(home, [esm])
    files = {}
    for lv in F.GROUND:
        for x, y in CELLS:
            t = F.tile((-64, -64), lv, x, y)
            files.update({f: f"{lv}" * 64 for f in F.ground_files(W, lv, t)})
            if lv != 32:
                files[F.object_file(W, lv, t)] = "a" * 64
    files["textures\\atlas.dds"] = "b" * 64
    files[r"textures\terrain\lodgen\argonianewworld.esm\tree_00000800.dds"] = "c" * 64
    F.accept(home, dict(files), tmp_path / "export", [esm], {W: (-64, -64)})

    class M:
        pass
    m = M()
    m.home, m.esm, m.files, m.tmp, m.out = home, esm, files, tmp_path, tmp_path / "order"

    def order(raw, **kw):
        esm.write_bytes(raw)
        return F.order(home, [esm], m.out, "a test", extent=lambda model: 100.0, **kw)
    m.order = order
    m.laid = lambda e: {**files, **{f: "e" * 64 for f in e["files"]}}
    return m


def tiles(e, kind):
    return {(lv, x, y) for _, lv, x, y in e[kind]}


def test_the_far_landscape_is_made_once(made):
    with pytest.raises(SystemExit, match="is made"):
        F.begin(made.home, [made.esm])
    with pytest.raises(SystemExit, match="recorded already"):
        F.accept(made.home, made.files, made.tmp / "export", [made.esm], {W: (-64, -64)})


def test_a_stopped_make_is_carried_on_and_only_over_the_files_it_was_begun_over(tmp_path):
    esm = tmp_path / "w.esm"
    esm.write_bytes(world())
    home = F.Home(tmp_path / "h")
    assert F.begin(home, [esm]) == F.begin(home, [esm])
    esm.write_bytes(world(junk=b"b"))
    with pytest.raises(SystemExit, match="other game files"):
        F.begin(home, [esm])


def test_a_new_world_file_with_nothing_far_changed_asks_for_nothing(made):
    """Its bytes, other records and a fern with no far form moved: no far file is owed."""
    made.esm.write_bytes(world(junk=b"another", refs={**REFS, 0x904: (FERN, -28.5, 7.5)}))
    now, was = F.look([made.esm]), F.Look.load(made.home.look)
    lines = {W: F.Lines(made.home.export, W, was)}
    assert not F.moved(was, now, F._drawn(lines, None, now))
    with pytest.raises(SystemExit, match="nothing to edit"):
        F.order(made.home, [made.esm], made.out, "x")
    assert F.check(made.home, made.files) == 0


def test_a_moved_thing_gives_the_object_tiles_of_its_old_and_new_cell_alone(made):
    e = made.order(world(refs={**REFS, 0x900: (TREE, -26.5, 4.5)}))
    assert tiles(e, "objects") == {(lv, *F.tile((-64, -64), lv, *c)) for lv in (4, 8, 16) for c in ((-32, 5), (-27, 4))}
    assert not e["meshes"] and not e["textures"] and set(e["files"]) == {F.object_file(W, lv, (x, y)) for lv, x, y in tiles(e, "objects")}
    line = [ln for ln in (made.out / "in" / f"objects_{W}_4.txt").read_text().splitlines() if ln.startswith("1B000900\t")]
    assert line == ["\t".join(["1B000900", "00000000", F._num(-26.5 * 4096), F._num(4.5 * 4096), F._num(7), F._num(0), F._num(0), F._num(1.5 * 57.29577951308232),
                               F._num(1), *TAILS[TREE]])]


@pytest.mark.parametrize("change", [{"refs": {k: v for k, v in REFS.items() if k != 0x901}}, {"scale": {0x901: 2.0}}])
def test_a_deleted_or_scaled_thing_gives_its_own_cells_object_tiles(made, change):
    e = made.order(world(**change))
    assert tiles(e, "objects") == {(lv, *F.tile((-64, -64), lv, -27, 6)) for lv in (4, 8, 16)}


def test_raised_ground_gives_its_meshes_textures_and_the_tiles_it_cuts(made):
    e = made.order(world(ground={(-30, 7): b"\x01" * 1096}))
    own = {(lv, *F.tile((-64, -64), lv, -30, 7)) for lv in F.GROUND}
    assert tiles(e, "meshes") == own and tiles(e, "textures") == own and tiles(e, "objects") == {t for t in own if t[0] != 32}
    cut = (made.out / "in" / f"LODGen_SSE_LODGen_Terrain_{W}.bin").read_bytes()
    was = (made.home.export / f"LODGen_SSE_LODGen_Terrain_{W}.bin").read_bytes()
    step = 1112
    diff = [struct.unpack_from("<ii", was, o) for o in range(0, len(was), step) if was[o:o + step] != cut[o:o + step]]
    assert diff == [(-30, 7)]


def test_paint_gives_textures_and_the_far_grass_of_its_tile_and_a_road_the_maps_texture_alone(made):
    e = made.order(world(paint={(-30, 7): b"\x01\0\0\0"}))
    assert not e["meshes"] and tiles(e, "textures") == {(lv, *F.tile((-64, -64), lv, -30, 7)) for lv in F.GROUND}
    assert tiles(e, "objects") == {(4, *F.tile((-64, -64), 4, -30, 7))}
    e = made.order(world(), cells={"road": {(W, -30, 7)}})
    assert set(e["files"]) == set(F.ground_files(W, 32, F.tile((-64, -64), 32, -30, 7), mesh=False)) and not e["objects"]


def test_named_cells_leave_every_other_change_for_its_own_edit(made):
    both = world(refs={**REFS, 0x900: (TREE, -31.6, 5.5), 0x901: (ROCK, -26.6, 6.5)})
    e = made.order(both, cells={"things": {(W, -32, 5)}})
    assert tiles(e, "objects") == {(lv, *F.tile((-64, -64), lv, -32, 5)) for lv in (4, 8, 16)}
    F.take(made.home, made.out, made.laid(e), [made.esm])
    now, was = F.look([made.esm]), F.Look.load(made.home.look)
    assert F.moved(was, now, {f"argonianewworld.esm:{b:06x}" for b in TAILS}) == {"things": {(W, -27, 6)}}


def test_a_base_given_another_model_and_a_mesh_edited_in_place_give_the_tiles_that_draw_it(made):
    e = made.order(world(), models=(r"lod\rock_lod_0.nif",))
    assert tiles(e, "objects") == {(lv, *F.tile((-64, -64), lv, -27, 6)) for lv in (4, 8, 16)} and not e["new_bases"]
    e = made.order(world(models={ROCK: "other.nif"}))
    assert tiles(e, "objects") == {(lv, *F.tile((-64, -64), lv, -27, 6)) for lv in (4, 8, 16)}
    assert e["new_bases"] == {"argonianewworld.esm:000801": ["argonianewworld.esm:000901"]}


def test_a_thing_new_to_the_far_landscape_takes_its_own_lines_and_billboard_from_the_tools_run(made):
    e = made.order(world(), redo=("Tree",))
    assert e["new_bases"] == {"argonianewworld.esm:000800": ["argonianewworld.esm:000900", "argonianewworld.esm:000903"]}
    f = made.out / "in" / f"objects_{W}_4.txt"
    assert "1B000900" not in f.read_text() and (made.out / "in/billboards.txt").read_text().split() == ["argonianewworld.esm;00000800"]
    with pytest.raises(SystemExit, match="never taken"):
        F.take(made.home, made.out, made.laid(e), [made.esm])
    fresh = made.tmp / "fresh"
    export(fresh, F.look([made.esm]))
    (fresh / f"LODGen_SSE_FlatTextures_{W}.txt").write_bytes(b"rock.dds\t9\r\ntree.dds\t2\r\n")
    m = F.merge(made.home, made.out, fresh, [made.esm])
    assert len(m["lines"]) == 2 and not m["without"]
    assert f.read_text().count("1B000900") == 1
    assert (made.out / "in" / f"LODGen_SSE_FlatTextures_{W}.txt").read_bytes() == b"rock.dds\t1\r\ntree.dds\t2\r\n"       # what stood stands
    board = r"textures\terrain\lodgen\argonianewworld.esm\tree_00000800.dds"
    F.take(made.home, made.out, {**made.laid(e), board: "d" * 64}, [made.esm])
    assert F.check(made.home, {**made.laid(e), board: "d" * 64}) == 0


def test_an_edit_that_touched_a_file_outside_its_area_is_refused_by_file(made, capsys):
    e = made.order(world(scale={0x901: 2.0}))
    good = made.laid(e)
    other = next(f for f in made.files if f.endswith(".btr"))
    for bad, how in (({**good, other: "f" * 64}, "altered"), ({k: v for k, v in good.items() if k != other}, "lost"),
                     ({**good, "meshes\\new.bto": "f" * 64}, "added")):
        with pytest.raises(SystemExit, match="nothing recorded"):
            F.take(made.home, made.out, bad, [made.esm])
        assert f"FAULT {how}: " in capsys.readouterr().out
    assert not made.home.record()["edits"]
    F.take(made.home, made.out, good, [made.esm])
    F.take(made.home, made.out, good, [made.esm])            # asked again after a stop: recorded once
    assert len(made.home.record()["edits"]) == 1
    assert F.check(made.home, good) == 0 and F.check(made.home, {**good, other: "f" * 64}) == 1
    assert other in capsys.readouterr().out


def test_an_edit_is_taken_only_over_the_game_files_it_was_ordered_over(made):
    e = made.order(world(scale={0x901: 2.0}))
    made.esm.write_bytes(world(scale={0x901: 3.0}))
    with pytest.raises(SystemExit, match="not the ones"):
        F.take(made.home, made.out, made.laid(e), [made.esm])


def test_a_ground_mesh_the_edit_did_not_make_is_missing(made, capsys):
    e = made.order(world(ground={(-30, 7): b"\x01" * 1096}))
    laid = made.laid(e)
    gone = next(f for f in e["files"] if f.endswith(".btr"))
    with pytest.raises(SystemExit):
        F.take(made.home, made.out, {k: v for k, v in laid.items() if k != gone}, [made.esm])
    assert f"FAULT missing: {gone}" in capsys.readouterr().out


def test_an_altered_or_lost_file_comes_back_from_the_newest_tar_that_holds_it(made):
    import hashlib
    import tarfile
    doc = made.home.record()
    names = sorted(doc["files"])[:3]
    body = {n: n.encode() for n in names} | {names[2]: b"edited"}
    doc["files"].update({n: hashlib.sha256(b).hexdigest() for n, b in body.items()})
    doc["edits"] = [{"id": "edit-1", "files": [names[2]]}]
    made.home.write(doc)
    store = made.tmp / "store"
    store.mkdir()
    for i, held in ((doc["id"], {names[0]: body[names[0]], names[1]: body[names[1]], names[2]: b"as first made"}), ("edit-1", {names[2]: b"edited"})):
        with tarfile.open(store / f"{i}.tar", "w") as t:
            for n, b in held.items():
                p = made.tmp / "f"
                p.write_bytes(b)
                t.add(p, "./" + n.replace("\\", "/").upper())
    now = {**doc["files"], names[0]: "0" * 64, "extra.dds": "1" * 64}
    del now[names[2]]
    got = F.restore(made.home, now, made.tmp / "back", str(store))
    assert sorted(got) == sorted([names[0], names[2]])
    assert (made.tmp / "back/files" / Path(*names[2].split("\\"))).read_bytes() == b"edited"
    assert (made.tmp / "back/added.txt").read_text().split() == ["extra.dds"]


def test_the_kept_ground_is_patched_only_when_it_reads_as_the_world_file(made):
    look = F.look([made.esm])
    raw = (made.home.export / f"LODGen_SSE_LODGen_Terrain_{W}.bin").read_bytes()
    h = {c[1:]: v for c, v in look.heights.items()}
    assert F.cut_ground(raw, h, {(-30, 7)}) == raw
    with pytest.raises(SystemExit, match="does not read"):
        F.cut_ground(raw[:16] + b"\x05" + raw[17:], h, {(-30, 7)})


def test_the_area_reaches_the_things_that_stand_into_moved_ground():
    a = F.area({W: (-64, -64)}, {"ground": {(W, -30, 7)}}, lambda w, x, y: [(-28, 7)])
    assert (W, 4, -28, 4) in {tuple(t) for t in a["objects"]} and (W, 4, -28, 4) not in {tuple(t) for t in a["meshes"]}


def test_two_worlds_are_edited_apart():
    a = F.area({W: (-64, -64), "Isle": (0, 0)}, {"things": {("Isle", 5, 5)}})
    assert {t[0] for t in a["objects"]} == {"Isle"}


def test_the_trial_world_is_one_moved_thing_on_raised_ground(made):
    out = made.tmp / "x/ArgoniaNewWorld.esm"
    d = F.trial_world(made.home, made.esm, out)
    e = F.order(made.home, [out], made.out, "trial", extent=lambda m: 0.0)
    assert e["things"] == [d["thing"]] and e["cells"]["ground"] == [list(d["cell"])] and d["redo"] == "argonianewworld.esm:000800"


def test_a_record_reads_back_as_it_was_written(made):
    a = F.look([made.esm])
    a.save(made.tmp / "l.gz")
    b = F.Look.load(made.tmp / "l.gz")
    assert not F.moved(b, a, set(a.bases)) and json.loads(made.home.made.read_text())["corners"] == {W: [-64, -64]}


def test_two_runs_of_one_tile_are_alike_and_a_missing_thing_is_not():
    """LODGen keeps grass by chance and cuts a few buried triangles more or fewer; a thing gone or moved is a difference."""
    rng = np.random.default_rng(3)
    square = [(0, 0), (90, 0), (90, 90), (0, 90)]
    thing = lambda x, y: np.array([[(x + a, y + b, 0) for k, (a, b) in enumerate(square) if k != gone] for gone in range(4)], float)
    rest = np.concatenate([thing(1000 * i, 700 * j) for i in range(16) for j in range(20)])
    grass = lambda n: rng.random((n, 1, 3)) * (16384, 16384, 0) + rng.random((n, 3, 3)) * 60
    a, b = {"billboards": grass(9000), "rest": rest}, {"billboards": grass(9003), "rest": np.delete(rest, 7, 0)}
    assert F.alike(a, b, True)
    assert not F.alike(a, b, False)                                             # at levels with no grass a billboard is a tree
    assert not F.alike(a, {**b, "rest": rest[4:]}, True)                        # one thing gone
    assert not F.alike(a, {**b, "billboards": grass(100)}, True)                # the tile lost its grass


def test_compare_is_read_from_the_command_line(tmp_path, capsys):
    for d in ("edited", "whole"):
        (tmp_path / d).mkdir()
    (tmp_path / "made").mkdir()
    F.Home(tmp_path / "made")
    try:
        F.main(["compare", "--home", str(tmp_path / "made"), str(tmp_path / "edited"), str(tmp_path / "whole")])
    except SystemExit as e:                                                           # argparse refuses with 2; a missing record is another matter
        assert e.code != 2
    except (OSError, KeyError):
        pass


BILL = "textures\\terrain\\lodgen\\argonianewworld.esm\\tree_00000800.dds"


@pytest.fixture
def crossed(made, monkeypatch):
    """The made far landscape whose trees wear billboards, the crowns drawn from a stand-in tree."""
    from tools.newworld.world import lodplan, maptrees
    f = F.export_file(made.home.export, W)
    f.write_bytes(f.read_bytes().replace(b"\ttree.nif", ("\ttree.nif" + ("\t" + BILL) * 3).encode()))
    leaf = {"P": np.array([[-200.0, -200, 300], [200, -200, 300], [200, 200, 300], [-200, 200, 300]]), "I": np.array([[0, 1, 2], [0, 2, 3]])}
    crown = {"top": np.full((128, 128, 4), 200.0), "side": np.full((128, 128, 4), 200.0), "P": leaf["P"], "UV": np.array([[0.0, 0], [1, 0], [1, 1], [0, 1]]),
             "N": np.tile([0.0, 0, 1], (4, 1)), "card": np.zeros(4, int), "I": leaf["I"], "form": "small"}
    monkeypatch.setattr(maptrees, "tree_shapes", lambda raw, tex: [leaf])
    monkeypatch.setattr(maptrees, "make", lambda shapes, scale: crown)
    monkeypatch.setattr(maptrees, "nif", lambda k, n: b"nif %d" % n)
    monkeypatch.setattr(lodplan, "resolver", lambda: lambda m: b"raw")
    monkeypatch.setattr(lodplan, "tex_resolver", lambda: None)
    return made


def test_the_maps_trees_change_their_crossed_cards_for_crowns_at_level_16_alone(crossed):
    e = crossed.order(world(), cells={}, crowns=True)
    assert tiles(e, "objects") == {(16, *F.tile((-64, -64), 16, -32, 5)), (16, *F.tile((-64, -64), 16, -27, 6))}
    assert e["files"] == sorted([F.object_file(W, 16, t[1:]) for t in tiles(e, "objects")] + ["textures\\argonia\\maptrees\\maptrees.dds"])
    assert not e["grass"] and not e["things"] and not e["textures"]
    rows = [r for r in F.read_export(crossed.out / "in" / f"LODGen_SSE_Export_{W}.txt")[1] if r[9] == "Tree"]
    assert rows and all(r[13:] == [BILL, BILL, "meshes\\argonia\\maptrees\\tree.nif"] for r in rows)
    assert (crossed.out / "in/extra/meshes/argonia/maptrees/tree.nif").exists() and (crossed.out / "in/extra/textures/argonia/maptrees/maptrees.dds").exists()
    F.take(crossed.home, crossed.out, crossed.laid(e), [crossed.esm])
    with pytest.raises(SystemExit, match="no tree wears crossed cards"):
        crossed.order(world(), cells={}, crowns=True)
    # the crowns stay for every later edit, and for the whole make they are held against
    crossed.order(world(scale={0x901: 2.0}))
    assert (crossed.out / "in/extra/meshes/argonia/maptrees/tree.nif").exists()
    assert "maptrees\\tree.nif" in (crossed.out / "in" / f"LODGen_SSE_Export_{W}.txt").read_text()


def test_crowns_drawn_before_their_feet_were_trimmed_change_the_crowns_texture_alone(crossed):
    F.take(crossed.home, crossed.out, crossed.laid(crossed.order(world(), cells={}, crowns=True)), [crossed.esm])
    f = crossed.home.crowns / "crowns.json"
    doc = json.loads(f.read_text())
    for k in doc["kinds"].values():
        k.pop("trunk")
    f.write_text(json.dumps(doc))
    e = crossed.order(world(), cells={}, crowns=True)
    assert e["files"] == ["textures\\argonia\\maptrees\\maptrees.dds"] and not e["objects"] and not e["object_runs"] and not e["textures"]
    (crossed.out / "edit.json").write_text(json.dumps({**e, "id": "edit-of-the-next-second"}))     # an edit is known by its second
    F.take(crossed.home, crossed.out, {**crossed.home.record()["files"], e["files"][0]: "trimmed"}, [crossed.esm])
    with pytest.raises(SystemExit, match="no tree wears crossed cards"):
        crossed.order(world(), cells={}, crowns=True)


def test_a_kind_keeps_its_crown_and_a_new_one_takes_the_next_place(crossed, tmp_path):
    from tools.newworld.world import maptrees
    row = lambda e: ["k", "0", "0", "0", "0", "0", "0", "0", "1.0", e, "0", "", f"{e}.nif", BILL, BILL, BILL]
    assert maptrees.build(tmp_path / "c", [row("Oak")])["kinds"]["oak"]["slot"] == 0
    was = (tmp_path / "c/meshes/argonia/maptrees/oak.nif").read_bytes()
    doc = maptrees.build(tmp_path / "c", [row("Ash"), row("Oak")])
    assert doc["kinds"]["ash"]["slot"] == 1 and (tmp_path / "c/meshes/argonia/maptrees/oak.nif").read_bytes() == was


def test_a_base_the_tools_drew_as_another_building_is_given_the_plans_model_and_its_tiles_alone(made):
    plan = made.tmp / "lodplan.json"
    plan.write_text(json.dumps({"bases": [{"edid": "Hut", "mech": "object", "model": "arch\\Hut.nif", "refs": 1, "key": None, "lod8": True, "lod16": False}]}))
    e = made.order(world(), cells={}, plan=plan, as_planned=("Hut",), grass=False)
    assert tiles(e, "objects") == {(lv, *F.tile((-64, -64), lv, -34, 4)) for lv in (4, 8, 16)}
    assert not e["things"] and not e["new_bases"] and not e["textures"]
    rows = {r[9]: r[13:] for r in F.read_export(made.out / "in" / f"LODGen_SSE_Export_{W}.txt")[1]}
    assert rows["Hut"][:3] == ["meshes\\arch\\hut.nif", "meshes\\arch\\hut.nif", ""] and rows["Rock"][0] == "lod\\rock_lod_0.nif"
    F.take(made.home, made.out, made.laid(e), [made.esm])
    with pytest.raises(SystemExit, match="is drawn as planned"):
        made.order(world(), cells={}, plan=plan, as_planned=("Hut",))


def test_a_plant_of_the_sea_bed_gets_no_crown_and_leaves_the_map(crossed):
    plan = crossed.tmp / "lodplan.json"
    plan.write_text(json.dumps({"bases": [{"edid": "Tree", "mech": "tree", "model": "tree.nif", "refs": 2, "key": None, "lod16": "None"}]}))
    with pytest.raises(SystemExit, match="no tree wears crossed cards"):
        crossed.order(world(), cells={}, plan=plan, crowns=True)


def test_what_the_plan_puts_on_the_map_is_given_its_level_16_by_the_edit_of_what_moved(made):
    """A place's building drawn by its own far model at level 4 alone, and a place's Hist drawn as the forest's tree is."""
    plan = made.tmp / "lodplan.json"
    fern = "argonianewworld.esm:000904"
    doc = {"stand_ins": [{"ref": fern, "as": "Tree", "edid": "Fern"}],
           "bases": [{"edid": "Hut", "mech": "own", "cls": "place", "model": "arch\\Hut.nif", "refs": 1, "key": None, "lod16": True},
                     {"edid": "Rock", "mech": "own", "cls": "place", "model": "rock.nif", "refs": 1, "key": None, "lod16": None}]}
    plan.write_text(json.dumps(doc))
    e = made.order(world(), plan=plan, grass=False)
    assert not e["new_bases"] and not e["textures"]
    rows = {r[0][2:].lower(): r for r in F.read_export(made.out / "in" / f"LODGen_SSE_Export_{W}.txt")[1]}
    assert rows["000902"][15] == rows["000902"][13] == "lod\\hut_lod_0.nif"
    assert not rows["000901"][15:16] or not rows["000901"][15]
    assert rows["000904"][9:] == rows["000900"][9:] and rows["000904"][2] == F._num(float(np.float32(-31.4 * 4096)))
    F.take(made.home, made.out, made.laid(e), [made.esm])
    with pytest.raises(SystemExit, match="every cell is as it was made"):
        made.order(world(), plan=plan, grass=False)
