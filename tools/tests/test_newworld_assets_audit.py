import struct

from tools.argonia_world.esm import Plugin, Record
from tools.newworld import assets_audit as A


def s(b: bytes) -> bytes:
    return struct.pack("<I", len(b)) + b


def test_nif_textures_reads_length_prefixed_paths():
    blob = b"\x01\x02" + s(b"textures\\Landscape\\Grass\\EWpShore17.dds") + b"zz" + s(b"Effects\\x.DDS") + b"junk.dds"
    assert A.nif_textures(blob) == ["effects\\x.dds", "textures\\landscape\\grass\\ewpshore17.dds"]


def test_norm_asset_roots_and_absolute_paths():
    assert A.norm_asset("Landscape\\grass\\a.nif") == "meshes\\landscape\\grass\\a.nif"
    assert A.norm_asset("skyrimhd\\build\\pc\\data\\textures\\plants\\t.dds") == "textures\\plants\\t.dds"
    assert A.norm_asset("Data\\Music\\argonia\\theme.wav") == "music\\argonia\\theme.wav"  # a MUST track
    assert A.norm_asset("fx\\a.wav") == "sound\\fx\\a.wav"
    assert A.norm_asset("Sky\\c.dds") == "textures\\sky\\c.dds"


def test_loaded_archive():
    act = {"black marsh", "skyui_se"}
    assert A.loaded_archive("Skyrim - Textures5.bsa", act)
    assert A.loaded_archive("SkyUI_SE.bsa", act)
    assert A.loaded_archive("Black Marsh - Textures.bsa", act)
    assert not A.loaded_archive("King of the Murkmire.bsa", act)


def test_a_plugin_whose_name_holds_a_dash_loads_its_archives():
    act = {"odin - skyrim magic overhaul"}
    assert A.loaded_archive("Odin - Skyrim Magic Overhaul.bsa", act)
    assert A.loaded_archive("Odin - Skyrim Magic Overhaul - Textures.bsa", act)
    assert not A.loaded_archive("Odin.bsa", act)
    assert not A.loaded_archive("Odin - Other Mod.bsa", act)


class FakeR:
    def __init__(self, files):
        self.files = files

    def archives(self):
        return []

    def read(self, k):
        return self.files.get(k)

    def where(self, k):
        return "x" if k in self.files else None


def test_run_ranks_missing_by_placed_uses():
    p = Plugin("W.esm", [], [])
    gras = Record("GRAS", 0, 0x10, [("EDID", b"G\0"), ("MODL", b"g.nif\0")])
    ltex = Record("LTEX", 0, 0x11, [("EDID", b"L\0"), ("GNAM", struct.pack("<I", 0x10))])
    land = Record("LAND", 0, 0x12, [("BTXT", struct.pack("<I", 0x11) + b"\0\0\0\0")] * 3)
    stat = Record("STAT", 0, 0x13, [("EDID", b"S\0"), ("MODL", b"s.nif\0")])
    ref = Record("REFR", 0, 0x14, [("NAME", struct.pack("<I", 0x13))])
    for r in (gras, ltex, land, stat, ref):
        r.plugin = p
        p._records.append(r)
    R = FakeR({"meshes\\g.nif": s(b"textures\\gone.dds") + s(b"textures\\here.dds"), "textures\\here.dds": b""})
    rep = A.Audit(R).run([p])
    assert [(m["path"], m["uses"]) for m in rep["missing"]] == [("textures\\gone.dds", 3), ("meshes\\s.nif", 1)]
    assert rep["missing_meshes"] == 1 and rep["missing_textures"] == 1


def test_aliased_and_allowed_paths_do_not_gate():
    p = Plugin("W.esm", [], [])
    for r in (Record("STAT", 0, 0x13, [("EDID", b"S\0"), ("MODL", b"s.nif\0")]),
              Record("STAT", 0, 0x14, [("EDID", b"T\0"), ("MODL", b"t.nif\0")])):
        r.plugin = p
        p._records.append(r)
    R = FakeR({"meshes\\s.nif": s(b"textures\\a.dds") + s(b"textures\\b_n.dds")})
    rep = A.Audit(R, aliases={"textures/A.dds": ["mod", "x.dds"]}, allowed={"textures\\b_n.dds": "why"}).run([p])
    assert [m["path"] for m in rep["missing"] if not m["allowed"]] == ["meshes\\t.nif"]
    assert rep["missing_meshes"] == 1 and rep["missing_textures"] == 0 and rep["allowed"] == 1


