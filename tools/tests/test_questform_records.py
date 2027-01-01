"""The quest form compiled from the built quests' records (tools/questform): each rule of compiling that the
walk 6 lanes found broken, proved on the records that broke it, and the rules over a set of forms."""

import pytest

from tools.argonia_world import db
from tools.questform import compile as qc
from tools.questform import rules

BUILT = ["quest.bc.bc01", "quest.bc.bc02", "quest.bc.bc03", "quest.local.lq25", "quest.local.lq30"]
DIVES = "npc.pirate-freeholds.opening-work-camp.n1-2"


@pytest.fixture(scope="module")
def world():
    return db.load()


@pytest.fixture(scope="module")
def forms(world):
    out = {}
    for q in BUILT:
        form, refused = qc.compile_quest(world, q)
        assert refused == [], (q, refused)
        out[q] = form
    return out


def lines_of(form, topic, stage=None):
    return [ln for ln in form["lines"] if ln["id"].startswith(topic + "@")
            and (stage is None or ln["first_stage"] <= stage <= ln["last_stage"])]


def ref(form, rid):
    return next(r for r in form["refs"] if r["id"] == rid)


# -- the built quests fit, alone and as a set ---------------------------------------------------------------------------
def test_the_built_compile_and_pass_with_each_other_and_as_a_set(forms):
    for q, f in forms.items():
        assert rules.check(f, list(forms.values())) == [], q
    assert rules.check_set(list(forms.values())) == []


# -- 9. an ending may change nothing in the world -------------------------------------------------------------------
def test_an_ending_with_no_world_imports():
    from tools.argonia_world.quest_record import export, import_record
    w = db.load()
    q = export(w, "quest.local.lq25")
    q["endings"][-1].pop("world", None)
    assert import_record(w, q) == [] and w.errors() == []


# -- 9. a death that would come late closes with the step it replaces ----------------------------------------------
def trigger(form, tid):
    return next(t for t in form["triggers"] if t["id"] == tid)


# -- a person must live until a stage --------------------------------------------------------------------------------
def _mn03(world, edit=None):
    """MN03's record (its YAML view; its places are not in the database yet): Heem-Jasa's death fails the quest at
    stages 10 to 50 and moves it to 92 from 60."""
    import yaml
    from pathlib import Path
    rec = yaml.safe_load(Path("newworld/story/quests/main/mn03.yaml").read_text(encoding="utf-8"))
    if edit:
        edit({s["id"]: s for s in rec["stages"]})
    real = qc.export
    qc.export = lambda w, q: rec
    try:
        c = qc.Compiler(world, rec["id"])
        try:
            c.compile()
        except Exception:                # the unplaced record may stop the compile after the stage pass
            pass
    finally:
        qc.export = real
    return c


HEEM = "npc.mn.heem-jasa"


def test_a_death_fails_the_quest_until_a_stage_and_moves_it_on_after(world):
    c = _mn03(world)
    assert not [r for r in c.refused if r[0] == "death both ways"]
    assert max(c.must_live_at[HEEM]) == 50 and c.death_moves[HEEM] == {60}
    row = next(m for m in c.windows([{"number": n, "shown": True, "ending": "none"} for n in (10, 20, 30, 40, 50, 60, 70)],
                                    {"stage": 10}, "main") if m["ref"] == HEEM)
    assert row["to"] == 50 and row["fail_stage"] == 96 and row["main_message"]


def _moves_at(n):
    def edit(stages):
        stages[n].setdefault("failForward", []).append({"to": 92, "when": {"not": {"npcAlive": HEEM}}})
    return edit


def test_a_death_that_fails_and_moves_the_quest_at_one_stage_is_refused(world):
    c = _mn03(world, _moves_at(30))
    assert any(r[0] == "death both ways" and HEEM in r[1] for r in c.refused)


def test_the_boundary_the_last_failing_stage_cannot_also_move(world):
    assert any(r[0] == "death both ways" for r in _mn03(world, _moves_at(50)).refused)
    def edit_after(stages):                 # the watch's last stage is 40; 50 and 60 move it on
        stages[50]["failForward"] = [f for f in stages[50]["failForward"] if f["to"] != 96]
        _moves_at(50)(stages)
    c = _mn03(world, edit_after)
    assert not [r for r in c.refused if r[0] == "death both ways"] and max(c.must_live_at[HEEM]) == 40


# -- a person's weapons stand alone: the template's kit kept, the weapons carried beside it ---------------------------
def test_weapons_without_an_outfit_keep_the_templates_kit(world):
    form, refused = qc.compile_quest(world, "quest.main.mn03")
    assert refused == []
    axe = ref(form, "npc.mn03.sap-taker-1")
    assert axe["weapons"] == ["020827:ArgoniaNewWorld.esm"] and "outfit" not in axe
    assert "weapons" not in ref(form, "npc.mn03.sap-taker-3")


# -- a held person (a captive) stays on her spot, as Skyrim's caged captives do ------------------------------------------
def test_a_held_person_is_built_held_and_is_a_shape_of_its_own(world):
    from tools.questform import proven
    form, refused = qc.compile_quest(world, "quest.main.mn04")
    assert refused == []
    assert ref(form, "npc.mn.sesk").get("held") is True
    assert "held" not in ref(form, "npc.mn04.jeeta-sakka")
    assert "ref.held" in proven.form_shapes(form)


