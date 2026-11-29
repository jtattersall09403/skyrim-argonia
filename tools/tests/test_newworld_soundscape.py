"""The soundscape (docs/design/soundscape.md): every region layered by period from its ecology, every layer's source a
real bed or one of our pieces with its brief and licence, the spec's windows as Skyrim's hour conditions, the alarm calls'
records shaped as Bethesda's cloaks, and the ids inside their rows."""
import json
from pathlib import Path

from tools.newworld import idspace
from tools.newworld import soundscape as S

REPO = Path(__file__).resolve().parents[2]
DOC = json.loads(S.REGIONS_FILE.read_text())
BEDS = json.loads(S.BEDS_FILE.read_text())
PIECES = S.pieces()
CS = (REPO / "tools/ArgoniaPlugin/NewWorldAlarm.cs").read_text()


def test_every_region_is_layered_for_every_period():
    atm = json.loads(S.ATMOS.read_text())["regions"]
    assert set(DOC["regions"]) == set(atm) and len(atm) == 24
    for rid, reg in DOC["regions"].items():
        for period in S.ORDER:
            here = {l["layer"] for l in reg["layers"] if period in l["periods"]}
            assert {"bed", "rain"} <= here, (rid, period)
        if rid not in S.SEA:
            assert {"insects", "frogs", "birds"} & {l["layer"] for l in reg["layers"]} >= {"insects"}, rid


def test_the_design_is_the_rules_output():
    """regions.json is generated: the committed file is what the rules give from the ecology today."""
    assert S.design()["regions"] == DOC["regions"]


def test_every_source_exists_and_every_piece_has_its_brief_and_licence():
    reg = json.loads((REPO / "mods/sourcing-register.json").read_text())
    assert "argonia-soundscape" in json.dumps(reg)
    for reg_ in DOC["regions"].values():
        for l in reg_["layers"]:
            kind, name = l["source"].split(":", 1)
            assert (name in BEDS["beds"]) if kind == "bed" else (name in PIECES), l["source"]
            assert l["why"]
    for p in PIECES.values():
        assert len(p["prompt"]) > 60 and "no music" in p["prompt"] and p["target_lufs"] < -16


def test_ecology_ties():
    """A far creature layer sounds only where the ecology puts that creature."""
    for rid, reg in DOC["regions"].items():
        kinds = S.kinds(rid)
        for l in reg["layers"]:
            if l["source"].startswith("piece:") and PIECES[l["source"][6:]]["layer"] == "far":
                assert set(PIECES[l["source"][6:]]["creatures"]) & set(kinds), (rid, l["source"])


def test_windows_are_contiguous_and_wrap_midnight():
    assert S.windows(["dusk", "night", "dawn"]) == [(19, 7)]
    assert S.windows(["dawn", "evening"]) == [(5, 7), (16, 19)]
    assert S.windows(S.ORDER) == [(5, 5)]   # the whole day: `< 5 OR >= 5` always holds


def test_the_spec_has_ids_inside_their_ranges_and_skyrim_counts():
    out, copies, ours, pending = S.spec(DOC)
    assert max(len(v) for v in out.values()) <= 64       # Skyrim's exterior lists hold 0..59
    assert all(S.COPY_BASE <= c["formid"] < S.COPY_LIMIT for c in copies)
    assert all(S.PIECE_BASE <= c["formid"] < S.PIECE_LIMIT for c in ours)
    lo, hi = idspace.SPAN["soundscape"]
    assert (lo, hi) == (S.PIECE_BASE, 0x0903FF) and "IdBase = 0x090380" in CS
    made = {k for k, p in PIECES.items() if not p.get("pending")}
    assert {c["piece"] for c in ours} <= made and not set(pending) & made


def test_alarm_calls_are_records_shaped_as_skyrims_cloaks():
    a = DOC["alarm"]
    assert set(a["voices"]) == {"wetland", "canopy", "coast", "highland"}
    assert sum(len(v) for v in a["voices"].values()) == 24
    assert a["predators"] and "mudcrab" not in a["predators"] and "crocodile" in a["predators"]
    for need in ("MagicEffectCloakArchetype", "StartGameEnabled", "ForcedReference", "IsPlayerInRegionConditionData",
                 "HasMagicEffectKeywordConditionData", "GetCombatStateConditionData", "ANW_AlarmCallScript", "OnHit"):
        assert need in CS, need
    assert "GetLevel" not in CS            # nothing is levelled against the player (decision 0035)
    assert (REPO / "papyrus/ANW_AlarmCall.psc").read_text().count("Call.Play(akTarget)") == 1
    voices = {p["voice"] for p in PIECES.values() if p["layer"] == "alarm"}
    assert voices == {"wetland", "canopy", "coast", "highland", "night"}


def test_the_loading_screen_tells_the_player_to_listen():
    facts = json.loads((REPO / "story/lore/loading-facts.json").read_text())["facts"]
    f = next(f for f in facts if f["id"] == "fact.listen-for-alarm-calls")
    assert f["tier"] == "EXTRAPOLATED" and f["basis"] == "docs/design/soundscape.md" and "predator" in f["text"]
