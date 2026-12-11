import json

from tools.dialogue_review import find_close, steps

HEAD = "# id | kind | race/sex | faction-or-class | register | disposition band | topic | text\n"


def corpus(tmp_path):
    g = tmp_path / "dialogue/morrowind/groups"
    g.mkdir(parents=True)
    row = lambda i, rs, band, topic, t: f"{i} | line | {rs} | any | plain | {band} | topic:{topic} | {t}\n"
    (g / "trade-and-service.txt").write_text(HEAD + row("mw1", "argonian/female", "disp:None", "my trade", "I sell reed mats and rope at my stall.")
                                             + row("mw2", "dunmer/male", "disp:None", "my trade", "I sell reed mats and rope at my stall."), encoding="utf-8")
    (g / "place-and-directions.txt").write_text(HEAD + row("mw1", "argonian/male", "disp:None", "specific place", "Go to the bridge, then turn left until the shrine."), encoding="utf-8")
    (g / "greetings-argonian.txt").write_text(HEAD + row("mw9", "argonian/male", "disp:None", "Hello", "Be well, traveller."), encoding="utf-8")
    (g / "quest-arcs.txt").write_text(HEAD + row("mw3", "dunmer/male", "disp:None", "q", "The court will judge the thief and set a fine or labour.")
                                      + row("mw4", "dunmer/male", "disp:None", "q", "The judge has no mercy for crime."), encoding="utf-8")
    (g / "topics-general.txt").write_text(HEAD + row("mw5", "dunmer/male", "disp:None", "t", "We collect fines and the guilty pay compensation or work."), encoding="utf-8")
    return tmp_path


def test_picks_planned_group_and_race(tmp_path):
    priv = corpus(tmp_path)
    a = [{"id": "u0001", "race": "argonian", "sex": "female", "topic": "talk.work", "rows": ["I sell reed mats at my stall."]}]
    tags, _ = find_close.run(a, priv, tmp_path / "out")
    r = tags["u0001"]["rows"][0]
    assert (r["group"], r["id"], r["tag"]) == ("trade-and-service.txt", "mw1", "close")
    assert not tags["u0001"]["no_close"]


def test_ids_repeat_across_groups_keyed_by_group(tmp_path):
    priv = corpus(tmp_path)
    a = [{"id": "u0002", "race": "argonian", "sex": "male", "topic": "talk.directions", "rows": ["Go past the bridge then turn left."]}]
    find_close.run(a, priv, tmp_path / "out")
    assert json.loads((tmp_path / "out/models01.out.json").read_text())["u0002"] == ["place-and-directions.txt", "mw1"]


def test_related_rows_when_no_close(tmp_path):
    priv = corpus(tmp_path)
    a = [{"id": "u0003", "race": "argonian", "sex": "male", "topic": "topic.mn-owing", "rows": ["The elders sentence her to sixty days of labour."]}]
    tags, _ = find_close.run(a, priv, tmp_path / "out", threshold=99)
    tg = [r["tag"] for r in tags["u0003"]["rows"]]
    assert "related: owing-justice" in tg
    assert len([t for t in tg if t.startswith("related")]) <= 3
    assert "mw3" in {r["id"] for r in tags["u0003"]["rows"]}


def test_finds_file_shape_and_save_models_accepts(tmp_path, monkeypatch):
    priv = corpus(tmp_path)
    monkeypatch.setenv("ARGONIA_PRIVATE", str(priv))
    out = tmp_path / "run"
    ans = tmp_path / "a.jsonl"
    ans.write_text(json.dumps({"id": "u0001", "race": "argonian", "sex": "female", "topic": "talk.work",
                               "rows": ["I sell reed mats at my stall."], "speaker_ref": "abc123"}) + "\n")
    find_close.main([str(ans), "--out", str(out)])
    f = out / "finds/abc123/trade-and-service.txt"
    assert any(l.startswith("mw1 | argonian/female | disp:None | ") for l in f.read_text().splitlines())
    (out / "folded.json").write_text(json.dumps([{"key": "u0001", "rows": ["x"], "copies": [["talk/a.tsv:1"]]}]))
    (tmp_path / "tree/talk").mkdir(parents=True)
    steps.save_models(out, tmp_path / "tree")
    assert json.loads((tmp_path / "tree/talk/a.models.jsonl").read_text().splitlines()[0])["model"] == "mw1"


def test_self_topic_prefers_self_introduction_over_town_description(tmp_path):
    g = tmp_path / "dialogue/morrowind/groups"
    g.mkdir(parents=True)
    row = lambda i, topic, t: f"{i} | line | dunmer/male | any | plain | disp:None | topic:{topic} | {t}\n"
    (g / "trade-and-service.txt").write_text(
        HEAD + row("mw10", "specific place", "Balmora is a town of canals and bridges, with a market and a guild hall.")
        + row("mw11", "my trade", "I am Verel, a trader. I run the stall by the bridge and sell mats and rope."), encoding="utf-8")
    (g / "place-and-directions.txt").write_text(
        HEAD + row("mw12", "specific place", "This town has a market, a guild hall and a bridge near the stall."), encoding="utf-8")
    a = [{"id": "u9", "race": "dunmer", "sex": "male", "topic": "topic.mn01-x-who", "prompt": "Who are you?",
          "rows": ["I am Dralin, a gang boss. I run the reed gang by the bridge and the market stall."]}]
    tags, _ = find_close.run(a, tmp_path, tmp_path / "out")
    close = [r["id"] for r in tags["u9"]["rows"] if r["tag"] == "close"]
    assert close and close[0] == "mw11" and "mw10" not in close and "mw12" not in close
