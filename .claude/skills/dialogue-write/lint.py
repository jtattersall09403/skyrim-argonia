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
(tools/newworld/prose_lint.py runs it on every changed record row). A ban with `scope: set` (B42, comma and "and"; B06 contractions, B76 address, B77 nobody) is
not a per-line ban: `lint.py --set TREE` counts its hits per speaker over every store and the share of speakers using it
per place and per quest (see set_report). `lint.py --phrases TREE --group G` fails a four-word run of
distinctive words that three or more speakers of one place or quest file say (B70; see phrase_report).
The linter catches only mechanical faults; personification, figurative hold and keep, butting and the rest of the
rules are judged by the writer as it writes (dialogue-write sections 4 and 6), never by this code.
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
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from tools.argonia_world.old_lines import BASELINE, is_old, line_key  # noqa: E402  lines on main before 2026-12-20 are never judged


def write_baseline(root: pathlib.Path) -> int:
    """The keys of every line the stores hold now (talk, quest lines and prompts, scenes): run once, on 2026-12-20."""
    keys = {line_key(t) for _w, _k, t in store_lines(root)}
    # the checks that read a topic's rows joined (personality gimmicks, lengths) look a joined answer up too
    from tools.argonia_world import personality
    for f in sorted(root.glob("newworld/story/talk/*/*.tsv")):
        keys |= {line_key(x) for x in personality.replies(f).values()}
    for f in sorted(root.glob("story/data/quest_lines/*.json")):
        keys |= {line_key(" ".join(xs)) for rs in personality.quest_rows(f).values() for xs in rs.values()}
    keys = sorted(keys)
    BASELINE.write_text("\n".join(keys) + "\n")
    return len(keys)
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
    ap.add_argument("lines", nargs="?")
    ap.add_argument("--set", metavar="TREE", help="run the set rules (scope: set bans) over every store under TREE")
    ap.add_argument("--phrases", metavar="TREE", help="fail a distinctive four-word run said by three or more speakers of --group")
    ap.add_argument("--write-baseline", metavar="TREE", help="list every line the stores hold now as old (run once)")
    ap.add_argument("--group", help="with --phrases: the place id or quest-lines file stem")
    ap.add_argument("--owner-facing", action="store_true", help="also apply the bans with scope: owner-facing (B28)")
    ap.add_argument("--record", action="store_true", help="also apply the bans with scope: record (B39 to B41)")
    ap.add_argument("--kind", default="spoken", choices=KINDS, help="kind of text in LINES: spoken, a player prompt or a journal text")
    ap.add_argument("--race", type=str.lower, choices=RACES, help="speaker race, for bans with appliesTo")
    args = ap.parse_args()
    if args.write_baseline:
        print(f"{write_baseline(pathlib.Path(args.write_baseline))} line keys written to {BASELINE.name}")
        return 0
    if args.set:
        return set_main(pathlib.Path(args.set))
    if args.phrases:
        if not args.group:
            ap.error("--phrases needs --group")
        return phrase_main(pathlib.Path(args.phrases), args.group)
    if not args.lines:
        ap.error("LINES or --set TREE is required")
    if not args.race:
        ap.error("--race is required")

    bans = [b for b in yaml.safe_load(BANS.read_text())
            if (b.get("appliesTo") is None or args.race in [r.lower() for r in b["appliesTo"]])
            and (b.get("scope") != "owner-facing" or args.owner_facing)
            and (b.get("scope") != "record" or args.record) and b.get("scope") != "set"]
    rows = pathlib.Path(args.lines).read_text().splitlines()
    hits = warns = 0
    counted: dict[str, list] = {}
    for n, row in enumerate(rows, 1):
        if not row.strip() or row.lstrip().startswith("#"):
            continue
        # a lines file's row is `<topic>\t<text>`: only the text is a line, never the topic's id
        if "\t" in row and " " not in row.split("\t", 1)[0].strip():
            row = row.split("\t", 1)[1]
        if is_old(row):
            continue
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


