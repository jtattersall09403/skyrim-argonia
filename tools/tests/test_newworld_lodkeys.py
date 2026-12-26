"""Which code of the far landscape is proven on the small world (tools/newworld/world/lodkeys.py). Nothing here decides that
a part of it is made again: that is an edit's (test_farland.py)."""
import struct
import zlib

from tools.newworld.world import lodkeys

SETTINGS = {"terrain": {"tool": {"rev": 1}, "post": {"rev": 1, "meshes": {"QualityLOD4": 4}}},
            "texgen": {"tool": {"rev": 1}, "post": {"rev": 1}}, "dyndolod": {"rev": 1}}
TOOLS = {"xlodgen": "x1", "dyndolod": "d1", "dyndolod-resources": "r1"}


def sub(sig, data):
    return sig + struct.pack("<H", len(data)) + data


def rec(sig, formid, body, flags=0, compress=False):
    if compress:
        body = struct.pack("<I", len(body)) + zlib.compress(body)
        flags |= lodkeys.COMPRESSED
    return sig + struct.pack("<IIIII", len(body), flags, formid, 0, 0) + body


def grup(label, kind, content):
    return b"GRUP" + struct.pack("<I", 24 + len(content)) + label + struct.pack("<iII", kind, 0, 0) + content


def esm(land=b"\x01" * 40, water=1.0, ref_x=10.0, stat_flags=0, mnam=b"\0" * 28, interior=b"a", marker_x=0.0, cell_name=b"",
        fern_id=0x511, fern=b"fern.dds", mud=b"mud.dds", navm=b"\x01"):
    refr = rec(b"REFR", 0x900, sub(b"NAME", struct.pack("<I", 0x800)) + sub(b"DATA", struct.pack("<6f", ref_x, 0, 0, 0, 0, 0)))
    refr += rec(b"REFR", 0x901, sub(b"NAME", struct.pack("<I", 0x32)) + sub(b"DATA", struct.pack("<6f", marker_x, 0, 0, 0, 0, 0)))
    cell = rec(b"CELL", 0x700, (sub(b"EDID", cell_name + b"\0") if cell_name else b"") + sub(b"DATA", b"\x02\x00") + sub(b"XCLC", struct.pack("<iiI", 3, -4, 0)) + sub(b"XCLW", struct.pack("<f", water))
               + sub(b"XCLR", b"\x01\x02\x03\x04"))
    children = grup(struct.pack("<I", 0x700), 6, grup(struct.pack("<I", 0x700), 9, rec(b"LAND", 0x701, sub(b"VHGT", land), compress=True) + refr
                                                                         + rec(b"NAVM", 0x702, sub(b"NVNM", navm))))
    wrld = rec(b"WRLD", 0x600, sub(b"EDID", b"ArgoniaBlackMarsh\0") + sub(b"DNAM", struct.pack("<ff", -2048, 0)) + sub(b"MNAM", mnam))
    world = grup(b"WRLD", 0, wrld + grup(struct.pack("<I", 0x600), 1, grup(struct.pack("<i", 0), 4, grup(struct.pack("<i", 0), 5, cell + children))))
    stat = grup(b"STAT", 0, rec(b"STAT", 0x800, sub(b"EDID", b"Tree\0") + sub(b"MODL", b"t.nif\0"), flags=stat_flags))
    txst = grup(b"TXST", 0, rec(b"TXST", 0x510, sub(b"EDID", b"MudSet\0") + sub(b"TX00", mud + b"\0"))
                + rec(b"TXST", fern_id, sub(b"EDID", b"FernSet\0") + sub(b"TX00", fern + b"\0")))  # a plant's: no land's
    ltex = grup(b"LTEX", 0, rec(b"LTEX", 0x500, sub(b"EDID", b"Mud\0") + sub(b"TNAM", struct.pack("<I", 0x510))))
    cells = grup(b"CELL", 0, rec(b"CELL", 0x400, sub(b"EDID", interior + b"\0") + sub(b"XCLW", struct.pack("<f", 5.0))))
    return rec(b"TES4", 0, sub(b"HEDR", b"\0" * 12)) + txst + ltex + stat + cells + world