def test_engine_effect_mesh_judged_by_the_load_orders_winner(tmp_path):
    """BM&V's watersplash.nif over the engine's water splash named water_ring.dds, which nothing ships (walk 2 L10): it
    gates while BM&V wins the path, and passes once a mod above it lays Skyrim's own mesh there."""
    sky = Plugin("Skyrim.esm", [], [])
    for r in (Record("IPCT", 0, 0x452D6, [("EDID", b"PHYWaterSplashImpact\0"), ("MODL", b"Effects\\waterSplash.nif\0")]),
              Record("ADDN", 0, 0xF3A90, [("EDID", b"MPSWaterSplash\0"), ("MODL", b"MPS\\MPSWaterSplash.nif\0")])):
        r.plugin = sky
        sky._records.append(r)
    nifs = {"bmv": tmp_path / "bmv.nif", "argonia-skse": tmp_path / "vanilla.nif"}
    nifs["bmv"].write_bytes(s(b"textures\\effects\\water_ring.dds") + s(b"textures\\effects\\fluiddrops02.dds"))
    nifs["argonia-skse"].write_bytes(s(b"textures\\effects\\fxenergyimpacring.dds") + s(b"textures\\effects\\fluiddrops02.dds"))
    have = {"textures\\effects\\fluiddrops02.dds": b"", "textures\\effects\\fxenergyimpacring.dds": b"",
            "meshes\\mps\\mpswatersplash.nif": b""}

    def resolver(winner):
        class R(FakeR):
            loose = {"meshes\\effects\\watersplash.nif": winner}

            def loose_file(self, k):
                return nifs[winner] if k in self.loose else None
        return R(have)
    got = A.engine_overrides(resolver("bmv"), [sky])
    assert [(e["path"], e["mod"], e["missing"]) for e in got] == [
        ("meshes\\effects\\watersplash.nif", "bmv", ["textures\\effects\\water_ring.dds"])]
    assert A.engine_overrides(resolver("argonia-skse"), [sky]) == []
    assert A.engine_overrides(resolver("bmv"), [sky], allowed={"textures\\effects\\water_ring.dds"}) == []


def test_every_kind_of_record_is_read_and_the_games_water_is_the_games_own(tmp_path):
    """A fall placed as a movable static was under BM&V's copy, which the audit of two kinds of record never read."""
    sky = Plugin("Skyrim.esm", [], [])
    r = Record("MSTT", 0, 0x1, [("EDID", b"FXFall\0"), ("MODL", b"Effects\\FXFall.nif\0")])
    r.plugin = sky
    sky._records.append(r)
    nif = tmp_path / "fall.nif"
    nif.write_bytes(s(b"textures\\effects\\held.dds"))

    class R(FakeR):
        loose = {"meshes\\effects\\fxfall.nif": "bmv"}

        def loose_file(self, k):
            return nif
    key, res = "meshes\\effects\\fxfall.nif", R({"textures\\effects\\held.dds": b""})
    assert A.engine_overrides(res, [sky]) == []
    assert [(e["path"], e["water"]) for e in A.engine_overrides(res, [sky], {key})] == [(key, True)]
    assert A.engine_overrides(res, [sky], {key}, {("bmv", key)}) == []


def test_each_water_model_laid_again_is_the_games():
    """The manifest's rows that lay the game's own water name the same file inside the game's archive."""
    own = {p for m, p in A.own_files() if m == "argonia-skse"}
    assert len(own & A.water_models()) >= 33


