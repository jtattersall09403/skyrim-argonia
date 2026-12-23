"""A record the places plugin copies from another mod keeps its id for life, and a set of game files whose carried
plugins name an id that is gone or is another thing is refused before anything is copied (2026-12-23: a fast update of
Gideon renumbered 1,240 copies; the scenes' override of a Helstrom wardrobe named a keyword and every new game crashed)."""
import json
import re
import struct
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tools" / "ArgoniaPlaces" / "Build"


def test_every_copied_id_is_given_once_and_below_the_places_blocks():
    d = json.loads((ROOT / "newworld/places/copyids.json").read_text())
    ids = [int(v, 16) for kind in d["ids"].values() for v in kind.values()]
    assert len(ids) == len(set(ids)) and all(0x1000 <= i <= 0xFFFF for i in ids)


def test_the_writer_counts_no_id_up():
    text = "".join((SRC / n).read_text() for n in ("Write.cs", "People.cs"))
    assert "NextIdTake" not in text and "FormIds.Load(idsFile, FormIds.PlacesBlocks)" in text
    assert not re.search(r"new ForeignCopy\([^;]*0x", text)


def test_both_ways_to_a_set_read_the_links_before_the_set_is_made():
    fast = (ROOT / "tooling/fast_places.sh").read_text()
    full = (ROOT / "infra/gpu-box/places_deploy.sh").read_text()
    assert fast.index("links-into") < fast.index('mv "$d.part" "$SEAL_DIR/$key"')
    assert full.index("links-into") < full.index('seal_make "$lay_key"') and 'links.json="$stg/links.json"' in full
    assert "copyids" in (ROOT / "infra/gpu-box/deploy_keys.sh").read_text()


def _sub(sig, data):
    return sig + struct.pack("<H", len(data)) + data


def _rec(sig, fid, subs):
    return sig + struct.pack("<IIIIHH", len(subs), 0, fid, 0, 44, 0) + subs


def _grup(sig, body):
    return b"GRUP" + struct.pack("<I4sIII", 24 + len(body), sig, 0, 0, 0) + body


def _plugin(path, masters, groups):
    head = _sub(b"HEDR", struct.pack("<fII", 1.7, 1, 0x800)) + b"".join(
        _sub(b"MAST", m.encode() + b"\0") + _sub(b"DATA", b"\0" * 8) for m in masters)
    path.write_bytes(_rec(b"TES4", 0, head) + b"".join(groups))


def test_a_link_to_an_id_that_became_another_thing_is_refused(tmp_path):
    from tools.places import build as B
    from tools.places import plugin_places as PP
    if not B.TOOL.exists():
        pytest.skip("the C# tool is not built here")

    def places(d, wardrobe):
        (d / "places/plugin").mkdir(parents=True)
        g = [_grup(b"KYWD", _rec(b"KYWD", 0x0010F7 if not wardrobe else 0x00140F, _sub(b"EDID", b"ANW_Key\0"))),
             _grup(b"MISC", _rec(b"MISC", 0x0010F7 if wardrobe else 0x00140F, _sub(b"EDID", b"ANW_Wardrobe\0")))]
        _plugin(d / "places/plugin/ArgoniaNWPlaces.esp", [], g)
        return d / "places/plugin/ArgoniaNWPlaces.esp"
    base, new = tmp_path / "base", tmp_path / "new"
    good, bad = places(base, True), places(new, False)
    # a list that names the wardrobe by its id
    scenes = tmp_path / "ArgoniaScenes.esp"
    _plugin(scenes, ["ArgoniaNWPlaces.esp"], [_grup(b"FLST", _rec(
        b"FLST", 0x01000800, _sub(b"EDID", b"ARG_List\0") + _sub(b"LNAM", struct.pack("<I", 0x0010F7))))])
    out = tmp_path / "links.json"
    PP.links_into(good, "-", out, [str(scenes)])
    assert json.loads(out.read_text()) == {"ArgoniaNWPlaces.esp:0010F7": "MiscItem ANW_Wardrobe"}
    with pytest.raises(SystemExit) as e:
        PP.links_into(bad, str(base), tmp_path / "two.json", [str(scenes)])
    assert "ANW_Wardrobe" in str(e.value) and "ANW_Key" in str(e.value) and "ArgoniaScenes.esp" in str(e.value)
    assert not (tmp_path / "two.json").exists()


def test_no_form_id_file_is_ignored():
    r = subprocess.run(["git", "check-ignore", "newworld/places/copyids.json"], cwd=ROOT, capture_output=True)
    assert r.returncode == 1
