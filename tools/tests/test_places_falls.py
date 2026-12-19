"""What falls at cell load (tools/places/draft/falls.py), from real placings: a loose moving body with nothing under it
falls (the woven disc, alone on Jal-Veesa's hut wall; King of the Murkmire's torchbug lantern, whose animation flies
only its bugs, hung in Helstrom's trees); still copies stay; King of the Murkmire's eggs take a static of ours over the still copy
at the build; Don't Havok Settle is carried from the source ref. Reads the player's own held models; skipped on a machine without them."""
import json
import shutil
import subprocess

import pytest

from tools.newart import still
from tools.places import build as PB
from tools.places import own_bases
from tools.places.assets.resolve import default, norm
from tools.places.draft import falls

DISC = "GV_Meshes/ArgonianNest/WallHanging01.nif"
LANTERN = "critters/firefly/fireflyinjar.nif"
TABLE = "argonia/furniture/rustictable03.nif"   # King of the Murkmire's table in Jal-Veesa's Fishers' hut
EGG = "King of the Murkmire.esp:1655EC"
# Helstrom's South Gate lodging sign: the two disc faces, as the place files set them
DISC_A = {"id": "a", "pos": [-75709.39, 55704.78, 375.88], "rot": [1.5708, 1.05592, 3.14159], "scale": 1.69}
DISC_B = {"id": "b", "pos": [-75789.4, 55750.05, 375.88], "rot": [4.71239, 5.22726, 0.0], "scale": 1.69}
# Jal-Veesa's clutch carried from King of the Murkmire (source refs 165606 and 165600)
EGG_A = {"id": "e1", "base": EGG, "pos": [-91025.29, 174720.93, 701.36], "rot": [1.9934876, 0.9703413, 3.56505], "scale": 1.5}
EGG_B = {"id": "e2", "base": EGG, "pos": [-90981.57, 174719.16, 699.59], "rot": [2.7236228, -0.8711717, 2.09676], "scale": 1.4}


def _held(model):
    data = default().read(norm(model, "meshes"))
    if data is None:
        pytest.skip(f"{model} is not held on this machine")
    return data


@pytest.fixture
def files():
    held = _held(DISC)
    falls._memo.clear()
    yield {"held.nif": held, "copy.nif": still.fixed(held), "lantern.nif": _held(LANTERN)}
    falls._memo.clear()


def _bases(model, kind="STAT"):
    disc = [[-16.6, -16.6, 27.2], [16.6, 16.6, 31.5]]                 # the woven disc's mesh, a thin round
    return {"X:1": {"edid": "Disc", "type": kind, "model": model, "bounds": disc}}


class _Flat:
    """Ground at one height."""
    def __init__(self, z):
        self.z = z

    def height(self, x, y):
        return self.z


def test_a_lone_disc_hung_with_nothing_under_it_falls_and_one_on_the_ground_stays(files):
    lone = [{**DISC_A, "base": "X:1"}]                         # as Jal-Veesa's spell seller's disc fell (still 630)
    got = falls.faults(lone, _bases("held.nif"), files.get, ground=_Flat(0.0))
    assert [g.split(" ")[0] for g in got] == ["a"]
    low = falls.faults(lone, _bases("held.nif"), files.get, ground=_Flat(375.88 - 30))
    assert low == []                                           # the disc's foot is on the ground


def test_a_body_on_a_copied_rooms_source_piece_stays(files):
    from tools.places.look import geom as lg
    from tools.places.draft import obvious
    hung = {**DISC_A, "base": "X:1"}
    lo, hi = lg.aabb(obvious.piece({**hung, "base": "_"}, {"_": _bases("held.nif")["X:1"]}))
    under = {**hung, "id": "floor", "pos": [hung["pos"][0], hung["pos"][1], hung["pos"][2] - (hi[2] - lo[2])]}
    assert [g.split(" ")[0] for g in falls.faults([hung], _bases("held.nif"), files.get)] == ["a"]
    # the room's source piece under it (a floor or a table its refs file does not hold) bears it, and is not judged
    assert falls.faults([hung], _bases("held.nif"), files.get, support=[under]) == []


def test_a_floor_under_its_own_roof_bears(monkeypatch):
    import numpy as np
    from tools.places import shape, xform
    monkeypatch.setattr(shape, "REAL", False)
    # a hut's shell as King of the Murkmire's MurkmireHouse03intA is: floor and roof in one mesh, the roof its top
    tris = np.concatenate([shape.box_tris(lo, hi) for lo, hi in
                           (([-200, -200, 0], [200, 200, 4]), ([-200, -200, 300], [200, 200, 310]))])
    shape.register("test/hutshell.nif", tris.reshape(-1, 3), np.arange(len(tris) * 3).reshape(-1, 3))
    shell = {"id": "shell", "model": "test/hutshell.nif", "resolved": True,
             "m": xform.matrix([0, 0, 0], [0, 0, 0], 1.0), "lo": [-200, -200, 0], "hi": [200, 200, 310]}
    assert falls._rests([shell], 20.0, 20.0, 4.0, "barrel")          # an open barrel on the hut's floor
    assert not falls._rests([shell], 20.0, 20.0, 150.0, "barrel")    # one in the air between floor and roof


