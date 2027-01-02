"""The travel menu (tools/newworld/travel_menu.py): the committed pages hold the menu's rules, and a bad page is named."""
import json

from tools.newworld import travel_menu as T


def test_committed_menu_holds_its_rules():
    doc = json.loads(T.MENU.read_text())
    assert T.faults(doc) == []
    assert "spots" in doc["pages"]  # the reserved page for walk-check spots


def test_faults_are_named():
    doc = {"root": "a", "pages": {"a": {"title": "A", "buttons": [{"label": f"b{i}", "cell": "X"} for i in range(11)]},
                                  "b": {"title": "B", "buttons": [{"label": "x", "page": "nope"}]}}}
    bad = "\n".join(T.faults(doc))
    assert "11 buttons" in bad and "page nope does not exist" in bad and "b: not reachable" in bad
    assert T.faults({"root": "a", "pages": {"a": {"title": "A", "buttons": [{"label": "x", "cell": "C"}]}}}, {"D"})


def test_every_walk_spot_is_a_menu_button_and_the_start_ids_agree():
    from tools.newworld import teleports as tp
    doc = json.loads(T.MENU.read_text())
    cells = {b["cell"] for p in doc["pages"].values() for b in p["buttons"] if "cell" in b}
    assert {s["name"] for s in tp.SPOTS if not s.get("now")} <= cells
    assert {tp.coc_name(s["now"]) for s in tp.SPOTS if s.get("now")} <= cells      # a place built in the spot's cell has its button
    from tools.newworld import idspace
    cs = (T.REPO / "tools/ArgoniaPlugin/NewWorldTravel.cs").read_text()
    psc = (T.REPO / "papyrus/ARG_QF_MQ101.psc").read_text()
    assert idspace.SPAN["travel-give"][0] == 0x090000 and "GiveId = 0x090000" in cs and "NWGiveId = 0x90000" in psc


def test_a_row_wider_than_the_screen_and_a_page_without_back_are_named():
    wide = [{"label": "x" * 24, "cell": "C"} for _ in range(5)]
    doc = {"root": "a", "pages": {"a": {"title": "A", "buttons": [{"label": "B", "page": "b"}]},
                                  "b": {"title": "B", "buttons": wide}}}
    bad = "\n".join(T.faults(doc))
    assert "characters wide" in bad and "b: no Back button" in bad and "share a label" in bad


def test_pager_fits_every_item_and_each_page_but_the_last_has_more():
    items = [{"label": f"Place number {i}", "cell": f"C{i}"} for i in range(30)]
    pages = T._chunks("p", "Places", items, "root")
    doc = {"root": "root", "pages": {"root": {"title": "R", "buttons": [{"label": "Places", "page": "p"}]}, **pages}}
    assert T.faults(doc) == []
    got = [b["cell"] for p in pages.values() for b in p["buttons"] if "cell" in b]
    assert sorted(got) == sorted(i["cell"] for i in items)
    assert all(any(b["label"] == T.MORE for b in p["buttons"]) for k, p in pages.items() if k != f"p-{len(pages)}")


def test_every_place_button_names_a_current_place_teleport():
    """A button names the teleport cell of a place as the place is named today: a renamed place's old cell is in no
    built file, and the power then does nothing (Aphon Belvedere, now Bramman's Watch, owner #118)."""
    from tools.newworld import teleports as tp
    rows = [json.loads(x) for x in (T.DB / "place.jsonl").read_text().splitlines() if x.strip()]
    known = {tp.coc_name(p["name"]) for p in rows} | {s["name"] for s in tp.SPOTS + tp.WALK + tp.CREATURES}
    known |= {tp.START_CELL, T.PROVING_GROUND}
    doc = json.loads(T.MENU.read_text())
    stale = sorted({b["cell"] for p in doc["pages"].values() for b in p["buttons"] if "cell" in b} - known)
    assert stale == []


def test_the_unlock_test_power_is_given_beside_travel():
    """Argonia Unlock (owner #118 item 7): a test power given with Argonia Travel, unlocking what the crosshair is on."""
    cs = (T.REPO / "tools/ArgoniaPlugin/NewWorldTravel.cs").read_text()
    give = (T.REPO / "papyrus/ANW_TravelGive.psc").read_text()
    eff = (T.REPO / "papyrus/ANW_UnlockEffect.psc").read_text()
    assert '"ANW_Unlock"' in cs and '"ANW_UnlockEffect"' in cs and 'Name = "Unlock"' in cs
    assert "Spell Property Unlock Auto" in give and give.count("AddSpell(Unlock") == 2
    assert "GetCurrentCrosshairRef()" in eff and "Lock(False)" in eff


def test_the_map_stage_regenerates_and_checks_the_pages():
    from tools.newworld import worldfile as rebuild
    st = next(s for s in rebuild.STAGES if s.name == "map")
    assert any("tools.newworld.travel_menu" in c and "generate" in c for c in st.cmds)
    assert any("tools.newworld.travel_menu" in c and "check" in c for c in st.checks)
    assert "src:newworld/sources/travel/menu.json" in st.writes


def test_every_precision_body_type_has_a_creature_button():
    """The travel power's "Creatures (Precision)" page (owner, #132 item 1): one button per body type our Precision
    toml covers, each to the named cell where its creatures stand."""
    from tools.newworld import teleports as tp
    doc = json.loads(T.MENU.read_text())
    assert any(b.get("page") == "creatures" for b in doc["pages"]["root"]["buttons"])
    cells = {b["cell"] for k, p in doc["pages"].items() if k.startswith("creatures") for b in p["buttons"] if "cell" in b}
    blocks = json.loads((T.REPO / "newworld/sources/precision/blocks.json").read_text())["blocks"]
    assert cells == {c["name"] for c in tp.CREATURES} and len(cells) == len(blocks)
