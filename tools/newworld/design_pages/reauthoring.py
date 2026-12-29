"""The review page of a reauthoring proposal (issue 166): what the owner has still to answer comes first, and what he has answered is one folded list.

    ~/.argonia/venv/bin/python -m tools.newworld.design_pages.reauthoring [OUT.html]     default out/newworld/reauthoring/index.html

It reads newworld/proposals/issue-166/: `guide` (the owner's page of docs/design/dungeon-design.md, its own view at #guide), `hunt` (the dungeons of the main quest), `quests` (a main quest redesigned whole), `moving` (things that move:
`kind: use` is offered, `taken` is answered), `puzzles` (the line each dungeon would have, by who built it) and `proposals` (a place beside its rewrite,
shown for the ids in OPEN); and the place records as they stand.
His answers are in the page's own database, collection `choices`: `guide`, `hunt`, `moving` and `puzzles` ({pick: {id: value}, notes: {id: text}}),
`quest-<id>` ({choice: new|old, note}), one document a place ({choice: new|old|mix, note, edits: {field: text}}) and `general` ({note}).
Answers to sections that have left the page (`fixes`, `province`, the other places) stay in the database untouched."""
import json
import sys
from pathlib import Path

from tools.newworld import outlines, place_record as R

ROOT = Path(__file__).resolve().parents[3]
PROP = ROOT / "newworld/proposals/issue-166"
FIELDS = ["summary", "look", "under", "people", "economy", "history", "dangers"]
OPEN = ["abandoned-village-m4-m109"]    # the places he has not answered
SETTLED = [["The other 30 places", "Each of them is being written the way that you chose, with your notes and your edits."],
           ["The undead", "All of the proposals, as you said."],
           ["What each place lives on, and the small fixes to other places", "You struck none of them, so I am using them all."],
           ["Four things that move", "Jarecai, Aunike Crown, Truowa and Uluo. You said yes to these. Capstan House, Mir-Xal and Lujei Ferry are gone, as you asked."]]


def outline(text):
    polys = [(cut, [(round(x, 1), round(-y, 1)) for x, y in p]) for cut, p in outlines.polygons(text)]
    pts = [q for cut, p in polys if not cut for q in p]
    return {"x": min(x for x, _ in pts), "w": max(x for x, _ in pts) - min(x for x, _ in pts), "h": -min(y for _, y in pts),
            "p": [[int(cut), " ".join(f"{x:g},{y:g}" for x, y in p)] for cut, p in polys]}


def read(name):
    return json.loads((PROP / f"{name}.json").read_text())


def data():
    recs = R.records()
    where = {(p := json.loads(line))["id"]: p for line in open(ROOT / "newworld/story/data/db/place.jsonl")}
    table = json.loads((ROOT / "newworld/sources/styles/identities.json").read_text())
    who, reg = {p["id"]: p["name"] for p in table["peoples"]}, {r["id"]: r["name"] for r in table["regions"]}

    def named(row):
        return row | {"name": where[row["id"]]["name"], "what": recs[row["id"]].get("what") or "",
                      "region": reg.get(where[row["id"]]["region_id"], where[row["id"]]["region_id"])}
    places = []
    for p in read("proposals")["places"]:
        if p["id"] not in OPEN or p.get("applied"):
            continue
        r = recs[p["id"]]
        old = {"summary": r.get("summary", "")} | {n["aspect"]: n["text"] for n in r.get("notes", [])}
        places.append(named({"id": p["id"]}) | {
            "who": who[p["who"]], "what": [r.get("what", ""), p["what"]], "idea": [p["lore"], p["here"], p["cite"]], "do": p["do"],
            "old": {f: old.get(f, "") for f in FIELDS}, "new": {f: p[f] for f in FIELDS},
            "shape": [outline(r["made"]["outline"]), outline(p["made"]["outline"])],
            "gives": [["" if a == "+" else next(g["detail"] for g in r["gives"] if a in g["detail"]), b] for a, b in p["gives"]],
            "stay": len(r["gives"]) - sum(a != "+" for a, _ in p["gives"]), "answer": p.get("answer", ""), "needs": p["needs"],
            "ground": p["ground"], "pieces": p["made"]["pieces"], "rooms": p["made"]["interiors"], "down": p["downstream"]})
    moving, puzzles = read("moving"), read("puzzles")
    moving["places"] = [named(m) for m in moving["places"] if m["kind"] == "use" and not m.get("applied")]
    puzzles["places"] = [named(p) for p in puzzles["places"] if not p.get("applied")]
    for n in puzzles["none"]:
        n["names"] = sorted(where[i]["name"] for i in n["ids"])
    return {"guide": read("guide"), "places": places, "quests": read("quests")["quests"], "hunt": read("hunt"), "moving": moving, "puzzles": puzzles, "settled": SETTLED}


def main(argv):
    out = Path(argv[0]) if argv else ROOT / "out/newworld/reauthoring/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    page = Path(__file__).with_suffix(".html").read_text()
    out.write_text(page.replace("/*DATA*/null", json.dumps(data(), ensure_ascii=False).replace("<", "\\u003c")))
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1:])
