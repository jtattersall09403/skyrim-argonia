"""The opening teaches exactly one novice spell per school of magic its trade raises, from the one table.

Every stage of quest.main.mn01 compiles (tools.questform's results) to one teach_spell per school it raises, the
table's spell for that school, and no other spell; the player's base record keeps no starting spell.
"""
from pathlib import Path

import yaml

from tools.questform.compile import Compiler

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "newworld/story/data/opening-school-spells.yaml"
RECORD = ROOT / "newworld/story/quests/main/mn01.yaml"
PLAYER = ROOT / "plugin/Argonia/Npcs/Player - 000007_Skyrim.esm.yaml"
SCHOOLS = {"Destruction", "Conjuration", "Alteration", "Illusion", "Restoration"}


def _table():
    rows = yaml.safe_load(TABLE.read_text())
    assert {r["school"] for r in rows} == SCHOOLS and len(rows) == 5
    for r in rows:
        assert r["spell"].endswith((":Skyrim.esm", ":Argonia.esp")) and r["name"] and len(r["reason"]) > 40
    return {r["school"]: r for r in rows}


def _compile(acts):
    c = Compiler.__new__(Compiler)
    c.qid, c.refused, c.used_refs, c.spell_names, c.perk_names, c.rows = "quest.main.mn01", [], {}, {}, {}, {}
    return c.results(acts, "test"), c.spell_names


def test_one_novice_spell_per_chosen_school():
    table = _table()
    rec = yaml.safe_load(RECORD.read_text())
    taught_any = 0
    # each trade's stage, and each own pick's topic (its grants), raise skills and teach their schools' spells
    for st in rec["stages"] + [{"id": t["id"], "onEnter": t["grants"]} for t in rec["topics"] if t.get("grants")]:
        acts = [a for a in st.get("onEnter") or [] if isinstance(a, dict)]
        schools = {a["raiseSkill"][0] for a in acts if "raiseSkill" in a} & SCHOOLS
        form, names = _compile(acts)
        spells = sorted(r["spell"] for r in form if r["do"] == "teach_spell")
        want = sorted(table[s]["spell"] for s in schools)
        assert spells == want, f"stage {st['id']} raises {sorted(schools)}: teaches {spells}, the table gives {want}"
        assert all(names[table[s]["spell"]] == table[s]["name"] for s in schools)
        assert not any(r["do"] == "forget_spell" for r in form)
        taught_any += len(spells)
    # battlemage 3, healer 3, nightblade 2, the five own picks 5
    assert taught_any == 13


def test_no_starting_spell_on_the_player():
    text = PLAYER.read_text()
    for k in ("012FCD:Skyrim.esm", "012FCC:Skyrim.esm"):  # Skyrim's starting Flames and Healing
        assert k not in text
        assert k in (ROOT / "tools/ArgoniaPlugin/Combat.cs").read_text()