def speaker_rows(root: pathlib.Path):
    """Every spoken line of the stores as (group, speaker, topic, text): a place's talk tsv is one person's file (the
    speaker is its file stem, the topic its first column); the shared files (_place, _guard, _household) have no one
    speaker and are left out; a quest_lines topic carries its speaker; a scene line carries its speaker and the scene's
    id as topic. The group is the place, or the quest file."""
    import json
    for f in sorted(root.glob("newworld/story/talk/*/*.tsv")):
        if f.name.startswith("_"):
            continue
        for row in f.read_text().split("\n"):
            c = row.split("\t")
            if len(c) >= 2:
                yield f.parent.name, f.stem, c[0], c[1]
    for f in sorted(root.glob("story/data/quest_lines/*.json")):
        for topic, v in json.loads(f.read_text()).items():
            for i in v.get("infos", []):
                for t in i.get("lines", []):
                    yield f.stem, v.get("speaker", "?"), topic, t
    for f in sorted(root.glob("newworld/story/scenes/*.yaml")):
        place = yaml.safe_load(f.read_text())
        for sc in place.get("scenes", []):
            for speaker, t in sc.get("lines", []):
                yield place.get("place", f.stem), speaker, str(sc.get("id", "")), t


def speaker_lines(root: pathlib.Path):
    """speaker_rows without the topic: (group, speaker, text)."""
    for group, speaker, _topic, text in speaker_rows(root):
        yield group, speaker, text


def formal_speakers(root: pathlib.Path) -> set[str]:
    """Ids of the people whose row in newworld/places/*/people.jsonl carries `register: formal`."""
    import json
    out = set()
    for f in sorted(root.glob("newworld/places/*/people*.jsonl")):
        for row in f.read_text().splitlines():
            if row.strip():
                try:
                    r = json.loads(row)
                except ValueError:
                    continue
                if r.get("register") == "formal":
                    out.add(r.get("id"))
    return out


def is_greeting(topic: str) -> bool:
    return any(w in topic.lower() for w in ("greet", "hello"))


SET_MAX_PER_PERSON = 1
SET_MAX_SHARE = 1 / 3


def set_findings(root: pathlib.Path) -> tuple[dict, list[str], list[str]]:
    """Run the scope: set bans over every store. Returns ({ban id: {speaker: count}}, failures, warnings).
    A counting ban (B42, B77) fails a person with more than SET_MAX_PER_PERSON uses across all their lines, and a place
    or quest when more than SET_MAX_SHARE of the speakers it holds use the construction at all. A ban with
    `set_rule: contractions` (B06) warns for each speaker with no hit in the whole set who is not formal; one with
    `set_rule: address-outside-greeting` (B76) fails each hit in a line whose topic is not a greeting."""
    bans = [b for b in _bans() if b.get("scope") == "set"]
    counts: dict[str, dict[str, int]] = {b["id"]: {} for b in bans}
    groups: dict[str, dict[str, set]] = {}
    speakers: set[str] = set()
    fails, warns = [], []
    for group, speaker, topic, text in speaker_rows(root):
        if is_old(text):
            continue
        groups.setdefault(group, {}).setdefault(speaker, set())
        speakers.add(speaker)
        for b in bans:
            n = len(matches(b, text))
            if b.get("set_rule") == "address-outside-greeting":
                if n and not is_greeting(topic):
                    counts[b["id"]][speaker] = counts[b["id"]].get(speaker, 0) + n
                    fails.append(f"{b['id']}: {speaker} in {topic}: {text!r}")
            elif n:
                counts[b["id"]][speaker] = counts[b["id"]].get(speaker, 0) + n
                groups[group][speaker].add(b["id"])
    formal = formal_speakers(root)
    for b in bans:
        rule = b.get("set_rule")
        if rule == "contractions":
            for s in sorted(speakers - set(counts[b["id"]]) - formal):
                warns.append(f"warn {b['id']}: {s} has no contraction in their whole set and is not register: formal")
        elif rule is None:
            for speaker, n in sorted(counts[b["id"]].items()):
                if n > SET_MAX_PER_PERSON:
                    fails.append(f"{b['id']}: {speaker} uses it {n} times, at most {SET_MAX_PER_PERSON}")
            for group, people in sorted(groups.items()):
                users = sum(1 for ids in people.values() if b["id"] in ids)
                if people and users / len(people) > SET_MAX_SHARE:
                    fails.append(f"{b['id']}: {group}: {users} of {len(people)} speakers use it, at most one in three")
    return counts, fails, warns


def set_report(root: pathlib.Path) -> tuple[dict, list[str]]:
    counts, fails, _warns = set_findings(root)
    return counts, fails


def set_main(root: pathlib.Path) -> int:
    counts, fails, warns = set_findings(root)
    for ban, per in counts.items():
        print(f"{ban}: " + ", ".join(f"{s}={n}" for s, n in sorted(per.items())))
    for f in fails + warns:
        print(f)
    print(f"{len(fails)} set failures, {len(warns)} set warnings")
    return 1 if fails else 0


