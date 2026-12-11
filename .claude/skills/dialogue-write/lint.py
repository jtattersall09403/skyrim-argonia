#!/usr/bin/env python3
"""Flag banned constructions in dialogue lines (bans.yaml next to this file).

Usage: python3 lint.py LINES.txt --race argonian
LINES.txt holds one line of dialogue per row; blank rows and rows starting with # are skipped.
Prints one row per hit (line number, ban id, matched text) and every `review` ban id to check by hand.
A ban with `detect: subject-act` is built from its `subjects` and `acts` lists: a determiner (the, our, a name's...),
an optional modifier, an inanimate subject, optional auxiliaries, then a person's act in any tense (B01, personification).
A ban with `detect: butting-nouns` (B25) is found by butting.py: its hard tier fails, its soft tier is a warning.
A ban with `severity: warn` is printed as a warning and never fails the run. A ban with `max_per_file: N` fails only
when it hits more than N times in the file (one person's lines: B11's warm address); with `severity: warn` too it
only warns (B19, "I'm to" in one quest record's journal text).
A ban with `scope: owner-facing` (B28, process words) applies only with --owner-facing; owner_inbox.py runs the
linter that way on every issue post and comment body, printing the warnings before it posts. A ban with
`scope: record` (B39 to B41) applies only with --record: place, region and culture records
(tools/newworld/prose_lint.py runs it on every changed record row).
The linter catches only mechanical faults; personification, figurative hold and keep, butting and the rest of the
rules are judged by a reader agent (the text-review skill), never by this code.
Exit code 1 when any other regex ban hits, 0 when none does, 2 on a usage error. The speaker's race is required
(any case): a missing or misspelt race used to skip the race bans silently and pass a line that breaks them.
"""
import argparse
import functools
import pathlib
import re
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import butting  # noqa: E402

BANS = pathlib.Path(__file__).with_name("bans.yaml")
RACES = ["argonian", "breton", "dunmer", "altmer", "imperial", "khajiit", "nord", "orc", "redguard", "bosmer"]


DET = r"(?:[Tt]he|[Tt]his|[Tt]hat|[Tt]hese|[Tt]hose|[Oo]ur|[Mm]y|[Yy]our|[Hh]is|[Hh]er|[Tt]heir|[Ii]ts|[Ee]very|[Ee]ach|[Nn]o|[A-Z][a-z]+(?:-[A-Z]?[a-z]+)*'s)"
NEG = r"(?:n't| not| never| already| still| always| only| just| even)?\s+"
ADV = r"(?:(?:never|always|already|still|only|just|even|also|now)\s+)?"
AUX = rf"(?:(?:will|would|can|could|must|may|might|shall|should|does|did|do|has|had|have){NEG})?{ADV}"
BE = rf"(?:is|was|are|were){NEG}{ADV}"  # only before an -ing act: "is kept" is a passive, not personification


KINDS = ("spoken", "prompt", "journal")


def matches(ban: dict, row: str, kind: str = "spoken") -> list[tuple[str, str]]:
    """Every hit of a ban in one row, as (matched text, tier): a regex ban hits "hard", a butting-nouns ban by tier.
    A ban with `kinds` applies only to those kinds of text (B74: spoken); a ban with `exempt` ignores the spans it matches."""
    if kind not in KINDS + ("record",) or kind not in ban.get("kinds", [kind]):
        return []
    if ban.get("exempt"):
        row = re.sub(ban["exempt"], lambda m: " " * len(m.group(0)), row)
    if ban["detect"] == "butting-nouns":
        return [(text, tier) for _s, _e, text, tier in butting.find(row)]
    return [(m.group(0), "hard") for m in re.finditer(pattern(ban), row)]


