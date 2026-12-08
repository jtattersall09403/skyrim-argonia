"""Who the game shows by a generic name: everyone is named, but for the owner's short list (guards, shown by the
place's guard name, "<Place> Guard" as Skyrim's "Whiterun Guard", or the watch's own name); a guard who leads the watch
and anyone a quest names keep their names; the identity row keeps its name for our own use (owner, 2026-12-02 and
2026-12-07)."""
from tools.places import identities as I

PLACES = ("helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m13-m65", "outpost-m6-m66", "tribal-camp-m2-m68")


def test_only_guards_are_shown_by_a_generic_name():
    guards = 0
    for p in PLACES:
        for r in I.read(p).values():
            if not r.get("name"):
                continue
            shown = I.shown_name(p, r)
            if r.get("role") == "guard" and not (r.get("cast") or "leads" in (r.get("trade") or "")):
                guards += 1
                assert shown == I.guard_name(p) and shown != r["name"], (p, r["name"])
            else:
                assert shown == r["name"], (p, r["name"], shown)
    assert guards >= 15


def test_the_generic_list_is_guards_alone():
    import json
    rules = json.loads((I.ROOT / "newworld/sources/people/lookups.json").read_text())["generic_people"]["rules"]
    assert rules == [{"role": "guard", "name": "{guard}"}]


def test_a_towns_guard_is_its_places_guard_and_a_camps_is_who_they_are():
    """As Skyrim: "Whiterun Guard" in a hold's town, "Bandit" or "Forsworn" at a camp (owner, 2026-12-07)."""
    assert I.guard_name("helstrom") == "Helstrom Guard" and I.guard_name("jal-veesa") == "Jal-Veesa Guard"
    assert I.guard_name("tribal-camp-m2-m68") == "Unbound Guard" and I.guard_name("outpost-m6-m66") == "Weir-Watcher"


def test_every_small_place_with_guards_names_who_they_are():
    for p in PLACES:
        if any(r.get("role") == "guard" for r in I.read(p).values()):
            assert I.guard_name(p), f"{p}: a camp or outpost with guards needs its people source's guard_name"


def test_the_place_build_shows_the_generic_name():
    src = (I.ROOT / "tools/places/people.py").read_text()
    assert "identities.shown_name" in src and '"name": shown.get(who)' in src