# Words too common for a run of them to be distinctive: a run needs PHRASE_MIN_RARE words outside this set.
COMMON = set("""a an the and or but if of to in on at by for from with into onto over under up down out off as is are was
were be been being am it its it's this that these those there here then than so not no nor do does did done have has
had having i me my mine you your yours he him his she her hers we us our ours they them their theirs who whom whose
what which when where why how all any some one two can could will would shall should may might must just only also
very more most much many few each every other such own same too again once now still yet ever never always about
after before because while until through between against during without within along across behind beyond near
past round around away back here's that's there's i'm i'll i've i'd you're you'll he's she's we're they're don't
doesn't didn't isn't aren't wasn't weren't won't can't couldn't wouldn't shouldn't let let's go goes went come
comes came get gets got say says said tell tells told know knows knew see sees saw make makes made take takes took
give gives gave ask asks asked""".split())
PHRASE_N = 4
PHRASE_SPEAKERS = 3
PHRASE_MIN_RARE = 2


def _runs(text: str) -> set[tuple[str, ...]]:
    """The distinctive four-word runs of one line: no word capitalised past a sentence's first (a name), at least
    PHRASE_MIN_RARE words outside COMMON."""
    out = set()
    for sent in re.split(r"(?<=[.!?;:])\s+", text):
        toks = re.findall(r"[A-Za-z][A-Za-z'-]*", sent)
        for i in range(len(toks) - PHRASE_N + 1):
            run = toks[i:i + PHRASE_N]
            if any(w[0].isupper() and (i + k) > 0 and w != "I" for k, w in enumerate(run)):
                continue
            low = tuple(w.lower() for w in run)
            if sum(1 for w in low if w not in COMMON) >= PHRASE_MIN_RARE:
                out.add(low)
    return out


# Topics whose answers point at the place's own landmarks and doors, which every teller names the same way.
PHRASE_SKIP = ("talk.directions", "talk.services", "talk.name:")


def _phrase_lines(root: pathlib.Path):
    """(group, speaker, topic, text) for every spoken line: a person's talk file by its topic, the shared files
    (_place, _guard, _household) each as one speaker, quest lines and scene lines by speaker."""
    import json
    for f in sorted(root.glob("newworld/story/talk/*/*.tsv")):
        for row in f.read_text().split("\n"):
            c = row.split("\t")
            if len(c) >= 2:
                yield f.parent.name, f.stem.removesuffix(".rumours"), c[0], c[1]
    for f in sorted(root.glob("story/data/quest_lines/*.json")):
        for topic, v in json.loads(f.read_text()).items():
            for i in v.get("infos", []):
                for t in i.get("lines", []):
                    yield f.stem, v.get("speaker", "?"), topic, t
    for f in sorted(root.glob("newworld/story/scenes/*.yaml")):
        place = yaml.safe_load(f.read_text())
        for sc in place.get("scenes", []):
            for speaker, t in sc.get("lines", []):
                yield place.get("place", f.stem), speaker, "scene", t


def phrase_report(root: pathlib.Path, group: str) -> list[str]:
    """B70 as far as code can count it: each distinctive four-word run said by PHRASE_SPEAKERS or more speakers of the
    group (a place's talk files, a quest's lines, a place's scenes), with who says it."""
    who: dict[tuple, set] = {}
    new: set[tuple] = set()   # runs a line written after the 2026-12-20 ruling says: only these are judged
    for g, speaker, topic, text in _phrase_lines(root):
        if g != group or topic.startswith(PHRASE_SKIP):
            continue
        old = is_old(text)
        for run in _runs(text):
            who.setdefault(run, set()).add(speaker)
            if not old:
                new.add(run)
    return [f"B70-distinct-phrases: '{' '.join(r)}' said by {len(s)} speakers: {', '.join(sorted(s))}"
            for r, s in sorted(who.items()) if len(s) >= PHRASE_SPEAKERS and r in new]


def phrase_main(root: pathlib.Path, group: str) -> int:
    fails = phrase_report(root, group)
    for f in fails:
        print(f)
    print(f"{len(fails)} shared phrases in {group}")
    return 1 if fails else 0


@functools.lru_cache(maxsize=1)
def _bans() -> list[dict]:
    return yaml.safe_load(BANS.read_text())


def record_hits(text: str) -> tuple[list[str], list[str]]:
    """One record field's (hard hits, warnings), as an Argonian record with the record-scoped bans: a capped ban
    counts within the field."""
    hard, warn = [], []
    row = text.replace("\n", " ")
    for b in _bans():
        if b["detect"] == "review" or b.get("scope") in ("owner-facing", "set") \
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
