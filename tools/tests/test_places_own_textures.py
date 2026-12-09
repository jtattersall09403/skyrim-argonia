"""The plugin check reads every texture set of ours back from the built plugin: its diffuse and normal are the plan's
paths with only the leading `textures\\` dropped (a mod's `gv_textures\\` folder kept whole), so a writer that
mangles a path fails the build's check, never the game."""
import struct

from tools.places import check as C


def sub(sig: str, text: str) -> bytes:
    d = text.encode("cp1252") + b"\0"
    return sig.encode() + struct.pack("<H", len(d)) + d


def record(sig: str, formid: int, subs: bytes) -> bytes:
    return sig.encode() + struct.pack("<IIIIHH", len(subs), 0, formid, 0, 44, 0) + subs


def plugin(tmp_path, sets: list[tuple[str, str, str]]):
    recs = b"".join(record("TXST", 0x800 + i, sub("EDID", e) + sub("TX00", d) + sub("TX01", n))
                    for i, (e, d, n) in enumerate(sets))
    grup = b"GRUP" + struct.pack("<I", 24 + len(recs)) + b"TXST" + struct.pack("<iII", 0, 0, 0) + recs
    head = record("TES4", 0, sub("MAST", "Skyrim.esm") + struct.pack("<4sH", b"DATA", 8) + b"\0" * 8)
    p = tmp_path / "T.esp"
    p.write_bytes(head + grup)
    return p


OWN = [{"kind": "txst", "edid": "DiscFace_P", "diffuse": "textures/argonia/signs/disc-spells.dds",
        "normal": "textures/gv_textures/argonianresources/wallhanging01_n.dds"},
       {"kind": "static", "edid": "Disc_P"}]


def test_only_the_leading_textures_folder_is_dropped():
    assert C.texture_rel("textures/gv_textures/a/b_n.dds") == "gv_textures\\a\\b_n.dds"
    assert C.texture_rel("Textures\\x.dds") == "x.dds"


def test_a_texture_set_written_as_planned_passes(tmp_path):
    esp = plugin(tmp_path, [("DiscFace_P", "argonia\\signs\\disc-spells.dds", "gv_textures\\argonianresources\\wallhanging01_n.dds")])
    assert C.own_texture_paths(OWN, esp) == []


def test_a_mangled_path_or_a_missing_set_is_named(tmp_path):
    esp = plugin(tmp_path, [("DiscFace_P", "argonia\\signs\\disc-spells.dds", "gv_argonianresources\\wallhanging01_n.dds")])
    got = C.own_texture_paths(OWN, esp)
    assert len(got) == 1 and "TX01" in got[0] and "gv_argonianresources" in got[0]
    empty = plugin(tmp_path, [])
    assert C.own_texture_paths(OWN, empty) == ["texture set DiscFace_P: not in the plugin"]


def stat_plugin(tmp_path, model: str):
    rec = record("STAT", 0x900, sub("EDID", "Disc_P") + sub("MODL", model))
    grup = b"GRUP" + struct.pack("<I", 24 + len(rec)) + b"STAT" + struct.pack("<iII", 0, 0, 0) + rec
    head = record("TES4", 0, sub("MAST", "Skyrim.esm") + struct.pack("<4sH", b"DATA", 8) + b"\0" * 8)
    p = tmp_path / "S.esp"
    p.write_bytes(head + grup)
    return p


DISC = [{"kind": "modelstatic", "edid": "Disc_P", "model": "argonia/still/gv_meshes/argoniannest/wallhanging01.nif"}]


def test_a_model_keeps_a_meshes_folder_inside_its_path(tmp_path):
    """The woven disc's still copy lives under argonia\\still\\gv_meshes\\: only a leading meshes\\ is dropped."""
    assert C.mesh_rel("meshes/argonia/still/gv_meshes/x.nif") == "argonia\\still\\gv_meshes\\x.nif"
    assert C.own_model_paths(DISC, stat_plugin(tmp_path, "argonia\\still\\gv_meshes\\argoniannest\\wallhanging01.nif")) == []
    got = C.own_model_paths(DISC, stat_plugin(tmp_path, "argonia\\still\\gv_argoniannest\\wallhanging01.nif"))
    assert len(got) == 1 and "gv_argoniannest" in got[0]


def ref_plugin(tmp_path, formids: list[int]):
    """A plugin of one exterior cell group holding a REFR of each form id (own index 1: one master)."""
    recs = b"".join(record("REFR", (1 << 24) | f, sub("EDID", f"r{f}")) for f in formids)
    grup = b"GRUP" + struct.pack("<I", 24 + len(recs)) + b"WRLD" + struct.pack("<iII", 0, 0, 0) + recs
    head = record("TES4", 0, sub("MAST", "Skyrim.esm") + struct.pack("<4sH", b"DATA", 8) + b"\0" * 8)
    p = tmp_path / "ArgoniaNWPlaces.esp"
    p.write_bytes(head + grup)
    return p


def test_a_planned_ref_the_built_plugin_lacks_is_named(tmp_path):
    esp = ref_plugin(tmp_path, [0x15CA4])
    refs = [{"id": "p.SAW", "fk": "ArgoniaNWPlaces.esp:015CA4", "base": "Skyrim.esm:06D611"},
            {"id": "p.DRUM", "fk": "ArgoniaNWPlaces.esp:015CA5", "base": "K.esp:01ACD5"}]
    got = C.refs_absent(refs, esp)
    assert len(got) == 1 and "p.DRUM" in got[0]


def test_an_own_model_no_data_file_holds_is_named():
    class Res:
        def ident(self, key):
            return ("bsa", "Skyrim - Meshes0.bsa") if key == "meshes\\clutter\\common\\drum01.nif" else None
    own = [{"kind": "modelstatic", "edid": "A", "model": "clutter/common/drum01.nif"},
           {"kind": "modelstatic", "edid": "B", "model": "argonia/none/gone.nif"}]
    got = C.own_models_unloadable(own, Res())
    assert len(got) == 1 and "gone.nif" in got[0]