# ---- worn-mesh audit -------------------------------------------------------------------------------------------
def _nif(strings, blocks):
    """A minimal SSE NIF: blocks are (type, bytes); strings the header string table."""
    types = sorted({t for t, _ in blocks})
    h = b"Gamebryo File Format, Version 20.2.0.7\n" + struct.pack("<IBII", 0x14020007, 1, 12, len(blocks))
    h += struct.pack("<I", 100) + b"\0\0\0"
    h += struct.pack("<H", len(types)) + b"".join(s(t.encode()) for t in types)
    h += struct.pack(f"<{len(blocks)}H", *[types.index(t) for t, _ in blocks])
    h += struct.pack(f"<{len(blocks)}I", *[len(d) for _, d in blocks])
    h += struct.pack("<II", len(strings), 64) + b"".join(s(x.encode()) for x in strings)
    return h + struct.pack("<I", 0) + b"".join(d for _, d in blocks)


def _av(name_idx):
    return struct.pack("<IIiI", name_idx, 0, -1, 0) + b"\0" * (12 + 36 + 4) + struct.pack("<i", -1)


def _node(name_idx):
    return ("NiNode", _av(name_idx) + struct.pack("<II", 0, 0))


def _shape(name_idx, nverts, skin=-1, x=0.0):
    desc = 4 | (1 << 44)  # 16 byte vertex, position only
    verts = b"".join(struct.pack("<4f", x if v == 0 else 1.0, 0, 0, 0) for v in range(nverts))
    d = _av(name_idx) + b"\0" * 16 + struct.pack("<iii", skin, -1, -1)
    d += struct.pack("<QHHI", desc, 0, nverts, len(verts)) + verts   # SSE (BS 100): the triangle count is a ushort
    return ("BSTriShape", d)


def _skin(bones):
    return ("BSDismemberSkinInstance",
            struct.pack("<iiiI", -1, -1, -1, len(bones)) + struct.pack(f"<{len(bones)}i", *bones))


def _worn(shape_name, bones, nverts=3, x=0.0, extra=()):
    strs = [shape_name, *bones, *extra]
    blocks = [_node(1 + i) for i in range(len(bones))]
    blocks += [_skin(list(range(len(bones)))), _shape(0, nverts, len(bones), x)]
    return _nif(strs, blocks)


def _shaded(shape_name, stype, diffuse):
    """A mesh of one shape (block 0) with a lighting shader (1) of the type and a texture set (2)."""
    shape = _shape(0, 3, -1)
    d = bytearray(shape[1])
    # the shader ref sits after the AV object, bounds and skin ref
    at = len(_av(0)) + 16 + 4
    d[at:at + 4] = struct.pack("<i", 1)
    shader = struct.pack("<IIIiII4fi", stype, 0xFFFFFFFF, 0, -1, 0, 0, 0, 0, 1, 1, 2)
    texset = struct.pack("<I", 2) + s(diffuse.encode()) + s(b"")
    return _nif([shape_name], [("BSTriShape", bytes(d)), ("BSLightingShaderProperty", shader),
                               ("BSShaderTextureSet", texset)])


def test_worn_shader_types():
    own = "textures\\actors\\character\\argonian\\skin.dds"
    human = "textures\\actors\\character\\male\\malehands_1.dds"
    assert A.audit_worn(SKEL, {"a.nif": _shaded("Hand", 5, own)})[0] == []
    f, _ = A.audit_worn(SKEL, {"a.nif": _shaded("Hand", 5, human)}, beast=True)
    assert any("skin-tinted" in x and "malehands" in x for x in f)
    assert not any("skin-tinted" in x for x in A.audit_worn(SKEL, {"a.nif": _shaded("Hand", 5, human)}, beast=False)[0])
    for t in (1, 16):
        f, _ = A.audit_worn(SKEL, {"meshes/x/robe_0.nif": _shaded("Robe", t, own)})
        assert any("env-mapped" in x for x in f)
    ok = frozenset({"x\\Robe_0.nif"})
    assert A.audit_worn(SKEL, {"meshes/x/robe_0.nif": _shaded("Robe", 1, own)}, envmap_ok=ok)[0] == []
    assert A.audit_worn(SKEL, {"a.nif": _shaded("Robe", 0, own)})[0] == []


def test_worn_body_skin_under_robes_is_a_note_not_a_fault():
    body = "textures\\actors\\character\\female\\femalebody_1.dds"
    f, n = A.audit_worn(SKEL, {"a.nif": _shaded("robesskin", 5, body)})
    assert f == [] and any("femalebody" in x for x in n)


