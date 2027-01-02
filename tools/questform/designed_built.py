"""A designed quest with things placed for it must be built: `python3 -m tools.questform.designed_built` (exit 1 on a fault).

It also checks a start that nobody has to remember, the riddles of main-plot section 6: each row of its table gives the main
quest the riddle comes with and the riddle's record; once that main quest is built, the record must exist, be built, and
wait for that main quest.

Two sources name a quest that has placed things in the world:

- the main plot's places table (story/design/quests/lines/main-plot.md, "What each quest needs of its places"): each
  row's quest column names the quests that use the thing at the place; where the row's place is a drafted place of the
  new world, each quest it names by title must have a record under newworld/story/quests and that record a built quest
  (`quest:<id>` in newworld/story/quests/formids.json);
- a drafted place's promise rows (newworld/places/<place>/promises.jsonl): a row that cites a quest by its code
  (MN01, MS01) names a quest that must be a record, built.

A quest that is still owed is listed with its reason in story/data/designed_built_owed.json: the list only shrinks
(a listed quest that is now built, or no longer named, fails until it leaves the list; an unlisted one fails). One line
per fault. Why it exists: a designed side quest, What the Herald Sent, had its strongbox, key and contents placed at
Ashgate Landing and no record, so it never fired in a new game (owner, #131 item 26).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLOT = ROOT / "story/design/quests/lines/main-plot.md"
QUESTS = ROOT / "newworld/story/quests"
FORMIDS = QUESTS / "formids.json"
PLACES = ROOT / "newworld/places"
PLACE_DB = ROOT / "newworld/story/data/db/place.jsonl"
OWED = ROOT / "story/data/designed_built_owed.json"
HEAD = "### What each quest needs of its places"
RIDDLES = "## 6. Side quests on the road"
CODE = re.compile(r"\b(M[NS]\d\d)\b")


def records(quests: Path = QUESTS) -> list[dict]:
    """Each quest record's id, code and title, read from the head of its YAML view."""
    out = []
    for p in sorted(quests.glob("*/*.yaml")):
        head = "".join(p.read_text(encoding="utf-8").splitlines(True)[:12])
        got = {k: (re.search(rf"^{k}: (.+)$", head, re.M) or [None, ""])[1].strip().strip("'\"") for k in ("id", "code", "title")}
        if got["id"]:
            out.append({**got, "path": str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)})
    return out


def built_ids(formids: Path = FORMIDS) -> set[str]:
    ids = json.loads(formids.read_text(encoding="utf-8")).get("ids", {}).get("questform", {})
    return {k[len("quest:"):] for k in ids if k.startswith("quest:")}


def table_rows(plot: Path = PLOT) -> list[tuple[str, list[str]]]:
    """The places table's rows as (place name, the quests its quest column names by title)."""
    text = plot.read_text(encoding="utf-8")
    body = text.split(HEAD, 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in body.splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Place "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        titles = []
        for e in re.split(r";", cells[2]):
            e = re.sub(r"^\d+\.\s*", "", e.strip())
            if not e or e.lower().startswith(("the ", "every ")) or "side quest" in e.lower():
                continue          # an ending, a ride, or a riddle side quest (section 6) that has no title of its own yet
            titles.append(e)
        rows.append((cells[0], titles))
    return rows


def drafted_place_ids(db: Path = PLACE_DB, places: Path = PLACES) -> dict[str, str]:
    """The new world's drafted places by the name the plot's table gives them."""
    out = {}
    for line in db.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if (places / r["id"]).is_dir():
            out[r["name"]] = r["id"]
    return out


def promised_codes(places: Path = PLACES) -> dict[str, str]:
    """Quest codes a drafted place's promise rows cite, each with the place."""
    out = {}
    for p in sorted(places.glob("*/promises.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            blob = json.dumps(json.loads(line).get("said", []))
            for code in CODE.findall(blob):
                out.setdefault(code, p.parent.name)
    return out


def riddle_rows(plot: Path = PLOT) -> list[dict]:
    """Main-plot section 6's table: each giver, the main quest (its code) their riddle comes with, and its record's code."""
    body = plot.read_text(encoding="utf-8").split(RIDDLES, 1)[1].split("\n## ", 1)[0]
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in body.splitlines() if ln.startswith("|")]
    at = {h: i for i, h in enumerate(rows[0])}
    return [{"giver": r[0], "with": r[at["Built with"]], "record": r[at["Record"]]} for r in rows[2:]]


def riddle_faults(rows: list[dict], recs: list[dict], built: set[str], root: Path = ROOT) -> dict[str, str]:
    """{the riddle start's code, or the main quest's where it has none: what is wrong}."""
    by_code, out = {r["code"]: r for r in recs}, {}
    for row in rows:
        main = by_code.get(row["with"])
        if main is None:
            out[row["with"]] = (f"riddle of {row['giver']}: main-plot section 6 says it is built with {row['with']}, which is no quest record")
            continue
        if main["id"] not in built:
            continue
        r = by_code.get(row["record"])
        if r is None:
            out[row["with"]] = (f"{row['with']} is built and the start of the riddle that comes with it ({row['giver']}) has no record: write it "
                       "with the main quest (quest-system, \"A main quest brings its riddle with it\") and put its code in main-plot section 6")
        elif r["id"] not in built:
            out[row["record"]] = (f"{row['with']} is built and {row['record']}, the start of the riddle that comes with it, is not")
        elif f"startsAfter: {main['id']}" not in (root / r["path"]).read_text(encoding="utf-8"):
            out[row["record"]] = (f"{row['record']} does not say `startsAfter: {main['id']}`, the main quest main-plot section 6 builds it with")
    return out


def faults(owed: dict | None = None) -> list[str]:
    owed = json.loads(OWED.read_text(encoding="utf-8")) if owed is None and OWED.exists() else (owed or {})
    recs = records()
    by_title = {r["title"].lower(): r for r in recs}
    by_code = {r["code"]: r for r in recs}
    built = built_ids()
    drafted = drafted_place_ids()
    named: dict[str, str] = {}      # a key (a title or a code) -> where it is named
    problem: dict[str, str] = {}
    for place, titles in table_rows():
        if place not in drafted:
            continue
        for t in titles:
            named.setdefault(t, f"the plot's places table, {place}")
            r = by_title.get(t.lower())
            if r is None:
                problem[t] = f"{t}: named in the plot's places table at {place} (drafted) and has no record under newworld/story/quests"
            elif r["id"] not in built:
                problem[t] = f"{t}: its record {r['path']} has things placed at {place} and no built quest (no quest:{r['id']} in newworld/story/quests/formids.json)"
    for code, place in promised_codes().items():
        named.setdefault(code, f"a promise of {place}")
        r = by_code.get(code)
        if r is None:
            problem[code] = f"{code}: cited by a promise of {place} and has no record under newworld/story/quests"
        elif r["id"] not in built:
            problem[code] = f"{code}: cited by a promise of {place}, its record {r['path']} is not built (no quest:{r['id']} in newworld/story/quests/formids.json)"
    for key, msg in riddle_faults(riddle_rows(), recs, built).items():
        problem.setdefault(key, msg)
    out = [msg for key, msg in sorted(problem.items()) if key not in owed]
    for key in sorted(owed):
        if key not in problem:
            out.append(f"{key}: listed in story/data/designed_built_owed.json and now built or no longer named: take it off the list")
    return out


def main() -> int:
    bad = faults()
    for b in bad:
        print(b)
    print(f"designed_built: {len(bad)} fault(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
