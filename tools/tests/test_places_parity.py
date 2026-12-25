"""The game shows what the studio shows (tools/places/check.py check_parity; build.drop_unnamed_parents;
states.enabled with the parents the states name)."""
import json

from tools.places import build as B
from tools.places import check as C
from tools.places import states as ST

P = "ArgoniaNWPlaces.esp"


def k(n):
    return f"{P}:{n:06X}"


def dref(n, **kw):
    r = {"fk": k(n), "flags": 0, "base": "Skyrim.esm:000001", "base_type": "STAT", "base_edid": "Thing",
         "model": "meshes/clutter/thing.nif", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0,
         "bounds": [-10, -10, 0, 10, 10, 20], "space": "exterior"}
    r.update(kw)
    return r


def place(tmp_path, rows, states=()):
    d = tmp_path / "t"
    (d / "spaces" / "exterior").mkdir(parents=True, exist_ok=True)
    (d / "spaces" / "exterior" / "refs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    if states:
        (d / "states.jsonl").write_text("".join(json.dumps(s) + "\n" for s in states))
    return d


def ctx(tmp_path, dump, plan, rows, states=(), laid=lambda p: True, nif=lambda p: []):
    return {"place_id": "t", "place_dir": place(tmp_path, rows, states), "dump": {"refs": dump, "actors": [], "npcs": []},
            "plan": {"refs": plan}, "assets": (laid, nif, lambda p: p.lower()), "ground_fn": lambda x, y: 0.0}


def test_a_parent_no_state_names_is_dropped_at_the_build():
    by = {"t.marker": {"fk": k(1)}, "t.tent": {"fk": k(2), "enable_parent": k(1), "enable_parent_flags": "0"},
          "t.tree": {"fk": k(3), "enable_parent": k(4)}, "t.state": {"fk": k(4)}}
    refs = [dict(v, id=i) for i, v in by.items()]
    by = {r["id"]: r for r in refs}
    assert B.drop_unnamed_parents(refs, by, {"t.state"}) == ["t.tent"]
    assert "enable_parent" not in by["t.tent"] and "enable_parent_flags" not in by["t.tent"]
    assert by["t.tree"]["enable_parent"] == k(4)


def test_states_enabled_ignores_unnamed_parents():
    states = [{"id": "s", "default": True, "parents": {"t.state": True}}]
    ref = {"id": "t.tent", "enable_parent": {"ref": "t.cw", "flags": "0"}}
    opp = {"id": "t.o", "enable_parent": {"ref": "t.cw", "flags": ST.OPPOSITE}}
    named = ST.named_parents(states)
    assert ST.enabled(ref, states[0], named) and ST.enabled(opp, states[0], named)
    assert not ST.enabled(opp, states[0])      # without the build's rule the studio hid it


def test_parity_fails_a_thing_the_game_hides_at_the_start(tmp_path):
    dump = [dref(1, flags=C.DISABLED, model="meshes/marker.nif", base_edid="XMarker"),
            dref(2, enable_parent=k(1), base_edid="CampTent")]
    plan = [{"fk": k(1), "id": "t.cw"}, {"fk": k(2), "id": "t.tent", "enable_parent": k(1)}]
    rows = [{"id": "t.cw"}, {"id": "t.tent", "enable_parent": {"ref": "t.cw", "flags": "0"}}]
    bad = C.check_parity(ctx(tmp_path, dump, plan, rows))
    assert any("t.tent" in b and "game hides it" in b for b in bad), bad
    dump[1].pop("enable_parent")             # after the build's rule: the tent shows
    assert C.check_parity(ctx(tmp_path, dump, plan, rows)) == []


def test_parity_holds_a_landmark_to_its_visible_when_distant_flag(tmp_path):
    plan = [{"fk": k(1), "id": "t.hist"}]
    rows = [{"id": "t.hist", "flags": ["visible_when_distant"]}]
    bad = C.check_parity(ctx(tmp_path, [dref(1)], plan, rows))
    assert any("t.hist" in b and "landmark" in b for b in bad), bad
    assert C.check_parity(ctx(tmp_path, [dref(1, flags=C.VISIBLE_WHEN_DISTANT)], plan, rows)) == []


def test_parity_keeps_a_state_of_ours(tmp_path):
    dump = [dref(1, flags=C.DISABLED, model=None), dref(2, enable_parent=k(1))]
    plan = [{"fk": k(1), "id": "t.state"}, {"fk": k(2), "id": "t.dead", "enable_parent": k(1)}]
    rows = [{"id": "t.state"}, {"id": "t.dead", "enable_parent": {"ref": "t.state", "flags": "0"}}]
    states = [{"id": "alive", "default": True, "parents": {"t.state": False}, "key": ["t.state"]},
              {"id": "dead", "parents": {"t.state": True}, "set_by": {"quest": "q"}, "key": ["t.dead"]}]
    assert C.check_parity(ctx(tmp_path, dump, plan, rows, states)) == []


def test_parity_textures_doors_scale_and_footing(tmp_path):
    dump = [dref(1, model="meshes/banner01.nif"),
            dref(2, base_type="DOOR", base_edid="HutDoorLoad", model="meshes/hutdoorload.nif", scale=2.0, pos=[5000.0, 0, 0]),
            dref(3, pos=[900.0, 900.0, 44.0]),
            dref(4, base_type="STAT", bounds=[-200, -200, 0, 200, 200, 300], pos=[0.0, 0.0, 0.0])]
    plan = [{"fk": k(1), "id": "t.banner", "src": "x"}, {"fk": k(2), "id": "t.door"},
            {"fk": k(3), "id": "t.fire", "seat": {"mode": "free"}, "src": "y"}, {"fk": k(4), "id": "t.house", "src": "z"}]
    rows = [{"id": r["id"]} for r in plan]
    laid = lambda p: p != "textures/banner01.dds"   # noqa: E731
    bad = C.check_parity(ctx(tmp_path, dump, plan, rows, laid=laid,
                             nif=lambda p: ["textures/banner01.dds"] if "banner" in p else []))
    text = "\n".join(bad)
    assert "t.banner: its model meshes/banner01.nif names textures not laid" in text
    assert "t.door: a load door (HutDoorLoad) with no teleport" in text
    assert "t.door: scale 2 is outside 0.75 to 1.35" in text
    assert "t.door: an added door more than 128 units (1.8 m) from any building" in text
    assert "t.fire: seat free, its mesh's lowest foot +44 units (+0.63 m) over the ground" in text
    assert "t.house" not in text


def test_parity_both_ways(tmp_path):
    dump = [dref(1, pos=[100.0, 100.0, 0.0]), dref(2, base_edid="RoomMarker", model=None),
            dref(3, base_edid="CampTent", pos=[200.0, 200.0, 0.0]), dref(4, base_edid="PortalMarkerBox", pos=[50.0, 50.0, 0.0])]
    plan = [{"fk": k(1), "id": "t.hut"}, {"fk": k(4), "id": "t.portal"}]
    rows = [{"id": "t.hut", "pos": [130.0, 100.0, 0.0]}, {"id": "t.portal"}]
    c = ctx(tmp_path, dump, plan, rows)
    c["plan"]["cells"] = [{"x": 0, "y": 0}]
    text = "\n".join(C.check_parity(c))
    assert f"{k(3)} (CampTent): built here, and no row of the studio shows it" in text
    assert k(2) not in text                                   # a marker draws nothing
    assert "t.hut: built 30 units (0.43 m)" in text
    assert "t.portal: a PortalMarkerBox in the open world" in text


def test_a_model_the_build_joins_a_square_into_is_owed_no_studio_row(tmp_path):
    dump = [dref(1, pos=[100.0, 100.0, 0.0]), dref(2, base_edid="ArgoniaJoined_t_0_0", pos=[90.0, 90.0, 0.0])]
    plan = [{"fk": k(1), "id": "t.rack"}, {"fk": k(2), "id": "t.block.joined.0_0"}]
    c = ctx(tmp_path, dump, plan, [{"id": "t.rack", "pos": [100.0, 100.0, 0.0]}])
    c["plan"]["cells"] = [{"x": 0, "y": 0}]
    assert not [b for b in C.check_parity(c) if "no row of the studio" in b]
    c["plan"]["refs"] = plan[:1]                             # one that the plan never made is still said
    assert [b for b in C.check_parity(c) if "ArgoniaJoined_t_0_0" in b]


def test_a_joined_square_of_the_place_built_beside_it_is_that_places_own(tmp_path):
    """Ysan's six squares, made in Marshgate Watch's build with ids no file held yet, were said to be Marshgate's."""
    c = ctx(tmp_path, [dref(2, base_edid="ArgoniaJoined_ysan_0_0", pos=[90.0, 90.0, 0.0])], [], [])
    c["plan"]["cells"] = [{"x": 0, "y": 0}]
    c["place_dir"] = tmp_path / "all" / "t"
    assert [b for b in C.check_parity(c) if "no row of the studio" in b]
    for n in ("t", "ysan"):
        (tmp_path / "all" / n).mkdir(parents=True)
        (tmp_path / "all" / n / "place.json").write_text("{}")
    assert not [b for b in C.check_parity(c) if "no row of the studio" in b]


def test_a_texture_the_bases_alternate_textures_replace_is_never_owed(tmp_path):
    """A board whose model names a texture no mod lays, swapped by its base's alternate textures (MODS) as the assets
    audit reads them, shows its swap: the game never loads the named one (Helstrom's direction arms)."""
    dump = [dref(1, model="meshes/sign.nif", base="Ours.esp:000801"), dref(2, model="meshes/sign.nif")]
    plan = [{"fk": k(1), "id": "t.arm"}, {"fk": k(2), "id": "t.bare"}]
    c = ctx(tmp_path, dump, plan, [{"id": r["id"]} for r in plan], laid=lambda p: p != "textures/gone.dds",
            nif=lambda p: ["textures/gone.dds"])
    c["assets"] += (lambda key, base, esp: {"textures/gone.dds"} if base == "Ours.esp:000801" else set(),)
    text = "\n".join(C.check_parity(c))
    assert "t.arm:" not in text
    assert "t.bare: its model meshes/sign.nif names textures not laid" in text


def test_a_piece_a_street_block_draws_still_holds_up_what_stands_on_it():
    """Its built base is the collision-only copy in `solids`, with nothing to see: the shape read is the piece's own."""
    from tools.places import kit_blocks
    r = {"fk": k(1), "model": "meshes/Argonia/Fort/solids/Yard.nif", "bounds": [0, 0, 0, 1, 1, 1], "pos": [0, 0, 0]}
    assert C._piece(r)["model"] == "Argonia/Fort/Yard.nif"
    assert kit_blocks.drawn_model(kit_blocks.solid_model("Argonia/Fort/Yard.nif")) == "Argonia/Fort/Yard.nif"
