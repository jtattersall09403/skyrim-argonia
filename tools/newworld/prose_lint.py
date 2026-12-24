"""The prose of the place, region and culture records, listed and linted (newworld/sources/research): every text the
Atlas shows of them.

    python3 -m tools.newworld.prose_lint --all [--out FILE]     # every prose field, with its hard hits and warnings
    python3 -m tools.newworld.prose_lint --base origin/main      # only fields with a sentence BASE has not: 1 on a hard hit
    python3 -m tools.newworld.prose_lint --dump FILE             # every prose field as JSONL (key, text), for readers

A field is keyed `<file>|<record id>|<field>` (a note by its aspect, a give by its kind and index). The linter
(.claude/skills/dialogue-write/lint.py, with the record-scoped bans) catches only the mechanical faults; every other
writing rule is judged by a reader agent (the text-review skill). In a place's record two rules that the linter only
warns of are hard: a figurative "keep" or "hold" (FIGURATIVE), and "name" as a verb of saying. The lane check runs
`--base`, so a new or rewritten sentence is held to all of them, and one that BASE has already, in whatever field, is
left to be reported by `--all`.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = "newworld/sources/research"
PLACES = RESEARCH + "/places/"
LISTING = ("lore:", "quest_need:", "made:")
LISTS = ("B02", "B08", "B13", "B21", "B25")      # a colon before a list, a comma before its last item, a figure
SOURCES = (RESEARCH, "newworld/sources/styles")
FIGURATIVE = re.compile(
    r"(?<!the )(?<!own )(?<!a )\b(?:keep(?:s|ing)?|kept)\b (?:(?:the|a|an|its|their|his|her|up|\w+'s) )?(?:\w+ )?(?:watch|law|laws|order|peace|safe|going|coming|on|to|warm|still|quiet|away|out|off|"
    r"clear|open|shut|closed|alive|faith|time|count|company|stop|shrine|inn|shop|stall|garden|secret|seats|town|village)\b|"
    r"(?<!the )(?<!her )(?<!old )(?<!a )(?<!its )\b(?:holds?|held|holding)\b (?:that|off|sway|court|power|summer|winter|together|(?:the|this|its|their|these) (?:walls?|gate|island|shore|coast|road|pass|river|bay|town|"
    r"village|keep|fort|place|landing|bridge|ground|north|south|east|west)|(?:\w+ )?(?:sleepers|people|places))\b|"
    r"\b(?:still|now) holds?\b", re.I)
LINT = ROOT / ".claude/skills/dialogue-write/lint.py"


def _lint():
    spec = importlib.util.spec_from_file_location("dialogue_lint", LINT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def files(root: Path = ROOT) -> list[str]:
    r = root / RESEARCH
    return sorted(str(p.relative_to(root)) for p in [*r.glob("places/*.json"), *r.glob("regions/*.json"),
                                                     r / "cultures.json"] if p.exists())


def record_fields(rec: dict) -> list[tuple[str, str]]:
    """Every prose field of one record, as (field, text): all that the Atlas shows of a place."""
    out = []

    def add(field, text):
        if isinstance(text, str) and text.strip():
            out.append((field, text))
    for f in ("what", "summary", "held_by", "climate", "landform", "biome", "people", "about", "why"):
        add(f, rec.get(f))
    for n in rec.get("notes") or []:
        add(f"note:{n.get('aspect')}", n.get("text"))
    for i, g in enumerate(rec.get("gives") or []):
        add(f"give:{g.get('kind')}:{i}", g.get("detail"))
    for i, t in enumerate(rec.get("terrain_needs") or []):
        add(f"terrain_need:{i}", t.get("why"))
    for i, e in enumerate(rec.get("lore") or []):
        add(f"lore:{i}", e.get("rests"))
    for k in ("by", "means", "tweak"):
        add(f"name_from:{k}", (rec.get("name_from") or {}).get(k))
    for i, q in enumerate(rec.get("quest_needs") or []):
        add(f"quest_need:{i}", q.get("needs"))
    for k in ("materials", "interiors", "source_note"):
        add(f"made:{k}", (rec.get("made") or {}).get(k))
    for i, x in enumerate((rec.get("made") or {}).get("pieces") or []):
        add(f"made:piece:{i}", x)
    for i, x in enumerate(rec.get("influences") or []):
        add(f"influence:{i}", x.get("what"))
    for k, x in (rec.get("the_state") or {}).items():
        add(f"the_state:{k}", x.get("text"))
        add(f"the_state:{k}:hooks", x.get("hooks"))
    d = rec.get("demographics") or {}
    add("demographics:reasoning", d.get("reasoning"))
    for k, x in (d.get("why") or {}).items():
        add(f"demographics:{k}", x)
    return out


def hits(lint, field: str, text: str, place: bool) -> tuple[list[str], list[str]]:
    """(hard, warnings) of one field; a place's record has two rules more, and its lists and citations two shapes that a
    list has by right (LISTS)."""
    if field.startswith("lore:"):
        text = re.sub(r'"[^"]*"', "", text)
    hard, warn = lint.record_hits(text)
    if field.startswith(LISTING):
        warn, hard = warn + [h for h in hard if h.startswith(LISTS)], [h for h in hard if not h.startswith(LISTS)]
    if place:
        up = [w for w in warn if w.startswith("B27")]
        warn = [w for w in warn if w not in up and not w.startswith(("B43", "B31", "B32"))]     # quoted lore, and the literal uses
        hard = hard + up + [f"B31/B32 keep and hold only literally: {m.group(0)!r}" for m in FIGURATIVE.finditer(text)]
    return hard, warn


def fields(path: str, doc: dict) -> list[tuple[str, str]]:
    """Every prose field of one research file, as (key, text)."""
    return [(f"{path}|{r.get('id', '?')}|{k}", t) for r in doc.get("records", []) for k, t in record_fields(r)]


def sentences(text: str) -> list[str]:
    return [t for s in re.split(r"(?<=[.!?])\s+", text) if (t := re.sub(r"\W+", " ", s.lower()).strip())]


def all_fields(root: Path = ROOT) -> dict[str, str]:
    return {k: t for p in files(root) for k, t in fields(p, json.loads((root / p).read_text()))}


def base_sentences(base: str) -> set[str]:
    """Every sentence the sources had at BASE, whatever field it stood in: moving a text does not make it new."""
    paths = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", base, *SOURCES], capture_output=True, text=True).stdout.split()
    out: set[str] = set()

    def walk(o):
        if isinstance(o, str):
            out.update(sentences(o))
        elif isinstance(o, (list, dict)):
            for v in (o.values() if isinstance(o, dict) else o):
                walk(v)
    for p in paths:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{base}:{p}"], capture_output=True, text=True)
        if r.returncode == 0 and p.endswith((".json", ".jsonl")):
            walk([json.loads(ln) for ln in r.stdout.splitlines() if ln.strip()] if p.endswith("l") else json.loads(r.stdout))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--base")
    g.add_argument("--dump")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    now = all_fields()
    if a.dump:
        Path(a.dump).write_text("".join(json.dumps({"key": k, "text": t}) + "\n" for k, t in now.items()))
        print(f"{len(now)} prose fields to {a.dump}")
        return 0
    old = base_sentences(a.base) if a.base else set()
    from tools.newworld import place_record
    stands = place_record.kept()        # signed off by the owner, word for word: its hits are only listed
    todo = {k: t for k, t in now.items() if not a.base or any(x not in old for x in sentences(t))}
    lint = _lint()
    rows, hard_n = [], 0
    for k, t in todo.items():
        path, who, field = k.split("|", 2)
        hard, warn = hits(lint, field, t, path.startswith(PLACES))
        if a.base and who in stands:
            hard, warn = [], hard + warn
        hard_n += bool(hard)
        if hard or warn:
            rows.append({"key": k, "hard": hard, "warn": warn, "text": t})
    if a.out:
        Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    if a.base:
        for r in rows:
            if r["hard"]:
                print(f"{r['key']}: {'; '.join(r['hard'])}")
    print(f"prose lint: {len(todo)} field(s) read, {hard_n} with a hard hit, "
          f"{sum(bool(r['warn']) for r in rows)} with warnings to read")
    return 1 if (a.base and hard_n) else 0


if __name__ == "__main__":
    sys.exit(main())
