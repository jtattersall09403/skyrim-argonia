"""The Dialogue page of the story explorer: every store line on the page once, the trial loader, and a note's round trip."""
import json
from collections import Counter
from pathlib import Path

from tools.dialogue_review.store import collect
from tools.newworld import dialogue_explorer as de
from tools.newworld import page_notes

ROOT = Path(__file__).resolve().parents[2]


def _page_ids(data: dict) -> list[str]:
    ids = []
    for a in (a for a in data["answers"].values() if a["store"] != "written"):
        ids += [r["id"] for r in a["rows"]] + ([a["promptRow"]["id"]] if a.get("promptRow") else [])
    for s in data["scenes"].values():
        ids += [r["id"] for r in s["rows"]] + [n["id"] for n in s["notes"]]
    for q in data["quests"]:
        for st in q["steps"]:
            ids += ([st["journal"]["id"]] if st["journal"] else []) + [o["id"] for o in st["objectives"]]
    return ids


def test_every_store_line_is_on_the_page_once(tmp_path):
    lines = collect(ROOT)
    data = de.build(ROOT, trial_path=tmp_path / "none.jsonl")
    ids = _page_ids(data)
    assert len(ids) == len(set(ids)) == len(lines)
    assert set(ids) == {x["id"] for x in lines}
    assert data["totals"]["store"] == dict(Counter(x["store"] for x in lines))
    assert data["totals"]["page"] == data["totals"]["storeAll"] == len(lines)
    idx = de.write(data, tmp_path / "out", "v")
    files = list((tmp_path / "out/data/dialogue").glob("*.json"))
    assert idx["totals"]["page"] == len(lines) and max(f.stat().st_size for f in files) < 2_500_000
    # quest lines written for quests with no record: on the page as their own row, not in the store's count
    from tools.dialogue_review.store import quest_line_codes
    built = set(quest_line_codes(ROOT))
    want = 0
    for f in sorted((ROOT / "story/data/quest_lines").glob("*.json")):
        if f.stem in built:
            continue
        for k, b in json.loads(f.read_text()).items():
            if not k.startswith("_"):
                for info in b["infos"]:
                    want += bool((info.get("prompt") or "").strip()) + sum(bool(t.strip()) for t in info["lines"])
    written = [a for a in data["answers"].values() if a["store"] == "written"]
    got = sum(len(a["rows"]) + bool(a.get("promptRow")) for a in written)
    assert data["totals"]["written"] == got == want
    assert all(a["cond"].startswith("Written, not yet in the game") for a in written)
    assert {q["code"] for q in data["quests"] if q["group"] == "written"} == {f.stem.upper() for f in (ROOT / "story/data/quest_lines").glob("*.json") if f.stem not in built}
    # every speaker is in exactly one group of its place
    grouped = [s for p in data["places"] for g in p["groups"] for s in g["speakers"]]
    assert sorted(grouped) == sorted(data["speakers"])


def test_trial_sample_loads_by_standing_row(tmp_path):
    data = de.build(ROOT, trial_path=tmp_path / "none.jsonl")
    a = next(a for a in data["answers"].values() if a["store"] == "talk" and len(a["rows"]) > 1)
    sample = tmp_path / "s.md"
    sample.write_text(f"## L01. Someone | topic {a['topic']} | x\n\n**(1) Standing:** {a['rows'][1]['text']}\n\n"
                      "**(2) Morrowind model:**\n- trade.txt mw1: \"private text\"\n\n"
                      "**(3) Rewrite (Sonnet, models mw06014, mw05960):** A new second line.\n\n- Lint: clean\n")
    path = tmp_path / "trial.jsonl"
    n, missed = de.trial_load(sample, "t", ROOT, path)
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    assert (n, missed) == (1, []) and rows[0]["answer"] == a["id"] and rows[0]["row"] == a["rows"][1]["id"]
    assert rows[0]["models"] == ["mw06014", "mw05960"] and "private text" not in path.read_text()
    flagged = de.build(ROOT, trial_path=path)["answers"][a["id"]]
    assert flagged["flag"] == "trial" and flagged["trial"][0]["text"] == "A new second line."


def test_a_dialogue_note_reads_back_with_its_context(tmp_path):
    data = de.build(ROOT, trial_path=tmp_path / "none.jsonl")
    a = next(a for a in data["answers"].values() if a["store"] == "quest_lines" and len(a["rows"]) > 2)
    sp = data["speakers"][a["speaker"]]
    text = a["rows"][1]["text"]
    word = text.split()[2]
    start = text.index(word)
    note = {"id": "n1", "kind": "text", "note": "Plainer, please.", "quote": word,
            "dl": {"answer": a["id"], "speaker": sp["id"], "speakerName": sp["name"], "place": sp["place"],
                   "placeName": sp["place"], "quest": a.get("quest"), "topic": a["topic"], "prompt": a["prompt"],
                   "row": 2, "rowId": a["rows"][1]["id"], "start": start, "end": start + len(word),
                   "rows": [r["text"] for r in a["rows"]], "file": a["file"], "line": a["rows"][1]["line"],
                   "store": "quest_lines", "dataVersion": "v"}}
    out = page_notes.show({"status": "submitted", "notes": [note]}, ROOT)
    assert sp["name"] in out and f'prompt "{a["prompt"]}"' in out and f"line 2 of {len(a['rows'])}" in out
    assert f"> 2. {text}" in out and "unchanged in the tree" in out and f"{a['file']}:{a['rows'][1]['line']}" in out
    note["dl"]["rows"][1] = "An older wording."
    assert "has changed since" in page_notes.show([{"notes": [note]}], ROOT)
