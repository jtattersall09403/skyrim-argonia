"""How the converter's materials say the game draws a shape (glass, effect, glow, emissive, alternate textures not
held) and the `look materials` check's causes. Synthetic shapes only: no game file is read."""
from tools.places.assets import glb, nifglb
from tools.places.look import materials
from tools.tests.test_places_assets import shape


def _mat(built):
    j, _ = glb.read(built[0])
    return j["materials"], built[1]["materials"]


def test_a_lit_part_textured_from_the_effects_folder_is_kept():
    cork = shape("cork", tex=["textures\\effects\\FXCork.dds", "textures\\effects\\FXcork_n.dds"])
    haze = shape("haze", tex=["textures\\effects\\VaporTileNormal_n.dds", ""])
    assert nifglb.build({"shapes": [shape("jar"), cork, haze]})[1]["shapes"] == 2


def test_glass_effect_glow_and_emissive_materials():
    glass = shape("jar", tex=["textures\\Black.dds", ""], alpha={"flags": 4109, "threshold": 128})   # additive
    glass["shader"].update(shader_type=1, env=True)
    body = shape("bug", tex=["textures\\effects\\FXFirefly.dds", ""])
    body["shader"].update(shader_type=2, glow="textures\\effects\\FXFirefly_g.dds", emissive_color=[1, 1, 1], emissive_mult=1.5)
    ember = shape("ember")
    ember["shader"].update(flags1=nifglb.OWN_EMIT, emissive_color=[1, 0.5, 0], emissive_mult=1)
    veil = shape("veil", alpha={"flags": 0xED, "threshold": 0})   # source alpha, destination inverse source alpha
    gl, meta = _mat(nifglb.build({"shapes": [glass, body, ember, veil]}))
    assert [m["extras"]["look"] for m in gl] == ["glass", "lit", "lit", "lit"]
    assert gl[0]["extras"]["blend"] == "add" and gl[3]["extras"]["blend"] == "alpha"
    assert "emissiveTexture" in gl[1] and gl[1]["emissiveFactor"] == [1.0, 1.0, 1.0]
    assert meta[1]["glow"] == "textures/effects/fxfirefly_g.dds" and meta[1]["emissive"]
    assert gl[2]["emissiveFactor"] == [1.0, 0.214, 0.0] and meta[2]["emissive"] and "emissiveFactor" not in gl[3]


def test_an_effect_shader_is_unlit_in_its_base_colour():
    mist = shape("mist", tex=["textures\\effects\\DarkSwirls.dds", ""], alpha={"flags": 4109, "threshold": 35},
                 shader={"type": "BSEffectShaderProperty", "two_sided": True, "vertex_colors": True, "vertex_alpha": True,
                         "flags2": 0, "uv_offset": [0, 0], "uv_scale": [1, 1], "emissive_color": [0.5, 1, 2], "emissive_mult": 1})
    gl, _ = _mat(nifglb.build({"shapes": [mist]}))
    assert gl[0]["extras"] == {"look": "effect", "blend": "add"} and "normalTexture" not in gl[0]
    assert gl[0]["pbrMetallicRoughness"]["baseColorFactor"] == [0.5, 1.0, 1.0, 1.0]


def test_a_swap_to_a_texture_not_held_keeps_the_models_own():
    s = shape("ground:0", tex=["textures\\landscape\\Dirt02.dds", "textures\\landscape\\Dirt02_n.dds"])
    swap = [{"shape": "ground:0", "index": 0, "null": False, "textures": {"diffuse": "textures/x/gone_d.dds", "normal": ""}}]
    _, meta = nifglb.build({"shapes": [s]}, 0, swap, held=lambda p: "gone" not in p)
    assert meta["textures"][0] == "textures/landscape/dirt02.dds"
    assert meta["swap_missing"] == [{"shape": "ground:0", "diffuse": "textures/x/gone_d.dds"}]
    _, meta = nifglb.build({"shapes": [s]}, 0, swap, held=lambda p: True)
    assert meta["textures"] == ["textures/x/gone_d.dds"] and "swap_missing" not in meta


