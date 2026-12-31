"""The review page of a reauthoring proposal (issue 166): what the owner has still to answer comes first, and what he has answered is one folded list.

    ~/.argonia/venv/bin/python -m tools.newworld.design_pages.reauthoring [OUT.html]     default out/newworld/reauthoring/index.html

It reads newworld/proposals/issue-166/: `guide` (what is asked of him about the guide; the guide's own view at #guide is
docs/design/dungeon-design.md and dungeon-examples.md themselves, with the plans), `hunt` (the dungeons of the main quest), `quests` (a main quest redesigned whole), `moving` (things that move:
`kind: use` is offered, `taken` is answered), `puzzles` (the line each dungeon would have, by who built it) and `proposals` (a place beside its rewrite,
shown for the ids in OPEN); and the place records as they stand.
His answers are in the page's own database, collection `choices`: `guide`, `hunt`, `moving` and `puzzles` ({pick: {id: value}, notes: {id: text}}),
`quest-<id>` ({choice: new|old, note}), one document a place ({choice: new|old|mix, note, edits: {field: text}}) and `general` ({note}).
Answers to sections that have left the page (`fixes`, `province`, the other places) stay in the database untouched."""
import html
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from tools.newworld import outlines, place_record as R

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "newworld/proposals/issue-166"
PROP = ROOT / "newworld/proposals/issue-166"
REPO = "https://github.com/jtattersall09403/skyrim-argonia/blob/claude/adoring-wozniak-vszeep/"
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


def inline(s, base):
    s = html.escape(s, quote=False)

    def link(m):
        text, to = m.groups()
        if to.startswith("dungeon-examples.md"):
            return f'<a href="#guide" data-to="{"eg-" + n.group(1) if (n := re.search("#([0-9]+)-", to)) else "g-examples"}">{text}</a>'
        if to == "dungeon-design.md":
            return text
        return f'<a href="{to if to.startswith("http") else REPO + str((base / to).resolve().relative_to(ROOT))}">{text}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def prose(text, base):
    """The markdown the guide uses (headings, paragraphs, lists, tables, a plan by its picture link) as HTML."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        while lines and lines[0].startswith("#"):
            n, head = lines.pop(0).split(" ", 1)
            out.append(f"<h{len(n)}>{inline(head, base)}</h{len(n)}>")
        if not lines:
            continue
        if m := re.fullmatch(r"!\[[^\]]*\]\((.+\.svg)\)", lines[0]):
            out.append(f'<div class="fig">{(base / m.group(1)).read_text()}</div>')
        elif lines[0].startswith("|"):
            rows = [[inline(c.strip(), base) for c in r.strip().strip("|").split("|")] for r in lines if not re.fullmatch(r"[|\s-]+", r)]
            cells = ["".join(f"<{k}>{c}</{k}>" for c in r) for k, r in zip(["th"] + ["td"] * len(rows), rows)]
            head = f"<thead><tr>{cells[0]}</tr></thead>" if any(rows[0]) else ""
            out.append(f'<div class="tw"><table>{head}<tbody>{"".join(f"<tr>{c}</tr>" for c in cells[1:])}</tbody></table></div>')
        else:
            para, items, kind = [], [], None
            for ln in lines:
                if m := re.match(r"(-|\d+\.) (.*)", ln):
                    kind = "ul" if m.group(1) == "-" else "ol"
                    items.append(m.group(2))
                elif items:
                    items[-1] += " " + ln.strip()
                else:
                    para.append(ln)
            out += [f"<p>{inline(' '.join(para), base)}</p>"] if para else []
            out += [f"<{kind}>{''.join(f'<li>{inline(i, base)}</li>' for i in items)}</{kind}>"] if items else []
    return "\n".join(out)


def guide():
    base = ROOT / "docs/design"
    head, *parts = re.split(r"(?m)^## ", re.sub(r"(?m)^<!-- bands.*-->\n+", "", (base / "dungeon-design.md").read_text()))
    lead, *eg = re.split(r"(?m)^## ", (base / "dungeon-examples.md").read_text())
    asked = read("guide")

    def cut(s):
        name, body = s.split("\n", 1)
        return re.match(r"(\d+)\. (.*)", name).groups() + (body,)
    out = {"lede": prose(head.split("\n", 1)[1], base), "eglede": prose(lead.split("\n", 1)[1], base), "asks": asked["asks"], "parts": [], "examples": []}
    for n, name, body in map(cut, parts):
        out["parts"].append({"id": f"s{n}", "nav": asked["nav"].get(n, name), "name": name, "html": prose(body, base)})
    for n, name, body in map(cut, eg):
        kind, _, title = name.partition(": ")
        out["examples"].append({"id": f"eg-{n}", "name": title[:1].upper() + title[1:], "kind": kind, "html": prose(body, base)})
    return out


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
    return {"guide": guide(), "places": places, "quests": read("quests")["quests"], "hunt": read("hunt"), "moving": moving, "puzzles": puzzles, "settled": SETTLED}


def play(out: Path):
    """The five designs as games played in words: their files beside the page, and the list of what's ready."""
    src, paper, to = Path(__file__).parent / "play", HERE / "paper", out.parent / "play"
    to.mkdir(exist_ok=True)
    for f in ("core.js", "dm.js", "ink.js", "view.js", "view.css"):
        shutil.copy(src / f, to / f)
    from tools.newworld import bands
    (to / "bands.js").write_text(f"window.PAPER_BANDS={json.dumps(bands.play())}")
    rows = []
    for i, kind in KINDS.items():
        game = paper / i / f"{i}.js"
        ready = game.exists() and (paper / i / "ready").exists()
        rows.append({"id": i, "kind": kind, "ready": ready})
        if ready:
            shutil.copy(game, to / game.name)
            if (paper / i / "map.js").exists():
                shutil.copy(paper / i / "map.js", to / f"{i}-map.js")
            text = prose((paper / i / "design.md").read_text(encoding="utf-8"), paper / i)
            (to / f"{i}-design.js").write_text(f"(window.PAPER_DESIGN=window.PAPER_DESIGN||{{}})[{json.dumps(i)}]={json.dumps(text, ensure_ascii=False)}", encoding="utf-8")
    if (paper / "puzzles/states.js").exists():
        shutil.copy(paper / "puzzles/puzzles.js", to / "puzzles.js")
        shutil.copy(paper / "puzzles/states.js", to / "puzzles-states.js")
        rows.insert(0, {"id": "puzzles", "kind": "Single puzzles", "ready": True})
    stamp = hashlib.sha256(b"".join(f.read_bytes() for f in sorted(to.iterdir()))).hexdigest()[:10]
    return {"list": rows, "v": stamp}


KINDS = {"plain": "Plain", "puzzle": "Small puzzle", "souls": "Dark Souls", "major": "Major", "stealth": "Stealth"}


def main(argv):
    out = Path(argv[0]) if argv else ROOT / "out/newworld/reauthoring/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    page = Path(__file__).with_suffix(".html").read_text()
    out.write_text(page.replace("/*DATA*/null", json.dumps(data() | {"play": play(out)}, ensure_ascii=False).replace("<", "\\u003c")))
    print(out, out.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1:])