def test_the_committed_settings_hold_every_step():
    import json
    s = json.loads(lodkeys.SETTINGS.read_text())
    assert all("rev" in x for x in (s["terrain"]["tool"], s["terrain"]["post"], s["texgen"]["tool"], s["texgen"]["post"], s["dyndolod"]))
    m = s["terrain"]["post"]["meshes"]
    assert m["ProtectCellBorders"] == "True" and m["WaterDeltaLOD32"] == 550
    assert s["dyndolod"]["tick"] == ["Ultra"]  # tree LOD into object LOD: the world map's trees
    assert s["dyndolod"]["untick"] == ["Dynamic LOD", "Occlusion data", "Terrain underside"]


def test_a_steps_code_key_follows_its_own_scripts_settings_and_tools(tmp_path):
    """The proof (what `lod.sh selftest` and `lod.sh trial` record and the make and an edit ask for): a change to the plan's writer
    asks texgen and dyndolod to be proven again and leaves terrain; a driver script asks all; a step's own
    setting or tool asks that step and the edit, which runs them all."""
    for files in lodkeys.PROOF.values():
        for f in files:
            (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / f).write_text(f)
            assert (lodkeys.REPO / f).exists(), f
    base = lodkeys.proof_keys(SETTINGS, TOOLS, tmp_path)
    assert set(base) == {"terrain", "texgen", "dyndolod", "edit"}

    def moved(settings=SETTINGS, tools=TOOLS):
        now = lodkeys.proof_keys(settings, tools, tmp_path)
        return {s for s in base if now[s] != base[s]}
    assert moved() == set()
    (tmp_path / "tools/newworld/world/lodplan.py").write_text("changed")
    assert moved() == {"texgen", "dyndolod"}
    (tmp_path / "tools/newworld/world/lodplan.py").write_text("tools/newworld/world/lodplan.py")
    (tmp_path / "infra/gpu-box/lod.ps1").write_text("changed")
    assert moved() == {"terrain", "texgen", "dyndolod", "edit"}
    (tmp_path / "infra/gpu-box/lod.ps1").write_text("infra/gpu-box/lod.ps1")
    assert moved(settings={**SETTINGS, "dyndolod": {"rev": 2}}) == {"dyndolod", "edit"}
    assert moved(tools={**TOOLS, "xlodgen": "x2"}) == {"terrain", "edit"}


def test_the_committed_grass_setting_and_tool_pin():
    import json
    s = json.loads(lodkeys.SETTINGS.read_text())
    assert isinstance(s["grass"]["on"], bool) and s["dyndolod"]["tick_grass"] == ["Grass LOD"]
    assert "fasterngio" in {m["id"] for m in json.loads(lodkeys.TOOLS.read_text())["mods"]}


def test_the_committed_roads_setting():
    import json
    r = json.loads(lodkeys.SETTINGS.read_text())["roads"]
    assert r["on"] is True and 0 < r["ratio"] < 1 and r["gain"] == 1.0


def test_the_small_worlds_marks_follow_its_file_its_code_and_the_preset(tmp_path):
    f = tmp_path / "s.esm"
    f.write_bytes(esm())
    proof = {"terrain": "a", "texgen": "b"}
    a = lodkeys.small_keys(f, proof, "Medium")
    assert a != lodkeys.small_keys(f, proof, "Low")
    b = lodkeys.small_keys(f, {**proof, "texgen": "c"}, "Medium")
    assert a["terrain"] == b["terrain"] and a["texgen"] != b["texgen"]
    f.write_bytes(esm(ref_x=20.0))
    assert lodkeys.small_keys(f, proof, "Medium")["terrain"] != a["terrain"]


def test_no_key_of_the_real_far_landscape_exists():
    """Its make is marked with one id and its edits with theirs: no input's hash can ask for a remake."""
    assert not any(hasattr(lodkeys, n) for n in ("keys", "esm_parts", "roads_inputs"))