def pattern(ban: dict) -> str:
    """The regex for a ban: its `detect` string, or one built from `subjects` and `acts` for `detect: subject-act`."""
    if ban["detect"] != "subject-act":
        return ban["detect"]
    subjects = "|".join(sorted(ban["subjects"], key=len, reverse=True))
    forms = sorted({f for a in ban["acts"] for f in a.split()}, key=len, reverse=True)
    acts = "|".join(forms)
    ing = "|".join(f for f in forms if f.endswith("ing"))
    # a noun compound ("night watch"), the idiom "takes its name" and a participle naming something ("called the Hist") are not acts
    skip = r"(?!(?:night|day)\s+watch\b)"
    tail = r"(?!\s+(?:its|his|her|their)\s+name\b|(?:(?<=called)|(?<=named))\s+(?:the|an?|[A-Z]))"
    # a noun after a preposition ("the people at the lodge talk") is not the subject
    after_prep = "".join(rf"(?<!\b{p}\s)" for p in ("at", "in", "on", "of", "to", "by", "for", "from", "with", "near", "into", "past"))
    return rf"{after_prep}\b{DET}\s+{skip}(?:[a-z]+(?:-[a-z]+)?\s+)?(?:{subjects})\s+(?:{BE}(?:{ing})|{AUX}(?:{acts}))\b{tail}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("lines")
    ap.add_argument("--owner-facing", action="store_true", help="also apply the bans with scope: owner-facing (B28)")
    ap.add_argument("--record", action="store_true", help="also apply the bans with scope: record (B39 to B41)")
    ap.add_argument("--kind", default="spoken", choices=KINDS, help="kind of text in LINES: spoken, a player prompt or a journal text")
    ap.add_argument("--race", required=True, type=str.lower, choices=RACES, help="speaker race, for bans with appliesTo")
    args = ap.parse_args()

    bans = [b for b in yaml.safe_load(BANS.read_text())
            if (b.get("appliesTo") is None or args.race in [r.lower() for r in b["appliesTo"]])
            and (b.get("scope") != "owner-facing" or args.owner_facing)
            and (b.get("scope") != "record" or args.record)]
    rows = pathlib.Path(args.lines).read_text().splitlines()
    hits = warns = 0
    counted: dict[str, list] = {}
    for n, row in enumerate(rows, 1):
        if not row.strip() or row.lstrip().startswith("#"):
            continue
        # a lines file's row is `<topic>\t<text>`: only the text is a line, never the topic's id
        if "\t" in row and " " not in row.split("\t", 1)[0].strip():
            row = row.split("\t", 1)[1]
        for b in bans:
            if b["detect"] == "review":
                continue
            for text, tier in matches(b, row, args.kind):
                if b.get("max_per_file") is not None:
                    counted.setdefault(b["id"], []).append((n, text))
                elif b.get("severity") == "warn" or tier == "soft":
                    print(f"{n}: warn {b['id']}: {text!r}")
                    warns += 1
                else:
                    print(f"{n}: {b['id']}: {text!r}")
                    hits += 1
    for b in bans:
        got = counted.get(b["id"], [])
        if len(got) > b.get("max_per_file", len(got)):
            warn = b.get("severity") == "warn"
            print(f"{'warn ' if warn else ''}{b['id']}: {len(got)} in the file, at most {b['max_per_file']}: {got}")
            warns += warn
            hits += not warn
    review = [b["id"] for b in bans if b["detect"] == "review" or b.get("severity") == "warn"]
    print(f"{hits} regex hits, {warns} warnings; review by hand: {', '.join(review)}")
    return 1 if hits else 0


def store_lines(root: pathlib.Path):
    """Every reviewable line of the stores as (where, kind, text): talk tsv text, quest_lines lines and prompts, scene lines."""
    import json
    for f in sorted(root.glob("newworld/story/talk/**/*.tsv")):
        for n, row in enumerate(f.read_text().split("\n"), 1):
            c = row.split("\t")
            if len(c) >= 2:
                yield f"{f.relative_to(root)}:{n}", "spoken", c[1]
    for f in sorted(root.glob("story/data/quest_lines/*.json")):
        for topic, v in json.loads(f.read_text()).items():
            for i in v.get("infos", []):
                if isinstance(i.get("prompt"), str):
                    yield f"{f.name}:{topic}", "prompt", i["prompt"]
                for t in i.get("lines", []):
                    yield f"{f.name}:{topic}", "spoken", t
    for f in sorted(root.glob("newworld/story/scenes/*.yaml")):
        for sc in yaml.safe_load(f.read_text()).get("scenes", []):
            for _speaker, t in sc.get("lines", []):
                yield f"{f.name}:{sc['id']}", "spoken", t


@functools.lru_cache(maxsize=1)
def _bans() -> list[dict]:
    return yaml.safe_load(BANS.read_text())


def record_hits(text: str) -> tuple[list[str], list[str]]:
    """One record field's (hard hits, warnings), as an Argonian record with the record-scoped bans: a capped ban
    counts within the field."""
    hard, warn = [], []
    row = text.replace("\n", " ")
    for b in _bans():
        if b["detect"] == "review" or b.get("scope") == "owner-facing" \
                or (b.get("appliesTo") is not None and "argonian" not in [r.lower() for r in b["appliesTo"]]):
            continue
        got = matches(b, row, "record")
        if b.get("max_per_file") is not None:
            got = got if len(got) > b["max_per_file"] else []
        for m, tier in got:
            # B27 fails only in the game's text: in a record it is a warning
            soft = b.get("severity") == "warn" or tier == "soft" or b["id"].startswith("B27")
            (warn if soft else hard).append(f"{b['id']}: {m!r}")
    return hard, warn


def owner_text_warnings(text: str) -> list[str]:
    """Warnings (B27 names-as-saying, B28 process words) for a text the owner will read; never blocks."""
    out = []
    for b in yaml.safe_load(BANS.read_text()):
        if b["id"].startswith(("B27", "B28")):
            out += [f"warn {b['id']}: {m!r}" for m, _t in matches(b, text.replace("\n", " "))]
    return out


if __name__ == "__main__":
    sys.exit(main())
