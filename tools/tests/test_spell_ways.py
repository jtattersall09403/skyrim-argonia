"""Every player spell has a way to the player, in Skyrim's shape (#128 item 53); no game files needed."""
from tools.newworld import spell_ways as sw


def tome(name, school, tier, mod=None, plugin="Skyrim.esm"):
    return {"spell": f"{plugin}:{name}", "tome": f"0001:{plugin}", "tome_edid": "T", "name": name, "aliases": [name],
            "tome_name": name, "school": school, "tier": tier, "plugin": plugin, "mod": mod}


MAGIC = {"mods": [], "tomes_found": {"velothi-ruin": "the planned Adept tomes", "rule": "x"}}
SELLER = {"place": "p", "seq": 1, "schools": {"Restoration": "Expert"}, "spells": ["Odd"], "why": "w"}


def dist(tomes):
    return sw.build({"tomes": tomes}, [], MAGIC, [SELLER])


def ways(d, name):
    return next(r for r in d["spells"] if r["name"] == name)["ways"]


def test_a_master_is_never_sold_and_a_spell_outside_every_sheet_is_found():
    d = dist([tome("Heal", "Restoration", "Expert"), tome("Big", "Restoration", "Master"),
              tome("Bolt", "Destruction", "Novice")])
    assert ways(d, "Heal") == [{"kind": "seller", "place": "p", "seq": 1}]
    assert [w["kind"] for w in ways(d, "Big")] == ["found"]
    assert [w["kind"] for w in ways(d, "Bolt")] == ["found"]


def test_a_named_spell_is_sold_beyond_the_schools():
    d = sw.build({"tomes": [tome("Odd", "Illusion", "Expert", mod="odin", plugin="Odin - Skyrim Magic Overhaul.esp")]}, [],
                 {"mods": [{"id": "odin", "lines": ["Odd"]}], "tomes_found": MAGIC["tomes_found"]}, [SELLER])
    assert ways(d, "Odd")[0]["kind"] == "seller"


def test_check_fails_a_spell_with_no_way_and_a_seller_spell_outside_the_set(monkeypatch):
    d = {"spells": [{"spell": "a", "name": "Lost", "school": "Illusion", "tier": "Novice", "tome": "1:x", "ways": []}],
         "unresolved": []}
    monkeypatch.setattr(sw, "GIVES", sw.REPO / "no-such-file")
    bad = sw.faults(d, [dict(SELLER, spells=["Ghost"])])
    assert any("Lost" in b and "no way" in b for b in bad) and any("Ghost" in b for b in bad)
    assert sw.faults({"spells": [], "unresolved": []}, [dict(SELLER, spells=[], schools={"Restoration": "Master"})])


def test_derive_gives_the_seller_its_tomes():
    d = dist([tome("Heal", "Restoration", "Expert"), tome("Bolt", "Destruction", "Novice")])
    got = sw.tomes_for("p", 1, d)
    assert [r["name"] for r in got] == ["Heal"]


def test_a_recost_gives_the_tier_in_game():
    magic = {"mods": [{"id": "magic-expanded", "lines": ["Mark, Recall"]}], "tomes_found": MAGIC["tomes_found"],
             "recost": {"mark_and_recall": {"spells": ["Mark", "Recall"], "mod": "magic-expanded", "tier": "Apprentice"},
                        "retiered": [{"spell": "Cure Poison", "was": "Adept", "to": "Apprentice"}]}}
    tomes = [tome(n, "Alteration" if n != "Cure Poison" else "Restoration", "Expert", mod="magic-expanded", plugin="Magic.esp")
             for n in ("Mark", "Recall", "Cure Poison")]
    magic["mods"][0]["lines"] = ["Mark, Recall, Cure Poison"]
    magic["recost"]["mark_and_recall"]["sold_by"] = ["q"]
    d = sw.build({"tomes": tomes}, [], magic, [dict(SELLER, schools={"Alteration": "Adept"}), dict(SELLER, place="q", schools={"Alteration": "Adept"})])
    assert [w["place"] for w in ways(d, "Mark")] == ["q"]
    assert {r["name"]: r["tier"] for r in d["spells"]} == {"Mark": "Apprentice", "Recall": "Apprentice", "Cure Poison": "Apprentice"}