def test_worn_female_label_names_the_female_piece():
    mesh = _nif(["Hands"], [_node(0)]) + s(b"textures\\x\\FemaleHands_1.dds")
    f, _ = A.audit_worn(SKEL, {"g_0.nif": mesh})
    assert any("(femalehands)" in x for x in f)


SKEL = _nif(["NPC Head [Head]", "NPC L Hand [LHnd]"], [_node(0), _node(1)])


def test_worn_clean_mesh_passes():
    f, n = A.audit_worn(SKEL, {"a_0.nif": _worn("Gauntlets", ["NPC L Hand [LHnd]"])})
    assert f == [] and n == []


def test_worn_missing_bone_nonfinite_and_human_shape():
    bad = _worn("HandMale_Big1stperson", ["NPC Tail [Tail1]"], x=float("nan"))
    text = "\n".join(A.audit_worn(SKEL, {"g_0.nif": bad})[0])
    assert "Tail [Tail1]" in text and "not finite" in text and "handmale" in text
    assert "handmale" not in "\n".join(A.audit_worn(SKEL, {"g_0.nif": bad}, beast=False)[0])
    inf = _worn("Robe", ["NPC Head [Head]"], x=float("inf"))
    assert any("not finite" in x for x in A.audit_worn(SKEL, {"r_0.nif": inf})[0])


def test_worn_human_texture_flagged():
    mesh = _nif(["Robe"], [_node(0)]) + s(b"textures\\x\\MaleHands_d.dds")
    f, _ = A.audit_worn(SKEL, {"r_1.nif": mesh})
    assert any("malehands" in x for x in f)


def test_worn_pair_must_match():
    a = _worn("Robe", ["NPC Head [Head]"], nverts=3)
    b = _worn("Robe", ["NPC Head [Head]"], nverts=4)
    f, _ = A.audit_worn(SKEL, {"robe_0.nif": a, "robe_1.nif": b})
    assert any("differ" in x for x in f)
    assert A.audit_worn(SKEL, {"robe_0.nif": a, "robe_1.nif": a})[0] == []


def test_worn_textures_root_and_physics_notes(tmp_path):
    mesh = _worn("Robe", ["NPC Head [Head]"], extra=["robe_hdt.xml"]) + s(b"textures\\a\\robe.dds")
    f, n = A.audit_worn(SKEL, {"r_0.nif": mesh}, textures_root=tmp_path)
    assert any("robe.dds" in x for x in f) and any("robe_hdt.xml" in x for x in n)
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "robe.dds").write_bytes(b"")
    assert A.audit_worn(SKEL, {"r_0.nif": mesh}, textures_root=tmp_path)[0] == []


def _partitioned(nverts, weights=(1.0, 0, 0, 0), index=0, x=0.0):
    """A skinned SSE mesh: bone node (0), skin (1) naming its partition (3), the shape (2) with no vertex data of
    its own, and the partition holding the vertices (position, bitangent X, 4 half weights, 4 byte indices)."""
    desc = 7 | (4 << 28) | ((1 | 0x40) << 44)

    def vert(v):
        return (struct.pack("<4f", x if v == 0 else 1.0, 0, 0, 0) + struct.pack("<4e", *weights)
                + bytes([index, 0, 0, 0]))
    data = b"".join(vert(v) for v in range(nverts))
    skin = ("BSDismemberSkinInstance", struct.pack("<iiiI", -1, 3, -1, 1) + struct.pack("<i", 0))
    shape = _av(1) + b"\0" * 16 + struct.pack("<iii", 1, -1, -1) + struct.pack("<QHHI", desc, 0, 0, 0)
    part = ("NiSkinPartition", struct.pack("<IIIQ", 1, len(data), 28, desc) + data)
    return _nif(["NPC Head [Head]", "Robe"], [_node(0), skin, ("BSTriShape", shape), part])


