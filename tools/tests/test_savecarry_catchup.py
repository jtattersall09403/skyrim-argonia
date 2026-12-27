"""ArgoniaCatchUp (skse/ArgoniaCatchUp, tools/savecarry/catchup.py): the values a load of a running save is brought up
to, and what must stay true of our scripts for that to be right."""
import json
import re
from pathlib import Path

from tools.savecarry import catchup

REPO = Path(__file__).resolve().parents[2]
CODE = {p: re.sub(r";[^\n]*", "", re.sub(r";/.*?/;|\{.*?\}", "", p.read_text(encoding="utf-8"), flags=re.S))
        for p in REPO.glob("papyrus/*.psc") if catchup.SCRIPT.search(p.stem)}
PROP = re.compile(r"^\s*[\w\[\]]+\s+Property\s+(\w+).*\bAuto\b", re.I | re.M)


def test_no_script_of_ours_changes_a_property_in_play():
    """A property is what the plugin says, always: a load sets it back to that. What a script changes in play is a
    variable of its own, a global or a stage."""
    props = {n.lower() for t in CODE.values() for n in PROP.findall(t)}
    assert len(props) > 30
    bad = [f"{p.name}: {m.group(0).strip()}" for p, t in CODE.items()
           for m in re.finditer(r"^[ \t]*(?:\w+(?:\([^)\n]*\))?\.)*(\w+)(?:\[[^\]\n]*\])?[ \t]*[-+*/%]?=(?!=).*$", t, re.M)
           if m.group(1).lower() in props and (m.group(1).lower() in {n.lower() for n in PROP.findall(t)}
                                               or "." in m.group(0).split("=")[0])]
    assert not bad, bad


def test_a_row_holds_each_kind_of_value_and_an_empty_array_is_no_row():
    f = ("ArgoniaQuests.esp", 0x8001A0)
    row = lambda v, alias=-1: catchup.line(f, alias, "ARG_X", "P", v)
    assert row([10, 20]) == "v\tArgoniaQuests.esp|8001A0|-1\tARG_X\tP\tI\t10\t20"
    assert row(True, 5) == "v\tArgoniaQuests.esp|8001A0|5\tARG_X\tP\tb\t1"
    assert row("a\tb\\c\nd").endswith("\ts\ta\\tb\\\\c\\nd")
    assert row([None, (("Skyrim.esm", 0x14), -1)]).endswith("\tO\t-\tSkyrim.esm|000014|-1")
    assert row(None).endswith("\to\t-") and row([]) is None


def test_an_old_value_of_a_save_is_found_and_the_same_one_is_not(monkeypatch):
    form = ("ArgoniaQuests.esp", 0x800)
    monkeypatch.setattr(catchup, "rows", lambda _f: iter([(form, 5, "ARG_X", "Labels", ["Gideon"]), (form, 5, "ARG_X", "On", 1),
                                                          (form, 5, "ARG_X", "Who", None), (form, 5, "ARG_X", "New", 2)]))
    held = {"form": 1, "script": "arg_x", "alias": 5, "vars": {"::Labels_var": ["gideon"], "::On_var": 3, "::Who_var": []}}
    monkeypatch.setattr(catchup.papyrus, "read", lambda _s: [held, {**held, "alias": 6}])

    class Save:
        def name(self, _f):
            return form
    assert catchup.stale(Save(), []) == [(form, 5, "arg_x", "On", 3, 1)]


def test_the_moves_name_records_that_stand():
    doc = json.loads(catchup.MOVES.read_text(encoding="utf-8"))["moves"]
    quests = json.loads((REPO / "newworld/story/quests/formids.json").read_text())["ids"]
    ids = {int(v, 16) for kind in quests.values() for v in kind.values()}
    cells = {v for f in REPO.glob("newworld/places/*/formids*.json") for k, v in json.loads(f.read_text()).items()
             if k.startswith("space:")}
    for m in doc:
        assert all(m[k] for k in ("ref", "from_cell", "quest", "before_stage", "why")), m
        for k in ("ref", "quest"):
            pl, i = m[k].split("|")
            assert pl != "ArgoniaQuests.esp" or int(i, 16) in ids, m[k]
        # a place's ledger holds its ids in decimal; a move is written in hexadecimal, and its cell is a cell of a place
        pl, i = m["from_cell"].split("|")
        assert pl != "ArgoniaNWPlaces.esp" or int(i, 16) in cells, m["from_cell"]
    assert all(ln.count("\t") == 4 for ln in catchup.moves(doc))


def test_a_move_whose_cell_is_no_cell_of_the_plugins_is_refused(monkeypatch):
    """The cell is written in hexadecimal, as the plugin's records are; a decimal id is another record or none."""
    made = {"P.esp": {0x13470: ("CELL", "ANP_Room"), 0x1A4: ("ACHR", "Who")}, "Q.esp": {0x1A0: ("QUST", "ARG_Q")}}
    monkeypatch.setattr(catchup.espids, "records", lambda f: made[f.name])
    files = [Path("P.esp"), Path("Q.esp")]
    move = {"ref": "P.esp|1A4", "from_cell": "P.esp|013470", "quest": "Q.esp|1A0"}
    assert catchup.unmade([move], files) == []
    assert catchup.unmade([{**move, "from_cell": "P.esp|078960"}], files) == ["from_cell P.esp|078960 is no record of the plugins, not a CELL"]
    assert len(catchup.unmade([{**move, "from_cell": "P.esp|1A4", "quest": "R.esp|1"}], files)) == 2


def test_the_update_sends_the_values_and_the_game_reads_them_where_they_are_laid():
    sh, ps = (REPO / "infra/gpu-box/places_deploy.sh").read_text(), (REPO / "infra/gpu-box/stack.ps1").read_text()
    cpp = (REPO / "skse/ArgoniaCatchUp/src/main.cpp").read_text()
    assert 'tools.savecarry.catchup --files "$seal" "$esm"' in sh and "C:/argonia/ours/newworld/ArgoniaCatchUp.txt" in sh
    assert ps.count(r"$Root\ours\newworld\ArgoniaCatchUp.txt") == 3 and r"$Data\SKSE\Plugins\ArgoniaCatchUp.txt" in ps
    assert '"Data/SKSE/Plugins/ArgoniaCatchUp.txt"' in cpp


def test_a_person_is_sent_home_by_the_engine_and_not_by_commonlibs_shortcut():
    """CommonLib's MoveToEditorLocation puts a person of a room into the world its place's map marker stands in, at the
    room's own point (Keel-Raa, #131): no plugin of ours calls it."""
    code = {p: re.sub(r"//[^\n]*", "", p.read_text(encoding="utf-8")) for p in REPO.glob("skse/*/src/*.cpp")}
    assert len(code) > 5
    assert not [p.name for p, t in code.items() if "MoveToEditorLocation(" in t]
