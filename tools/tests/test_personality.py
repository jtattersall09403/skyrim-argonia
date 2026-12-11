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


def test_quest_lines_read_like_place_talk(tmp_path):
    f = tmp_path / "q1.json"
    long = ["One thing here.", "Two things here.", "Three things now.", "Four things now.", "Five things now."]
    f.write_text(json.dumps({"topic.q1-a": {"speaker": "npc.x", "infos": [{"variant": "main", "prompt": "?", "lines": long,
                                                                           "facts": []}]},
                             "topic.q1-b": {"speaker": "npc.x", "infos": [{"variant": "main", "prompt": "?",
                                                                           "lines": long[:4], "facts": []}]}}))
    assert pz.quest_files(str(f)) == [f]
    assert pz.quest_files("q1", tmp_path) == [f]
    assert pz.quest_replies(f)["npc.x"]["topic.q1-b"] == " ".join(long[:4])
    out = pz.too_many_responses("q1", f)
    assert len(out) == 1 and "q1-a" in out[0] and "chain it to a follow-on player line" in out[0]
    assert pz.gimmicks("npc.x", pz.quest_replies(f)["npc.x"])   # the same scan reads both


def test_of_persona():
    assert pz.of_persona({"persona": {"personality": SHEET}}) == SHEET
    assert pz.of_persona({"persona": {"race": "x"}}) is None and pz.of_persona({}) is None


def test_pool_members_need_no_sheet(tmp_path):
    from tools.argonia_world.personality import pool_members
    (tmp_path / "c").mkdir()
    (tmp_path / "c/c.a.tsv").write_text("talk.greet-stranger\tHm.\ntalk.self\tI mend nets.\n")
    (tmp_path / "c/c.b.tsv").write_text("talk.self\tI sell sap.\ntalk.work\tSap, fresh.\n")
    assert pool_members("c", tmp_path) == set()
    (tmp_path / "c/_guard.tsv").write_text("talk.place\tKeep the peace.\n")
    assert pool_members("c", tmp_path) == {"c.a"}


def test_long_sentence_splits_across_responses():
    from tools.argonia_world import talk_check as tc
    w = " ".join(["word"] * 12)
    comma = tc.responses(f"{w}, {w}, {w}, {w}, {w}, {w}.")
    assert len(comma) >= 2 and all(len(x) <= 150 for x in comma) and comma[0].endswith(",")
    assert " ".join(comma) == f"{w}, {w}, {w}, {w}, {w}, {w}."
    plain = tc.responses(f"{w} {w} {w} {w} {w} {w}.")
    assert len(plain) >= 2 and all(len(x) <= 150 for x in plain) and " ".join(plain) == f"{w} {w} {w} {w} {w} {w}."
    assert tc.responses("Short one. Another short one.") == ["Short one. Another short one."]
