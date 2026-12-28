"""The review page of a reauthoring proposal (issue 166): each place as it is beside the place proposed, with its outline, what the
quests need of it and what an approval would change, and the owner's choice, notes and edits of the text beside them.

    ~/.argonia/venv/bin/python -m tools.newworld.design_pages.reauthoring [OUT.html]     default out/newworld/reauthoring/index.html

It reads newworld/proposals/issue-166/{proposals,quests,province,place-check,moving}.json (quests.json: a main quest redesigned with its places), the identity table (newworld/sources/styles/identities.json) and
the place records as they stand. The owner's answers are in the page's own database, collection `choices`, one document a place:
{choice: new|old|mix, note, edits: {field: text}}, with `general` (note), `fixes` (no: {place id: true}, note) and `moving` (pick: {place id: yes|no}) for the moving parts of moving.json,
which stand apart from the choice of the place itself, and `quest-<id>` ({choice, note}) for each redesigned quest. A give of
proposals.json whose first part is "+" is a new thing; any other is the part of the record's own line that finds it.
province.json is what he asked of every place: `economy` (place id: its new line) for each place without a proposal of its own, and
`dead` (id, verdict keep|less|gone|tale|stays, who, text) for each place with undead or the like. His answers: `province` {econ: {id: "old"}, dead:
{id: "old"}, edits: {id: text}, notes: {region or "dead": text}}."""
import json
import sys
from pathlib import Path

from tools.newworld import outlines, place_record as R

ROOT = Path(__file__).resolve().parents[3]
PROP = ROOT / "newworld/proposals/issue-166"
FIELDS = ["summary", "look", "under", "people", "economy", "history", "dangers"]


def outline(text):
    polys = [(cut, [(round(x, 1), round(-y, 1)) for x, y in p]) for cut, p in outlines.polygons(text)]
    pts = [q for cut, p in polys if not cut for q in p]
    return {"x": min(x for x, _ in pts), "w": max(x for x, _ in pts) - min(x for x, _ in pts), "h": -min(y for _, y in pts),
            "p": [[int(cut), " ".join(f"{x:g},{y:g}" for x, y in p)] for cut, p in polys]}


def data():
    recs = R.records()
    where = {(p := json.loads(line))["id"]: p for line in open(ROOT / "newworld/story/data/db/place.jsonl")}
    table = json.loads((ROOT / "newworld/sources/styles/identities.json").read_text())
    who, reg = {p["id"]: p["name"] for p in table["peoples"]}, {r["id"]: r["name"] for r in table["regions"]}
    out = []
    for p in json.loads((PROP / "proposals.json").read_text())["places"]:
        r, at = recs[p["id"]], where[p["id"]]
        old = {"summary": r.get("summary", "")} | {n["aspect"]: n["text"] for n in r.get("notes", [])}
        out.append({"id": p["id"], "name": at["name"], "group": p["group"], "degree": p["degree"], "who": who[p["who"]],
                    "region": reg.get(at["region_id"], at["region_id"]), "what": [r.get("what", ""), p["what"]],
                    "idea": [p["lore"], p["here"], p["cite"]], "do": p["do"], "old": {f: old.get(f, "") for f in FIELDS},
                    "new": {f: p[f] for f in FIELDS}, "shape": [outline(r["made"]["outline"]), outline(p["made"]["outline"])],
                    "gives": [["" if a == "+" else next(g["detail"] for g in r["gives"] if a in g["detail"]), b] for a, b in p["gives"]],
                    "stay": len(r["gives"]) - sum(a != "+" for a, _ in p["gives"]), "answer": p.get("answer", ""), "needs": p["needs"], "ground": p["ground"],
                    "pieces": p["made"]["pieces"], "rooms": p["made"]["interiors"], "down": p["downstream"]})
    fixes = [{"id": c["id"], "name": where[c["id"]]["name"], "group": c["group"], "plain": c.get("plain", "")}
             for c in json.loads((PROP / "place-check.json").read_text())["places"] if c["verdict"] != "fits"]
    koth = next(p for p in table["peoples"] if p["id"] == "kothringi")
    checked = len(json.loads((PROP / "place-check.json").read_text())["places"])
    moving = json.loads((PROP / "moving.json").read_text())
    for m in moving["places"]:
        m["name"], m["what"] = where[m["id"]]["name"], recs[m["id"]].get("what", "")
    quests = json.loads((PROP / "quests.json").read_text())["quests"]
    pv = json.loads((PROP / "province.json").read_text())
    econ = [{"id": i, "name": where[i]["name"], "region": reg.get(where[i]["region_id"], where[i]["region_id"]), "new": t,
             "old": next((n["text"] for n in recs[i].get("notes", []) if n["aspect"] == "economy"), "")} for i, t in pv["economy"].items()]
    dead = [d | {"name": where[d["id"]]["name"], "what": recs[d["id"]].get("what") or "",
                 "region": reg.get(where[d["id"]]["region_id"], where[d["id"]]["region_id"])} for d in pv["dead"]]
    return {"places": out, "econ": econ, "dead": dead, "deadintro": pv["deadintro"], "quests": quests, "fixes": fixes, "koth": koth, "checked": checked, "moving": moving}


def main(argv):
    out = Path(argv[0]) if argv else ROOT / "out/newworld/reauthoring/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    page = Path(__file__).with_suffix(".html").read_text()
    out.write_text(page.replace("/*DATA*/null", json.dumps(data(), ensure_ascii=False).replace("<", "\\u003c")))
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1:])