# -- whoever has taken the player on greets them as a friend after: regard +1 at that ending ---------------------------
@pytest.mark.parametrize("q,stage,who", [("quest.main.mn02", 90, "npc.mn.vosh-leera"),
                                         ("quest.main.mn03", 90, "npc.mn.heem-jasa"),
                                         ("quest.main.mn05", 90, "npc.mn.nesh-deeka")])
def test_who_took_the_player_on_greets_a_friend(world, q, stage, who):
    form, refused = qc.compile_quest(world, q)
    assert refused == []
    st = next(s for s in form["stages"] if s["number"] == stage)
    assert any(r.get("do") == "change_regard" and r.get("ref") == who for r in st.get("results") or [])


def test_an_objective_stays_open_on_a_step_below_its_completion():
    # MN05: paying Keel-Raa (stage 26) left "Get Keel-Raa's jar" marked done before the jar was taken; its record says
    # it is done at stage 30, a stage it goes to, so it stays open at 26 and closes at 30, from 20 or from 26
    c = qc.Compiler.__new__(qc.Compiler)
    c.qid = "quest.main.x"
    c.stage_of = {20: {"successors": [{"to": 26}, {"to": 30}], "failForward": [{"to": 95}]},
                  26: {"successors": [{"to": 30}], "failForward": [{"to": 95}]}, 30: {}, 95: {"ending": "failed"}}
    jar = {"completeWhen": {"questStage": ["quest.main.x", "≥", 30]}}
    assert c.closes_at(jar, [26, 30]) == [30]
    # a record whose stated stage is not a next stage of its own keeps the rule: leaving the stage completes it
    assert c.closes_at({"completeWhen": {"questStage": ["quest.main.x", "≥", 90]}}, [26, 30]) == [26, 30]
    assert c.closes_at({}, [26]) == [26]


def test_a_captive_given_freed_is_refused(world):
    # tribal-camp F020: a freed captive walked out of her cage; she leaves behind a fade as her last line ends instead,
    # and the compiler refuses `freed` with how to write it
    import yaml
    from pathlib import Path
    rec = yaml.safe_load(Path("newworld/story/quests/main/mn04.yaml").read_text(encoding="utf-8"))
    sesk = next(p for p in rec["placements"] if p.get("ref") == "npc.mn.sesk")
    sesk["freed"] = {"stage": 30, "to": "npc.mn.sesk"}
    real = qc.export
    qc.export = lambda w, q: rec
    try:
        c = qc.Compiler(world, rec["id"], rec)
        try:
            c.compile()
        except Exception:                # the refusal may stop the compile after the placement pass
            pass
    finally:
        qc.export = real
    assert any(term == "placement" and "freed is retired" in hint and "fadeToBlack" in hint for term, _, hint in c.refused)


# -- a fight promised when the player is caught taking a thing is built: its owner's band answers a seen theft ---------
def test_a_promised_caught_fight_is_built_by_a_band_and_refused_without_one(world):
    # no record of ours promises one today, so MN04's Sesk is given a flask that somebody may be caught taking
    import copy

    from tools.argonia_world import quest_record
    rec = quest_record.load_yaml(quest_record.view_path("quest.main.mn04"))
    owner = next(p for p in rec["placements"] if p["ref"] == "npc.mn04.sesk-landing")
    rec.setdefault("shapeData", {})["goesWrong"] = "Seen taking the flask, the player has a fight with Sesk."
    rec["placements"].append({"ref": "thing.mn04.flask", "kind": "thing", "formKey": "034C5E:Skyrim.esm", "owner": "npc.mn04.sesk-landing",
                              "anchor": copy.deepcopy(owner["anchor"])})

    def compiled(band):
        got = copy.deepcopy(rec)
        if band:
            next(p for p in got["placements"] if p["ref"] == "npc.mn04.sesk-landing")["band"] = "faction.mn04.flask-band"
        c = qc.Compiler(world, got["id"], got)
        return c.compile(), [(t, w) for t, w, _ in c.refused ]
    form, caught = compiled(band=True)
    # the band keeps its own law, as Skyrim's caravans (CrimeFactionKhajiitCaravans): a seen theft sets it on the thief
    assert caught == [] and ref(form, "npc.mn04.sesk-landing")["crime_faction"] == "faction.mn04.flask-band"
    assert compiled(band=False)[1] == [("caught", "placement thing.mn04.flask")]


def test_a_new_container_carries_its_contents(world):
    # MN15's Kings' Hoard (ask:mn15-blocks): the record's contents reach the form, so the hoard is not built empty
    from tools.argonia_world import quest_record
    rec = quest_record.load_yaml(quest_record.view_path("quest.main.mn15"))
    c = qc.Compiler(world, rec["id"], rec)
    c.compile()
    hoard = next(r for r in c.refs() if r["id"] == "thing.mn15.hoard")
    assert {"item": "00000F:Skyrim.esm", "count": 1500} in hoard["contents"]
