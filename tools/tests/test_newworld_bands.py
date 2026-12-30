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


def test_a_one_way_wall_is_past_every_build_and_every_climb_that_must_be_made():
    for b in B.IDS[1:]:
        assert all(B.climb_m(B.player(b, w)["stamina"]) < B.one_way_m(b) for w in B.builds())
        assert B.must_climb_m(b) < B.one_way_m(b)
        need = [B.climb_needs(b, w, B.one_way_m(b)) for w in ("stamina-first", "health-first", "mage")]
        assert 0 < need[0] < need[1] < need[2]
    assert [B.one_way_m(b) for b in B.IDS[1:]] == sorted(B.one_way_m(b) for b in B.IDS[1:])


def test_the_players_blows_and_the_enemies_health_rise_with_the_band():
    for w in B.builds():
        n = [B.worth(b, w) for b in B.IDS[1:]]
        assert n == sorted(n) and all(B.worth(b, w, "heavy") >= 2 * B.worth(b, w) - 1 for b in B.IDS[1:])
    for k in B.spec()["fight"]["kinds"]:
        n = [B.enemy_health(b, k) for b in B.IDS[1:]]
        assert all(lo < hi for lo, hi in zip(n, n[1:]))


def test_ordinary_enemies_fall_in_a_few_blows_and_a_major_boss_is_the_longest_fight():
    f = B.spec()["fight"]
    assert f["stages"] >= 2
    for b in B.IDS[1:]:
        h = {k: B.enemy_health(b, k) for k in f["kinds"]}
        assert h["ordinary"] < h["strong"] < h["major_stage"] < h["lesser_boss"] < h["major_stage"] * f["stages"]
        for w in B.builds():
            assert 1 < B.blows_to_kill(b, "ordinary", w) <= 8 and B.fight_seconds(b, "ordinary", w) <= 30
            assert B.fight_seconds(b, "major_stage", w) * f["stages"] >= 150


def test_the_paper_game_is_given_what_a_blow_is_worth():
    p = B.play()
    assert p["worth"] == {b: {w: B.worth(b, w) for w in B.builds()} for b in B.IDS[1:]}
