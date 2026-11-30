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
    got = A.engine_overrides(resolver("bmv"), sky)
    assert [(e["path"], e["mod"], e["missing"]) for e in got] == [
        ("meshes\\effects\\watersplash.nif", "bmv", ["textures\\effects\\water_ring.dds"])]
    assert A.engine_overrides(resolver("argonia-skse"), sky) == []