def test_worn_skinned_vertices_read_from_the_partition():
    good = _partitioned(3)
    assert A.WornNif(good).shapes()[0]["verts"] == 3
    assert A.audit_worn(SKEL, {"r_0.nif": good})[0] == []
    for bad in (_partitioned(3, weights=(0, 0, 0, 0)), _partitioned(3, index=5)):
        assert any("weighted to no bone" in f for f in A.audit_worn(SKEL, {"r_0.nif": bad})[0])
    assert any("not finite" in f for f in A.audit_worn(SKEL, {"r_0.nif": _partitioned(3, x=float("nan"))})[0])
    f, _ = A.audit_worn(SKEL, {"r_0.nif": good, "r_1.nif": _partitioned(4)})
    assert any("differ" in x for x in f)


def _skinned(nbones=2, palette=(0, 1), vmap=(0, 1, 2), tris=(0, 1, 2), index=0, xs=(0.0, 1.0, 2.0), parts=1):
    """A skinned SSE mesh read whole: bone nodes, a dismember skin of `parts` partitions, the shape, and a skin
    partition with one partition (palette, vertex map, triangles and triangles copy, every vertex weighted wholly to
    bone `index` of the skin's list)."""
    desc = 7 | (4 << 28) | ((1 | 0x40) << 44)
    data = b"".join(struct.pack("<4f", x, 0, 0, 0) + struct.pack("<4e", 1, 0, 0, 0) + bytes([index, 0, 0, 0])
                    for x in xs)
    nv = len(vmap)
    skin = ("BSDismemberSkinInstance", struct.pack("<iiiI", -1, nbones + 2, -1, nbones)
            + struct.pack(f"<{nbones}i", *range(nbones)) + struct.pack("<I", parts) + struct.pack("<HH", 257, 32) * parts)
    shape = _av(nbones) + b"\0" * 16 + struct.pack("<iii", nbones, -1, -1) + struct.pack("<QHHI", desc, 0, 0, 0)
    part = struct.pack("<IIIQ", 1, len(data), 28, desc) + data
    part += struct.pack("<5H", nv, len(tris) // 3, len(palette), 0, 4) + struct.pack(f"<{len(palette)}H", *palette)
    part += b"\1" + struct.pack(f"<{nv}H", *vmap) + b"\1" + struct.pack(f"<{4 * nv}f", *([1, 0, 0, 0] * nv))
    part += b"\1" + struct.pack(f"<{len(tris)}H", *tris) + b"\1" + bytes([0, 0, 0, 0] * nv)
    part += b"\0\0" + struct.pack("<Q", desc) + struct.pack(f"<{len(tris)}H", *tris)
    names = ["NPC Head [Head]", "NPC L Hand [LHnd]"][:nbones] + ["Robe"]
    return _nif(names, [_node(i) for i in range(nbones)] + [skin, ("BSTriShape", shape), ("NiSkinPartition", part)])


def test_worn_skin_partition_read_whole():
    assert A.audit_worn(SKEL, {"r_0.nif": _skinned()})[0] == []
    cases = {"names a bone past": _skinned(palette=(0, 5)), "maps a vertex past": _skinned(vmap=(0, 1, 9)),
             "triangle past": _skinned(tris=(0, 1, 7)), "outside its palette": _skinned(palette=(1,)),
             "names 2 partitions": _skinned(parts=2)}
    for words, bad in cases.items():
        f = A.audit_worn(SKEL, {"r_0.nif": bad})[0]
        assert any(words in x for x in f), (words, f)
    short = _skinned()[:-4]
    assert A.WornNif(_skinned()).shapes()  # the made-up mesh is read; a cut one is no crash of the audit
    f, _ = A.audit_worn(SKEL, {"r_0.nif": _skinned(), "r_1.nif": _skinned(xs=(0.0, 1.0, 80.0))})
    assert any("tear as weight blends" in x for x in f)
    assert A.audit_worn(SKEL, {"r_0.nif": _skinned(), "r_1.nif": _skinned(xs=(0.5, 1.0, 2.5))})[0] == []
    assert short


def test_worn_proven_bad_mesh_fails():
    f, _ = A.audit_worn(SKEL, {"meshes\\x\\bad_0.nif": _skinned()}, proven_bad={"x/bad_0.nif": "slabs in game"})
    assert any("proven unsound in game: slabs in game" in x for x in f)
    assert any("an-wamasu/2beltedrobe_0.nif" in k for k in A.WORN_PROVEN_BAD)


def test_distr_scan(tmp_path):
    (tmp_path / "Argonia_DISTR.ini").write_text("; Guard comment\nOutfit = 0x1|IsGuardFaction\nSpell = 0x2|Bandit\n")
    (tmp_path / "x_KID.ini").write_text("Keyword = K|ANP_Guard,Foo\nKeyword = K|NPCBard\n")
    hits = A.scan_distr(tmp_path)
    assert len(hits) == 2 and "IsGuardFaction" in hits[0] and "ANP_Guard" in hits[1]
    assert len(A.scan_distr(tmp_path, ["Bard"])) == 3


def test_a_shape_swapped_by_alternate_textures_needs_none_of_its_own():
    import struct
    from types import SimpleNamespace
    from tools.newworld import assets_audit as AA
    from tools.newworld.place import texsets
    a = AA.Audit.__new__(AA.Audit)
    a.R = SimpleNamespace(read=lambda k: b"nif")
    shapes = [texsets.Shape(0, "Board:0", ["hana\\signs\\citysign01.dds", "hana\\signs\\citysign01_n.dds"]),
              texsets.Shape(1, "Pole", ["wood.dds"])]
    orig = texsets.shapes
    texsets.shapes = lambda b: shapes
    try:
        name = b"Board:0"
        mods = struct.pack("<I", 1) + struct.pack("<I", len(name)) + name + struct.pack("<Ii", 0x800, 0)
        got = a.swapped("meshes\\x.nif", [("MODL", b"x.nif"), ("MODS", mods)])
        assert got == {AA.norm_asset("textures\\hana\\signs\\citysign01.dds"), AA.norm_asset("textures\\hana\\signs\\citysign01_n.dds")}
        assert a.swapped("meshes\\x.nif", [("MODL", b"x.nif")]) == set()
    finally:
        texsets.shapes = orig


def _sub(sig: bytes, data: bytes) -> bytes:
    import struct
    return sig + struct.pack("<H", len(data)) + data


def _rec(sig: bytes, fid: int, body: bytes) -> bytes:
    import struct
    return sig + struct.pack("<III", len(body), 0, fid) + b"\0" * 8 + body


def _grup(label: bytes, gtype: int, inner: bytes) -> bytes:
    import struct
    return b"GRUP" + struct.pack("<I", 24 + len(inner)) + label + struct.pack("<i", gtype) + b"\0" * 8 + inner


def test_a_streamed_plugin_yields_what_a_whole_read_holds(tmp_path):
    """2026-12-15: the assets audit and the landing check read the world file whole (2.9 and 2.6 GB); streamed, each
    pass walks the mapped file and gives the same records, in order, with their groups, the top-level filter kept."""
    import struct
    hdr = _rec(b"TES4", 0, _sub(b"HEDR", b"\0" * 12) + _sub(b"MAST", b"Skyrim.esm\0"))
    stat = _grup(b"STAT", 0, _rec(b"STAT", 0x01000800, _sub(b"EDID", b"Rock\0") + _sub(b"MODL", b"r.nif\0")))
    refs = _rec(b"REFR", 0x01000900, _sub(b"NAME", struct.pack("<I", 0x01000800)))
    wrld = _grup(b"WRLD", 0, _rec(b"WRLD", 0x01000801, _sub(b"EDID", b"W\0")) + _grup(struct.pack("<I", 0x01000801), 1, refs))
    f = tmp_path / "W.esm"
    f.write_bytes(hdr + stat + wrld)
    whole, lazy = Plugin.read(f), Plugin.stream(f)
    assert lazy.masters == whole.masters == ["Skyrim.esm"]
    pick = lambda rs: [(r.sig, r.formid, r.subs, r.parents) for r in rs]
    assert pick(lazy.records()) == pick(whole.records()) and len(whole.records()) == 3
    assert pick(lazy.records("REFR")) == pick(whole.records("REFR"))              # a second pass walks it again
    assert pick(Plugin.stream(f, {"STAT"}).records()) == pick(Plugin.read(f, {"STAT"}).records())
    assert next(iter(lazy.records("REFR"))).ref("NAME") == "000800:W.esm"
