"""The person's sheet, reply lengths by kind and the gimmick scan (tools/argonia_world/personality.py)."""
import json

from tools.argonia_world import personality as pz

SHEET = {"situation": "a new gang is in", "attitude": "warm", "cares": "the pot", "register": "plain", "why": "the cook"}


def test_sheet_faults():
    assert pz.sheet_faults({"id": "a", "personality": SHEET}) == []
    assert pz.sheet_faults({"id": "a"}) == ["a: no sheet"]
    bad = dict(SHEET, attitude="jolly", habit="says friend")
    f = pz.sheet_faults({"id": "a", "personality": bad})
    assert any("attitude" in x for x in f) and any("habit" in x for x in f)


def test_spread():
    ppl = [{"personality": dict(SHEET, attitude="curt", register="arch")} for _ in range(8)]
    assert len(pz.spread_faults(ppl, "x")) == 2
    ppl = [{"personality": dict(SHEET, attitude="civil")} for _ in range(8)]
    assert pz.spread_faults(ppl, "x") == []


def test_gimmicks():
    assert pz.gimmicks("A", {"talk.self": "I am a cook here.", "talk.work": "I am busy with the pot."})
    assert pz.gimmicks("A", {"talk.self": "I cook here.", "talk.work": "The pot is mine."}) == []
    # a name at the head of two replies is no tic; a greeting is never counted
    assert pz.gimmicks("A", {"talk.place": "Heem-Jasa keeps the tree.", "talk.news": "Heem-Jasa grieves.",
                             "talk.greet-friend": "I am glad.", "talk.self": "I am Okeeh."}) == []
    # a phrase in three replies is a tic; in two it is a topic's own words
    three = {t: "we always eat the good fish here." for t in ("talk.self", "talk.work", "talk.news")}
    assert any("good fish" in x for x in pz.gimmicks("A", three))


def test_lengths_flag(tmp_path):
    d = tmp_path / "px"
    d.mkdir()
    (d / "px.A.tsv").write_text("talk.directions\tThe hut is north.\n")
    by, flags = pz.lengths("px", tmp_path)
    assert by["directions"] == [4] and flags


def test_by_cast(tmp_path):
    (tmp_path / "p.json").write_text(json.dumps({"people": [{"id": "p.a", "cast": "npc.x", "personality": SHEET}]}))
    assert pz.by_cast("npc.x", tmp_path) == SHEET and pz.by_cast("npc.y", tmp_path) is None


def test_long_sentence():
    assert pz.long_sentences("A", {"talk.self": "Short one. " + "word " * 40 + "end."})
    assert pz.long_sentences("A", {"talk.self": "Short one. Another short one."}) == []


def test_ties():
    a = {"name": "A", "personality": dict(SHEET, ties=[{"who": "B", "how": "works for"}])}
    b = {"name": "B", "personality": dict(SHEET)}
    assert pz.tie_faults([a, b], "x")
    b["personality"]["ties"] = [{"who": "A", "how": "his cook"}]
    assert pz.tie_faults([a, b], "x") == []
    assert pz.sheet_faults({"id": "a", "personality": a["personality"]}) == []


def test_frames():
    rows = {"talk.directions": ["Loriasel is a short way south.", "Reed-Sill Weir is a fair way north."]}
    assert pz.frames("A", rows, frozenset({"Loriasel", "Reed"}))
    rows = {"talk.directions": ["Follow the road east to the hut.", "Loriasel is past the bridge."]}
    assert pz.frames("A", rows) == []


def test_tie_keys():
    bad = dict(SHEET, ties=[{"to": "B", "how": "x"}])
    assert pz.sheet_faults({"id": "a", "personality": bad})


def test_ask_closings_across_a_place_are_a_gimmick():
    from tools.argonia_world.personality import referrals
    by = {"Ana": {"talk.place": "The weir is old. Ask Bo.", "talk.greet-stranger": "Ask Bo."},
          "Bo": {"talk.work": "I mend nets. Ask Cee about the eels."}}
    assert referrals("p", by) == []
    by["Cee"] = {"talk.directions": "The road runs south. Ask the Hist-Speaker."}
    assert len(referrals("p", by)) == 1