def test_still_copies_hung_stay(files):
    pair = [{**DISC_A, "base": "X:1"}, {**DISC_B, "base": "X:1"}]
    assert falls.faults(pair, _bases("copy.nif"), files.get, ground=_Flat(0.0)) == []


def test_a_hung_torchbug_lantern_falls_its_animation_flies_only_the_bugs(files):
    """The jar's body sits on the root while the controllers drive the bugs: hung from a rope in Helstrom's trees, it
    lay on its side on the ground (owner, #131 item 16); stood on a pole's top it rests."""
    hung = {"id": "helstrom.LOOK097SWAP", "base": "X:1", "pos": [-88056.75, 74536.46, 973.998], "rot": [0, 0, 5.43599]}
    assert still.falls(files["lantern.nif"]) and falls.animated(files["lantern.nif"])
    assert falls.driven(files["lantern.nif"]) == set() and not falls.animated(files["held.nif"])
    bases = {"X:1": {"edid": "TorchbugLantern01", "type": "MSTT", "model": "lantern.nif", "bounds": [[-12, -12, 0], [12, 12, 30]]}}
    assert [g.split(" ")[0] for g in falls.faults([hung], bases, files.get, ground=_Flat(0.0))] == [hung["id"]]
    assert falls.faults([hung], bases, files.get, ground=_Flat(973.998)) == []      # stood on the ground it rests


def test_bethesdas_hinged_board_has_no_free_body():
    assert still.falls(_held("clutter/signage/whiterun/signwralchemyshop01.nif")) == []


def test_the_build_places_still_eggs():
    refs = [dict(EGG_A), dict(EGG_B)]
    rows = own_bases.plan_own(refs, lambda n: f"Argonia.esp:{abs(hash(n)) % 0xFFFFFF:06X}", "test-place")
    assert [r["model"] for r in rows if r["kind"] == "modelstatic"] == ["argonia/still/argonia/argonianeggs/dragoneggs4.nif"]
    assert own_bases.STILL_REPLACES[EGG] in own_bases.PACK_STATICS and all(r["base"].startswith("Argonia.esp:") for r in refs)


def test_the_build_places_a_still_copy_of_a_carried_wall_hanging():
    """Mud Mother Grove's own wall hanging (GV_WallArt01), set by a place as it is, hangs as the still disc."""
    refs = [{"id": "p.ELDERSDISC", "base": "ArgonianLakeHouse.esl:000010", "pos": [0, 0, 300], "rot": [0, 0, 0]}]
    rows = own_bases.plan_own(refs, lambda n: f"Argonia.esp:{abs(hash(n)) % 0xFFFFFF:06X}", "test-place")
    assert [r["model"] for r in rows if r["kind"] == "modelstatic"] == ["argonia/still/gv_meshes/argoniannest/wallhanging01.nif"]
    assert refs[0]["base"].startswith("Argonia.esp:")


def test_dont_havok_settle_is_carried_from_the_source_ref_while_its_base_is():
    assert PB.dont_havok_settle({}, 0x20000400) and not PB.dont_havok_settle({}, 0x400)
    assert PB.dont_havok_settle({}, "536870912") and not PB.dont_havok_settle({}, "0")
    assert PB.dont_havok_settle({}, ["dont_havok_settle"]) and not PB.dont_havok_settle({}, ["persistent"])
    assert not PB.dont_havok_settle({"swapped_from": "Skyrim.esm:02D847"}, ["dont_havok_settle"])


@pytest.mark.skipif(shutil.which("dotnet", path=str(PB.Path.home() / ".dotnet")) is None, reason="no dotnet here")
def test_the_writer_sets_dont_havok_settle():
    PB.build_tool()
    rows = json.dumps([{"persistent": True}, {"dont_havok_settle": True, "disabled": True}, {}])
    r = subprocess.run(["dotnet", str(PB.TOOL), "flagtest", rows], env=PB.DOTNET_ENV, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads(r.stdout.strip().splitlines()[-1]) == [0x400, 0x20000800, 0]


def test_a_thing_on_a_copied_rooms_carried_table_stays(files):
    """Our scroll set on a table the room carries from its source (Jal-Veesa's Fishers' hut) is held by that table,
    which is in the room's source cell, not in our rows; the table itself is never judged."""
    _held(TABLE)
    disc = {"id": "a", "base": "X:1", "pos": [0.0, 0.0, 26.33 - 27.2], "rot": [0, 0, 0], "scale": 1.0}   # its foot on the top
    table = {"id": "t", "base": "T:1", "pos": [0.0, 0.0, 0.0], "rot": [0, 0, 0], "scale": 1.0}
    bases = {**_bases("held.nif"), "T:1": {"edid": "ALPARusticTable03", "type": "STAT", "model": TABLE,
                                           "bounds": [[-45, -43, -28], [43, 43, 27]]}}
    assert [g.split(" ")[0] for g in falls.faults([disc], bases, files.get)] == ["a"]
    assert falls.faults([disc], bases, files.get, support=[table]) == []
