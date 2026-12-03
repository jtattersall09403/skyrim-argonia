"""Who the game shows by a generic name (owner #118 item 44): every guard as plain "Guard" (the
weirs' watchers "Weir-Watcher"), Ashgate Landing's reed-cutters "Reed-Cutter"; a leader of the watch, and anyone a quest
names, keep their names; the identity row keeps its name for our own use."""
from tools.places import identities as I


def test_guards_show_their_place_guard_name_unless_they_lead_or_a_quest_names_them():
    seen = 0
    for p in ("helstrom", "jal-veesa", "outpost-m11-m63", "outpost-m6-m66", "tribal-camp-m2-m68"):
        for r in I.read(p).values():
            if r.get("role") != "guard":
                continue
            seen += 1
            shown = I.shown_name(p, r)
            if r.get("cast") or "leads" in (r.get("trade") or ""):
                assert shown == r["name"], (p, r["name"])
            else:
                assert shown == I.guard_name(p) and shown != r["name"], (p, r["name"])
    assert seen >= 20
    assert I.guard_name("helstrom") == "Guard" and I.guard_name("tribal-camp-m2-m68") == "Guard" and I.guard_name("outpost-m6-m66") == "Weir-Watcher"


def test_ashgates_cutters_are_reed_cutters_and_its_named_people_keep_names():
    rows = I.read("outpost-m13-m65").values()
    shown = {r["name"]: I.shown_name("outpost-m13-m65", r) for r in rows}
    assert shown["Ah-ja"] == "Reed-Cutter" and shown["Hara-Jeel"] == "Hara-Jeel"     # a quest names Hara-Jeel
    assert shown["Dralin Uveran"] == "Dralin Uveran" and shown["Okeeh"] == "Okeeh"   # the gang-master and the cook


def test_the_place_build_shows_the_generic_name():
    from pathlib import Path
    src = (Path(I.ROOT) / "tools/places/people.py").read_text()
    assert "identities.shown_name" in src and '"name": shown.get(who)' in src
