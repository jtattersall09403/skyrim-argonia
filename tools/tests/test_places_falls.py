"""What falls at cell load (tools/places/draft/falls.py), from real placings: a lone moving body hung in the air stays
(King of the Murkmire's torchbug lantern, seen hanging in Helstrom); two moving bodies hung inside one another drop
(the woven trade discs, back to back at Helstrom's South Gate); still copies inside one another stay; King of the
Murkmire's eggs laid inside one another take a static of ours over the still copy at the build; Don't Havok Settle
is carried from the source ref. Reads the player's own held models; skipped on a machine without them."""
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
    return {"X:1": {"edid": "Disc", "type": kind, "model": model, "bounds_override": disc}}


def test_two_moving_discs_hung_back_to_back_fall_and_one_alone_stays(files):
    pair = [{**DISC_A, "base": "X:1"}, {**DISC_B, "base": "X:1"}]
    got = falls.faults(pair, _bases("held.nif"), files.get)
    assert [g.split(" ")[0] for g in got] == ["a", "b"] and "(b)" in got[0]
    assert falls.faults(pair[:1], _bases("held.nif"), files.get) == []


def test_still_copies_back_to_back_stay(files):
    pair = [{**DISC_A, "base": "X:1"}, {**DISC_B, "base": "X:1"}]
    assert falls.faults(pair, _bases("copy.nif"), files.get) == []


def test_a_loose_thing_inside_a_moving_sign_is_named_but_not_judged(files):
    bases = {**_bases("held.nif"), "X:2": {**_bases("held.nif")["X:1"], "type": "MISC", "edid": "Loose"}}
    got = falls.faults([{**DISC_A, "base": "X:1"}, {**DISC_B, "base": "X:2"}], bases, files.get)
    assert len(got) == 1 and got[0].startswith("a (Disc") and got[0].endswith("(b)")


def test_a_hung_torchbug_lantern_stays(files):
    lantern = {"id": "helstrom.LOOK350SWAP", "base": "X:1", "pos": [7510.104, -4149.5225, 6317.709], "rot": [0, 0, 5.5831876]}
    assert falls.moving("lantern.nif", files.get)                 # a free moving body, alone in the air
    assert falls.faults([lantern], {"X:1": {"edid": "TorchbugLantern01", "type": "MSTT", "model": "lantern.nif"}}, files.get) == []


def test_bethesdas_hinged_board_has_no_free_body():
    assert still.falls(_held("clutter/signage/whiterun/signwralchemyshop01.nif")) == []


def test_the_murkmire_clutch_is_inside_one_another_and_the_build_places_still_eggs():
    _held("argonia/argonianeggs/dragoneggs4.nif")
    refs = [dict(EGG_A), dict(EGG_B)]
    held = {EGG: {"edid": "ArgonianEggBlue01", "type": "STAT", "model": "argonia/argonianeggs/dragoneggs4.nif"}}
    falls._memo.clear()
    saved = dict(own_bases.STILL_REPLACES)
    try:
        own_bases.STILL_REPLACES.clear()
        assert len(falls.faults(refs, held, None)) == 2           # as King of the Murkmire lays them
    finally:
        own_bases.STILL_REPLACES.update(saved)
    assert falls.faults(refs, falls.bases_of(refs)) == []        # as the build places them
    own = own_bases.STILL_REPLACES[EGG]
    rows = own_bases.plan_own(refs, lambda n: f"Argonia.esp:{abs(hash(n)) % 0xFFFFFF:06X}", "test-place")
    assert [r["model"] for r in rows if r["kind"] == "modelstatic"] == ["argonia/still/argonia/argonianeggs/dragoneggs4.nif"]
    assert own in own_bases.PACK_STATICS and all(r["base"].startswith("Argonia.esp:") for r in refs)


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
