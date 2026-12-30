"""The danger bands have one specification (newworld/sources/danger/bands.json) and every copy agrees with it."""

from tools.newworld import bands as B
from tools.newworld.ecology import toughness as T

BASE = T.load()


def test_every_copy_and_page_agrees_with_the_specification():
    assert B.faults() == []


def test_no_reader_types_a_band_number_again():
    from tools.newworld.ecology import bodies
    assert B.per("creatures", "damage") == T.BAND_DAMAGE and B.per("creatures", "longest_m") == bodies.LONGEST


def test_the_player_grows_band_by_band_and_only_d1s_is_near_a_new_character():
    ps = [B.player(b) for b in B.IDS[1:]]
    assert all(lo[k] < hi[k] for lo, hi in zip(ps, ps[1:]) for k in ("level", "health", "stamina"))
    assert ps[0]["health"] < 125 and ps[1]["health"] > 140 and ps[-1]["health"] > 250


def test_each_band_has_three_builds_and_no_trap_takes_a_whole_mage():
    for b in B.IDS[1:]:
        war, arc, mage = (B.player(b, w) for w in ("health-first", "stamina-first", "mage"))
        assert war["health"] > arc["health"] > mage["health"] and arc["stamina"] > war["stamina"] > mage["stamina"]
        assert B.player(b) == arc and arc["health"] * B.band(b)["dungeon"]["trap_share"] < mage["health"]
        assert B.climb_m(war["stamina"]) >= B.must_climb_m(b)
        assert 0 < B.help_needed(b) <= 100      # one potion or spell, never none: the mage has to bring something


def test_dungeon_dangers_rise_with_the_band_and_d5_kills_a_new_character_at_once():
    for k in ("ordinary", "heavy"):
        n = [B.band(b)["dungeon"]["hits_to_kill"][k] for b in B.IDS[1:]]
        assert n == sorted(n, reverse=True) and n[-1] >= 2
        assert B.blow("D5", k)[1] * (1 - B.player("D1")["armour_takes_off"]) >= 100
    t = [B.band(b)["dungeon"]["trap_share"] for b in B.IDS[1:]]
    assert t == sorted(t) and t[-1] < 1 and t[-1] * B.player("D5")["health"] >= 100


def test_creatures_are_judged_against_their_bands_own_player(monkeypatch):
    faults, doc = T.check({}, {}, BASE, {})
    assert faults == [] and doc["blows_to_kill_the_bands_player"]["D5"] == {"predator": 5, "giant": 3}
    weak = {**BASE, "blow_by_size": {**BASE["blow_by_size"], "predator": 20}}
    assert any("lives through it" in f for f in T.check({}, {}, weak, {})[0])
    assert any("in 10 blows" in f or "blows, not" in f for f in T.check({}, {}, weak, {})[0])