def test_the_materials_check_names_each_cause():
    def held(p):
        return "gone" not in p

    def avg(p):
        return "#000000" if "black" in p else "#808080"

    assert materials.faults_of({"placeholder": True, "why": "x"}, held, avg)[0]["cause"] == "placeholder"
    row = {"glow": "", "vertex_colors": False, "emissive": False}
    meta = {"materials": [row | {"shape": "a", "look": "lit", "diffuse": "textures/black.dds"},
                          row | {"shape": "b", "look": "glass", "diffuse": "textures/black.dds"},
                          row | {"shape": "c", "look": "lit", "diffuse": "textures/gone.dds"},
                          row | {"shape": "d", "look": "lit", "diffuse": ""},
                          row | {"shape": "e", "look": "lit", "diffuse": "", "vertex_colors": True},
                          row | {"shape": "f", "look": "lit", "diffuse": "textures/fine.dds"}],
            "swap_missing": [{"shape": "g", "diffuse": "textures/gone2.dds"}]}
    got = {(f["shape"], f["cause"]) for f in materials.faults_of(meta, held, avg)}
    assert got == {("a", "black"), ("c", "missing_texture"), ("d", "no_texture"), ("g", "swap_missing")}


def test_a_shape_with_no_shader_is_not_drawn_beside_one_that_has():
    emitter = shape("SparksEmitGeo:0", tex=["", ""], shader=None)
    assert nifglb.build({"shapes": [shape("wheel"), emitter]})[1]["shapes"] == 1
    assert nifglb.build({"shapes": [emitter]})[1]["shapes"] == 1   # a marker's model of nothing else is kept


def test_the_materials_check_reads_a_copied_rooms_carried_pieces(tmp_path):
    """A copied room draws its source cell's refs (the shell, the furniture) under their source ids, with no row of
    their own: the check reads them as the studio draws them, our rows over them."""
    import json
    places, bundles = tmp_path / "places", tmp_path / "bundles"
    room = places / "p" / "spaces" / "Hall"
    room.mkdir(parents=True)
    (places / "p" / "place.json").write_text(json.dumps({"source_id": "home"}))
    (room / "space.json").write_text(json.dumps({"space_id": "Hall", "copy_of": "other/SrcHall"}))
    (room / "refs.jsonl").write_text("\n".join(json.dumps(r) for r in [
        {"id": "ours1", "base": "B:chair"}, {"id": "src:3", "src": "src:3", "removed": True}]))
    ext = places / "p" / "spaces" / "exterior"
    ext.mkdir()
    (ext / "refs.jsonl").write_text(json.dumps({"id": "x1", "base": "B:hut"}))
    cell = bundles / "src.other" / "spaces" / "SrcHall"
    cell.mkdir(parents=True)
    (cell / "refs.jsonl").write_text("\n".join(json.dumps(r) for r in [
        {"id": "src:1", "base": "B:shell", "pos": [0, 0, 0]}, {"id": "src:2", "base": "B:table", "pos": [1, 0, 0]},
        {"id": "src:3", "base": "B:gone", "pos": [2, 0, 0]}, {"id": "src:4", "base": "B:npc", "kind": "actor", "pos": [0, 0, 0]}]))
    got = {(p["space"], p["id"], p["base"]) for p in materials.pieces("p", places, bundles)}
    assert got == {("exterior", "x1", "B:hut"), ("Hall", "ours1", "B:chair"), ("Hall", "src:1", "B:shell"),
                   ("Hall", "src:2", "B:table")}


def test_a_skinned_shape_left_in_its_bind_pose_is_named():
    got = materials.faults_of({"pose_not_shown": True, "materials": []}, lambda p: True, lambda p: 128)
    assert [f["cause"] for f in got] == ["pose_not_shown"]
