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


def test_the_research_shapes_the_day():
    """docs/research/soundscape/FINDINGS.md: the cicadas open the dawn, the dawn chorus is stronger than the dusk's, a
    midday lull, birds and day insects quiet in rain, frogs by day in rain, frogs and insects hushed by an alarm."""
    reg = DOC["regions"]["tulmek-washes"]["layers"]
    by = lambda src, period: [l for l in reg if l["source"] == src and period in l["periods"]]
    assert by("bed:dusk-insects", "dawn")
    dawn, dusk = by("bed:marsh-dawn-birds", "dawn")[0], by("bed:marsh-dawn-birds", "dusk")[0]
    assert dawn.get("chance_scale", 1) > dusk["chance_scale"]
    assert by("bed:marsh-day-birds", "day")[0]["chance_scale"] < by("bed:marsh-day-birds", "morning")[0].get("chance_scale", 1)
    for rid, r in DOC["regions"].items():
        for l in r["layers"]:
            if l["layer"] in ("frogs", "insects"):
                assert l.get("hush"), (rid, l["source"])
            if l["layer"] == "birds" and "bed:marsh" in l["source"] and "night" not in l["source"]:
                assert l.get("weather") == S.DRY, (rid, l["source"])
    assert any(l.get("weather") == "Rainy" and "day" in l["periods"] for l in reg if l["layer"] == "frogs")


def test_copies_follow_the_layer():
    """A retimed descriptor takes our window in place of its own; a hushed one is our copy gated on the hush; a weather
    narrowing drops what is left out; a descriptor whose own hours never meet the layer is not listed."""
    out, copies, _, _ = S.spec(DOC)
    hush = [c for c in copies if c["hush"]]
    assert hush and all(c["edid"].endswith("_hush") for c in hush)
    assert any(c["hours"] is None for c in hush)          # an own-hours descriptor hushed keeps its own hours
    assert S.weather("Pleasant, Cloudy, Rainy, Snowy", "Pleasant, Cloudy") == "Pleasant, Cloudy"
    assert S.weather("Cloudy, Rainy", "Pleasant") == ""
    crick = {"sound": "K:AMBrCricketsCypressDay01LPSD", "flags": "", "chance": 0.01, "hours": "LessThanOrEqualTo11.5 GreaterThanOrEqualTo11"}
    assert S.bed_copies({"periods": ["night"]}, crick) == []
    assert S.bed_copies({"periods": ["day"], "retime": True}, crick)[0][1] == (11, 16)
    assert all(not any(e["flags"] == "" for e in v) for v in out.values())


def test_pieces_vary_and_far_calls_sound_far():
    for p in PIECES.values():
        assert p.get("freq_variance_pct", 0) > 0 and p.get("db_variance", 0) > 0, p["id"]
        if p["layer"] == "far":
            assert p["output"] == "Skyrim.esm:SOMMono08000WolfHowlDistant"
    assert "PercentFrequencyVariance" in CS and "OutputModel" in CS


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
    assert set(a["voices"]) == {"wetland", "canopy", "coast", "highland", "aerial"}
    assert sum(len(v) for k, v in a["voices"].items() if k != "aerial") == 24
    assert set(a["voices"]["aerial"]) == {r for k, v in a["voices"].items() if k not in ("coast", "aerial") for r in v}
    assert a["air_predators"] == ["hackwing"] and a["hush_s"] > 0
    for need in ("ANW_AlarmPredatorAir", "ANW_AlarmHushEffect", "ANW_GlobalForDuration", "HushGlobal"):
        assert need in CS, need
    assert a["predators"] and "mudcrab" not in a["predators"] and "crocodile" in a["predators"]
    for need in ("MagicEffectCloakArchetype", "StartGameEnabled", "ForcedReference", "IsPlayerInRegionConditionData",
                 "HasMagicEffectKeywordConditionData", "GetCombatStateConditionData", "ANW_AlarmCallScript", "OnHit"):
        assert need in CS, need
    assert "GetLevel" not in CS            # nothing is levelled against the player (decision 0035)
    assert (REPO / "papyrus/ANW_AlarmCall.psc").read_text().count("Call.Play(akTarget)") == 1
    voices = {p["voice"] for p in PIECES.values() if p["layer"] == "alarm"}
    assert voices == {"wetland", "canopy", "coast", "highland", "night", "aerial"}


def test_the_loading_screen_tells_the_player_to_listen():
    facts = json.loads((REPO / "story/lore/loading-facts.json").read_text())["facts"]
    f = next(f for f in facts if f["id"] == "fact.listen-for-alarm-calls")
    assert f["tier"] == "EXTRAPOLATED" and f["basis"] == "docs/design/soundscape.md" and "predator" in f["text"]
