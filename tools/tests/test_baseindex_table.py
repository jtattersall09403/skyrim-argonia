"""A machine without the game looks records up in the kept table (tools/cloud_data/ids.jsonl): a key in it is judged,
one that is not is said and never failed, and a machine that has the game never opens it."""
import json
from pathlib import Path

import pytest

from tools.questform import __main__ as qf
from tools.questform import baseindex
from tools.questform.provingground import loadorder

SALT = {"key": "034CDF:Skyrim.esm", "sig": "INGR", "edid": "SaltPile", "name": "Salt Pile"}
WATCH = {"key": "000ABC:ArgoniaNWPlaces.esp", "sig": "FACT", "edid": "ARG_Watch", "name": None}


@pytest.fixture
def clone(monkeypatch, tmp_path):
    """No game, and a table of two records."""
    f = tmp_path / "ids.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in (SALT, WATCH)))
    monkeypatch.setenv("ARGONIA_GAME_ROOT", str(tmp_path / "no-game"))
    monkeypatch.setattr(loadorder, "order", _no_order)
    monkeypatch.setattr(baseindex, "KEPT", f)
    monkeypatch.setattr(baseindex, "_KEPT", {})
    return f


def _no_order(world, places):
    raise SystemExit("Magic.esp not in the game's folder")


def _form(**kw):
    return {"refs": [], "names": {}, "at": "ArgoniaNewWorld.esm", **kw}


def test_a_key_in_the_table_is_judged(clone):
    idx = baseindex.new_world()
    wrong_name = baseindex.form_faults(_form(names={SALT["key"]: "Sea Salt"}), idx)
    wrong_kind = baseindex.form_faults(_form(stages=[{"results": [{"spell": SALT["key"]}]}]), idx)
    assert "the game names it 'Salt Pile'" in wrong_name[0] and "is a INGR, not one of ['SPEL']" in wrong_kind[0]
    assert baseindex.form_faults(_form(names={SALT["key"]: "Salt Pile"}), idx) == []
    assert idx.left == {}


def test_a_key_the_table_lacks_is_said_and_is_no_fault(clone):
    idx = baseindex.new_world()
    form = _form(names={"0F8E9C:Skyrim.esm": "Bowl"},
                 stages=[{"results": [{"item": "0F8E9C:Skyrim.esm"}, {"faction": "000DEF:ArgoniaNWPlaces.esp"},
                                      {"faction": WATCH["key"]}, {"item": "thing.mn01.pouch"},
                                      {"item": "Skyrim.esm:027FE8"}]}])
    assert baseindex.form_faults(form, idx) == []
    assert idx.rows() == [
        "a stage's results: 000DEF:ArgoniaNWPlaces.esp is not in the kept table: judged on the build machine",
        "names: 0F8E9C:Skyrim.esm is not in the kept table: judged on the build machine",
        "a stage's results: Skyrim.esm:027FE8 is not in the kept table: judged on the build machine"]


def test_a_key_any_step_looks_up_and_does_not_find_is_said(clone):
    idx = baseindex.new_world()
    assert idx.get("0F8E9C:Skyrim.esm") is None and idx.get("quest.main.mn01") is None
    assert list(idx.left) == ["0F8E9C:Skyrim.esm"]
    assert baseindex.new_world() is idx          # one run, one count


def test_the_check_ends_on_the_count_and_passes(clone, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(qf.rules, "check", lambda form, others=None: [])
    f = tmp_path / "form.json"
    f.write_text(json.dumps(_form(names={"0F8E9C:Skyrim.esm": "Bowl"})))
    assert qf.main(["check", str(f)]) == 0
    got = capsys.readouterr()
    assert got.out.splitlines()[-1] == "questform: 1 record keys not in the kept table, left to the build machine"
    assert got.err.count(str(clone)) == 1 and len(got.err.splitlines()) == 1


def _game(monkeypatch, tmp_path):
    (tmp_path / "game/Data").mkdir(parents=True)
    (tmp_path / "game/Data/Skyrim.esm").write_bytes(b"")
    monkeypatch.setenv("ARGONIA_GAME_ROOT", str(tmp_path / "game"))
    monkeypatch.setattr(baseindex, "kept", lambda: pytest.fail("the kept table was opened"))


def test_with_a_load_order_the_table_is_never_opened(clone, monkeypatch, tmp_path, capsys):
    _game(monkeypatch, tmp_path)
    monkeypatch.setattr(loadorder, "order", lambda world, places: [Path("a.esm")])
    monkeypatch.setattr(baseindex, "load", lambda paths: {"000001:a.esm": {"sig": "MISC", "edid": "A", "name": "A"}})
    idx = baseindex.new_world()
    assert baseindex.form_faults(_form(names={"0F8E9C:Skyrim.esm": "Bowl"}), idx) == [
        "names: 0F8E9C:Skyrim.esm is in no plugin of the load order"]
    qf.say_left()
    assert capsys.readouterr() == ("", "")


def test_a_load_order_that_cannot_be_read_stops_and_is_not_answered_from_the_table(clone, monkeypatch, tmp_path):
    _game(monkeypatch, tmp_path)
    with pytest.raises(SystemExit, match="Magic.esp"):
        baseindex.new_world()


def test_with_neither_the_command_stops_and_says_which_file(clone):
    clone.unlink()
    with pytest.raises(SystemExit, match="Skyrim.esm and no .*ids.jsonl"):
        qf.base_keys(_form())
    with pytest.raises(SystemExit, match="ids.jsonl"):
        qf.gate(None)


def test_the_table_in_the_tree_is_whole():
    rows = [json.loads(ln) for ln in (Path(baseindex.__file__).parents[1] / "cloud_data/ids.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len({r["key"] for r in rows}) == len(rows) > 2000
    assert all(set(r) == {"key", "sig", "edid", "name"} and r["sig"] in baseindex.BASE_SIGS for r in rows)


def test_the_look_up_and_the_proven_check_say_a_key_the_table_lacks(clone, monkeypatch, capsys):
    baseindex.main(["0F8E9C:Skyrim.esm", SALT["key"]])
    first, second = capsys.readouterr().out.splitlines()
    assert first == "0F8E9C:Skyrim.esm is not in the kept table: judged on the build machine" and "SaltPile" in second
    from tools.questform import proven
    monkeypatch.setattr(proven, "main", lambda argv: baseindex.new_world().get("0F8E9C:Skyrim.esm") and 1 or 0)
    assert qf.main(["proven"]) == 0
    assert capsys.readouterr().out.splitlines()[-1].startswith("questform: 1 record keys not in the kept table")
