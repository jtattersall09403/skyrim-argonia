"""A door the player opens (trigger.open): never only tried. The station form, its shape and the paper game."""
import json
from pathlib import Path

from tools.questform import proven, rules

REPO = Path(__file__).resolve().parents[2]
PG36 = json.loads((REPO / "tools/questform/provingground/forms/pg36.json").read_text())


def test_the_station_form_keeps_the_rules():
    assert [t for t in PG36["triggers"] if t["kind"] == "open"]
    assert [f for f in rules.check(PG36) if f[0] != "not-placed"] == []


def test_its_shape_is_an_open_door_and_runs_the_alias_script():
    assert any(s.startswith("trigger.open:door@") for s in proven.form_shapes(PG36))
    assert proven.family("trigger.open:door@outside") == "trigger.open"
    assert "papyrus/ARG_AliasEffects.psc" in proven.SCRIPTS["trigger.open"]


def test_a_locked_door_tried_moves_nothing_and_opened_moves_the_stage():
    from tools.playtest import game as G
    names = {r["id"]: r["id"] for r in PG36["refs"]} | {"00000A:Skyrim.esm": "Lockpick"}
    import copy
    form = copy.deepcopy(PG36)      # the station's spots wait on the proving ground's posts: stand it anywhere
    for i, r in enumerate(form["refs"]):
        r["at"] = {"cell": "000800:Example.esp", "interior": False, "x": 100.0 * i, "y": 0.0, "z": 0.0}
    g = G.Game([form], {"names": names}, state=None)
    g.begin()
    q = PG36["quest"]["id"]
    door = next(t["ref"] for t in PG36["triggers"] if t["kind"] == "open")
    g._set_stage(q, 10, None)
    g.s["items"].pop(G.LOCKPICK, None)
    g.use(door)
    assert g.stage(q) == 10
    g.s["locked"][door] = False
    g.use(door)
    assert g.stage(q) == 20


def test_a_must_live_window_opens_at_a_stage_every_way_passes():
    """A window's guard is "stage `from` done": a trade pick among several (31..36) is skipped by every other pick, so
    the window opens at the last stage all of them pass (20)."""
    from types import SimpleNamespace
    from tools.questform.compile import Compiler
    st = [{"id": 10, "successors": [{"to": 20}]}, {"id": 20, "successors": [{"to": n} for n in range(31, 37)]}]
    st += [{"id": n, "successors": [{"to": 40}]} for n in range(31, 37)] + [{"id": 40, "successors": []}]
    fake = SimpleNamespace(rec={"stages": st}, triggers=[])
    dom = Compiler._dominators(fake, {"stage": 10}, [31, 32, 33, 34, 35, 36, 40])
    assert max(c for c in dom if c <= 31) == 20
