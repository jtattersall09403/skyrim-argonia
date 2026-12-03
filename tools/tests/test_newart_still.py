"""Nothing of ours set to stay put falls at cell load (tools/newart/still.py, tools/places/draft/falls.py): the woven
sign disc's held model carries a moving clutter body the game dropped under every trade sign; each base of ours places
a still copy instead. Reads the player's own held models; skipped on a machine without them."""
import pytest

from tools.newart import still
from tools.places import own_bases
from tools.places.assets.resolve import default, norm
from tools.places.draft import falls

DISC = "GV_Meshes/ArgonianNest/WallHanging01.nif"


def _held(model):
    data = default().read(norm(model, "meshes"))
    if data is None:
        pytest.skip(f"{model} is not held on this machine")
    return data


def test_the_held_disc_falls_and_its_copy_stays():
    held = _held(DISC)
    assert [(b.layer, b.motion) for b in still.falls(held)] == [(4, 2)]   # clutter layer, a moving body
    copy = still.fixed(held)
    assert still.falls(copy) == [] and len(copy) == len(held)
    assert [(b.layer, b.motion, b.quality, b.mass) for b in still.bodies(copy)] == [(1, still.FIXED, still.QUAL_FIXED, 0.0)]


def test_bethesdas_hinged_sign_and_statics_stay():
    assert still.falls(_held("clutter/signage/whiterun/signwralchemyshop01.nif")) == []   # board hinged to a fixed bracket
    assert still.falls(_held("clutter/barrel01.nif")) == []
    assert still.falls(_held("clutter/basket01.nif"))                                     # loose clutter settles


def test_every_disc_sign_places_the_still_copy():
    discs = [s for s in own_bases.SIGNS.values() if "WallHanging01" in s["model"] or "wallhanging01" in s["model"]]
    assert discs and all(s["model"] == "argonia/still/" + DISC.lower() for s in discs)


def test_no_base_of_ours_set_to_stay_falls():
    _held(DISC)
    rows = [r for r in own_bases.own_rows() if r["type"] in falls.STAYS and r.get("model")]
    unread = [r["model"] for r in rows if default().read(norm(r["model"], "meshes")) is None
              and r["model"].startswith(still.PREFIX)]
    assert unread == [], "a still copy does not resolve"
    assert [f"{r['edid']} {r['model']}" for r in rows if falls.moving(r["model"])] == []


def test_a_place_check_names_a_falling_sign():
    held = _held(DISC)
    bases = {"X:1": {"edid": "Disc", "type": "STAT", "model": "held.nif"},
             "X:2": {"edid": "Copy", "type": "STAT", "model": "copy.nif"},
             "X:3": {"edid": "Loose", "type": "MISC", "model": "held.nif"}}
    files = {"held.nif": held, "copy.nif": still.fixed(held)}
    falls._memo.clear()
    refs = [{"id": "a", "base": "X:1"}, {"id": "b", "base": "X:2"}, {"id": "c", "base": "X:3"}]
    got = falls.faults(refs, bases, files.get)
    falls._memo.clear()
    assert len(got) == 1 and got[0].startswith("a (Disc, STAT")
