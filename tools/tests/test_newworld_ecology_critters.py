"""The ecology stage's critters (insects, fish, swarms as critter spawner refs): the bindings and measures they read."""
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from tools.newworld.ecology import place

SRC = Path(__file__).resolve().parents[2] / "newworld/sources/ecology"
BIND = json.loads((SRC / "bindings.json").read_text())
MEAS = json.loads((SRC / "skyrim_measures.json").read_text())


def test_every_critter_binding_is_a_measured_or_master_base():
    bases = MEAS["critters"]["bases"]
    for kind, b in BIND["critter_kinds"].items():
        if not b.get("critter"):
            continue
        plugin, edid = b["critter"].split(":")
        assert plugin in ("Skyrim.esm", "Black Marsh.esm"), kind      # masters: linked, never copied
        assert plugin == "Black Marsh.esm" or edid in bases, kind    # a Skyrim spawner Skyrim itself places
        assert b["function"] in BIND["critter_functions"] and b["time"] in ("day", "night", "any", "none")
        assert not BIND["kinds"][kind].get("records")


def test_night_bindings_stand_on_night_only_spawners():
    bases = MEAS["critters"]["bases"]
    for kind, b in BIND["critter_kinds"].items():
        if b.get("critter") and b["time"] == "night":
            hours = bases[b["critter"].split(":")[1]]["spawn_hours"]
            assert hours and all(start >= 18 for start, _, _ in hours), kind


def test_a_time_bound_row_never_takes_a_spawner_of_the_other_time():
    for f in (SRC / "regions").glob("*.json"):
        for r in json.loads(f.read_text())["creatures"]:
            b = BIND["critter_kinds"].get(r["kind"], {})
            if b.get("critter") and r["time"] in ("day", "night"):
                assert b["time"] in (r["time"], "none"), (f.stem, r["kind"])


def test_rates_are_skyrims_times_the_critter_factor():
    rates = place.critter_rates(BIND, MEAS)
    f = place.CRITTER_FACTOR
    one = sum(MEAS["critters"]["bases"][n]["refs_per_100_cells_by_class"].get("shore", 0) for n in BIND["critter_functions"]["pond"]
              if n in MEAS["critters"]["bases"]) / 100 * f
    assert abs(rates["pond"]["shore"] - one) < 1e-9 and rates["pond"]["shore"] > rates["pond"].get("forest", 0)


class FakeCell:
    def __init__(self, ground):
        self.ground = ground
        self.road = np.full((33, 33), 1000.0)    # no road near

    def mask(self, row):
        return np.ones((32, 32), bool) if row["habitat"] == self.ground else np.zeros((32, 32), bool)

    def world(self, ry, rx):
        return 100.0 + rx, 200.0 - ry

    def ground_z(self):
        return 0.0


def test_critters_are_of_the_regions_kinds_and_the_cells_ground(monkeypatch):
    monkeypatch.setattr(place, "z_for", lambda cv, r, ry, rx: 16.0)
    rows = [{"kind": "torchbug", "habitat": "marsh", "time": "night", "size_class": "insect", "signature": False},
            {"kind": "fleshfly", "habitat": "any", "time": "day", "size_class": "insect", "signature": False},
            {"kind": "flying-fish", "habitat": "water-salt", "time": "day", "size_class": "small", "signature": False}]
    cv = FakeCell("marsh")
    rates = {"insects": {"shore": 5.0}, "pond": {"shore": 5.0}}
    out = place.critters(cv, "shore", rows, rates, BIND, np.random.default_rng(1), 0.0, Counter(), Counter(), "r")
    assert out and len(out) <= place.CRITTER_CAP
    assert {o["kind"] for o in out} == {"torchbug"}                 # only the kind whose ground the cell holds
    assert all(o["base"] == "Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly" and o["time"] == "night" for o in out)
    again = place.critters(cv, "shore", rows, rates, BIND, np.random.default_rng(1), 0.0, Counter(), Counter(), "r")
    assert out == again                                              # the same seed writes the same refs


def test_road_cells_take_skyrims_road_ratio():
    import json
    from tools.newworld.ecology import place as P
    c = json.loads((P.SRC / "skyrim_country.json").read_text())["critters"]
    assert abs(P.road_critter_factor() - c["road"]["mean"] / c["country"]["mean"]) < 1e-9


def real_cell(kind: str, water_rows: int, flora: dict):
    """A Cellview of 33x33 samples: the north `water_rows` rows are water of `kind`, the rest dry flat ground."""
    legend = {"habitats": ["none", "reed_marsh"], "kinds": ["lake", "ocean", "river", "pond"]}
    flags = np.zeros((33, 33), np.uint8)
    flags[:water_rows] = 1
    hm = np.where(flags == 1, -140.0, 40.0)
    sl = {"hm": hm, "flags": flags, "hab": np.ones((33, 33), np.uint8), "kind": np.full((33, 33), legend["kinds"].index(kind), np.uint8),
          "canopy": np.zeros((33, 33), np.uint8), "slope": np.zeros((33, 33), np.uint8),
          "shore": np.full((33, 33), 100, np.uint16), "road": np.full((33, 33), 10000, np.uint16)}
    return place.Cellview(sl, 0, legend, {"bush": [], "tree": [], "hist": [], **flora}, (0.0, 0.0), 0)


def test_still_water_takes_torchbugs_at_skyrims_density_and_the_sea_none():
    n, km2 = 0, 0.0
    for seed in range(1000):
        cv = real_cell("lake", 16, {})
        km2 += float(cv.water[:32, :32].sum()) * (place.SAMPLE / 70) ** 2 / 1e6
        got = place.torchbugs(cv, [], np.random.default_rng(seed))
        assert all(g["base"] == place.TORCHBUG and g["time"] == "night" for g in got)
        pairs = [g for g in got if g["why"] != "swarm"]
        n += len(pairs)                                              # the spots by Skyrim's density; each grows a swarm
        assert len(pairs) % place.SPOT == 0                          # spots are groups, never a lone spawner
        assert len(got) - len(pairs) <= (place.SWARM - place.SPOT) * len(pairs) // place.SPOT
    assert 0.8 * place.STILL_PER_KM2 < n / km2 < 1.2 * place.STILL_PER_KM2
    for kind in ("ocean", "river"):
        assert not place.torchbugs(real_cell(kind, 16, {}), [], np.random.default_rng(1))


def test_the_draw_counts_toward_still_water_and_spots_stay_within_the_band():
    cv = real_cell("pond", 16, {})
    full = [{"base": "Skyrim.esm:critterSpawnInsects_ManyNocturnalOnly", "x": 0, "y": 0}] * 50
    assert not place.torchbugs(cv, full, np.random.default_rng(3))
    for seed in range(30):
        for g in place.torchbugs(cv, [], np.random.default_rng(seed)):
            assert (-g["y"]) / place.SAMPLE < 16 + (place.STILL_BAND_M + place.SWARM_RING[1]) * 70 / place.SAMPLE + 1


def test_every_hist_gets_a_group_unless_one_stands_by_it():
    hist = (16 * place.SAMPLE, -24 * place.SAMPLE)
    cv = real_cell("ocean", 0, {"hist": [hist, (hist[0] + 200, hist[1])]})   # two pieces of one tree, no still water
    every = place.torchbugs(cv, [], np.random.default_rng(5))
    got = [g for g in every if g["why"] != "swarm"]
    assert len(got) == place.SPOT and all(g["why"] == "hist" for g in got)
    assert place.SPOT < len(every) <= place.HIST_SWARM                  # a Hist's swarm
    for g in every:
        assert math.hypot(g["x"] - hist[0], g["y"] - hist[1]) <= (place.HIST_RING_M[1] + place.SWARM_RING[1]) * 70 + 1
    assert math.hypot(got[0]["x"] - got[1]["x"], got[0]["y"] - got[1]["y"]) <= place.SPOT_M * 70 + 1
    near = [{"base": place.TORCHBUG, "x": hist[0] + 300, "y": hist[1]}]
    assert not place.torchbugs(cv, near, np.random.default_rng(5))


def test_flora_marks_living_hists_only():
    assert place.living_hist("ArgoniaTreeHist01") and place.living_hist("HistTrunk01")
    assert not place.living_hist("HistGland03Dead") and not place.living_hist("HistRoot04")


def test_torchbugs_never_take_a_cell_past_their_cap_and_tally_still_water():
    hist = (16 * place.SAMPLE, -24 * place.SAMPLE)
    for seed in range(200):
        for k in range(place.CRITTER_CAP + 1):
            have = [{"base": "Skyrim.esm:critterSpawnPond_Shallow", "x": 0, "y": 0}] * k
            tally = Counter()
            cv = real_cell("lake", 16, {"hist": [hist]})
            got = place.torchbugs(cv, have, np.random.default_rng(seed), tally)
            still = [g for g in got if g["why"] == "still" or g.get("spot_why") == "still"]
            assert len(still) <= place.TORCHBUG_CAP                  # still water's spots have a cap of their own
            assert len(got) - len(still) <= place.HIST_SWARM          # the one Hist's swarm, its own
            assert tally["still_km2"] > 0


def test_every_member_of_a_spot_stands_on_ground_its_spot_may_use():
    cv = real_cell("pond", 16, {})
    still = cv.water[:32, :32] & np.isin(cv.kind[:32, :32], place.STILL)
    allow = (cv.surface["water-fresh"][:32, :32] & still) | (cv.masks["any"][:32, :32] & place.grow(still, int(place.STILL_BAND_M * 70 / place.SAMPLE)))
    for seed in range(100):
        for g in place.torchbugs(cv, [], np.random.default_rng(seed)):
            ry, rx = int((cv.oy - g["y"]) / place.SAMPLE - cv.north), int((g["x"] - cv.ox) / place.SAMPLE - cv.i * 32)
            assert allow[ry, rx]
            assert (g["hab"] == "water-fresh") == bool(still[ry, rx])
