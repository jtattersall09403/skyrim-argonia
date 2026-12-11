"""A person's sheet: how they differ from their neighbours, in the kinds of difference Morrowind's people show.

The sheet is the person's `personality` row of newworld/sources/people/<place>.json, read by every brief that writes
their lines (talk_place for place talk, quest-write/brief.py for quest lines):

    "personality": {"situation": "a new gang slept in the barge's hold last night and she has the pot on for them",
                    "attitude": "warm", "cares": "feeding the gang; her stall", "register": "plain",
                    "why": "the cook every new gang meets first"}

- situation: what is going on with them at this place now, true of the place record, their trade, household and
  the quests' state; it colours their greeting and their own topics.
- attitude: to a stranger (ATTITUDES); most are civil.
- cares: what they know and care about, through their trade, their people or their trouble.
- register: how they speak (REGISTERS); most are plain. It sets where their replies sit in each kind's range.
- ties (optional): named others of the place, `{"who": name, "how": kin, rival, creditor, friend, someone they
  would send you to or warn you off}`, true to the people source and households; where A speaks of B, B's sheet
  knows it.
- plan (optional): a plan or a complaint the place record gives them.
- runner (optional; every talker of a place whose design's call shows talk of its runner): how they stand toward whoever runs the place (the
  record's influences) and why, from their own faction, backstory, trade, wealth and lot ("proud: her mother sat
  on the council"; "wary: the wardens took her brother's boat at the toll"); a place's people differ in it.
No trait scales, no habits, no pet subjects and no catchphrases: Morrowind's people have none (dialogue-write,
"Who a person is").

    python3 -m tools.argonia_world.personality check [--place P ...]     sheets present and valid, spread
    python3 -m tools.argonia_world.personality lengths [--place P ...]   answer lengths by kind; no sentence over a response
    python3 -m tools.argonia_world.personality gimmicks [--place P ...]  a phrase, opening or closing said as a tic
    python3 -m tools.argonia_world.personality table --place P           the place's sheets
    python3 -m tools.argonia_world.personality lengths|gimmicks --quest F   one quest's lines (a story/data/quest_lines
                                                                           file or a quest code such as mn02)
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PEOPLE = ROOT / "newworld" / "sources" / "people"
TALK = ROOT / "newworld" / "story" / "talk"
QUEST_LINES = ROOT / "story" / "data" / "quest_lines"
ATTITUDES = ["warm", "civil", "curt", "hostile", "grand"]
REGISTERS = ["plain", "careful", "brisk", "arch", "salesman", "official"]
# Where a register's replies sit in a kind's range: brisk toward the short end, careful and arch toward the long.
REGISTER_AIM = {"brisk": "short end", "plain": "middle", "careful": "middle to long end",
                "official": "middle to long end", "arch": "middle to long end", "salesman": "middle, longer on what they sell,"}
GREETS = {"talk.greet-stranger", "talk.greet-friend"}
# Morrowind's words per response by kind of line, median and 90th percentile (voices.md, "Length by kind").
KIND = {"greeting": (6, 11), "local": (26, 70), "directions": (52, 84), "rumour": (36, 72), "service": (23, 74)}
TOPIC_KIND = {"talk.greet-stranger": "greeting", "talk.greet-friend": "greeting", "talk.self": "local",
              "talk.place": "local", "talk.work": "local", "talk.news": "local", "talk.directions": "directions"}
# A response, the piece of an answer shown at once, is whole sentences packed within 120 characters
# (tools/ArgoniaPlugin QuestForm.Pieces, Pack); a sentence over 150 is split across responses at a word boundary.
# Responses in one info: Skyrim's answers to a player-chosen topic or quest line run 1 / 1 / 3 / 4 responses at the
# 10th / 50th / 90th / 99th percentile (docs/research/skyrim/dialogue-measures.md); the 99th is the most one info holds.
MAX_RESPONSES = 4
# A kind is flagged when the median of its replies is under this share of Skyrim's (SKYRIM).
UNDER = 0.6
# Skyrim's words per answer by kind (its responses run 17 words at the median, a directions answer two of them):
# the measure a place's lines are flagged under; Morrowind's is shown beside it, never padded to
SKYRIM = {"greeting": 12, "local": 17, "directions": 34, "rumour": 17, "service": 17}
STOP = set("""a an the and or but if so of to in on at by for from with into is was are were be been am do does did
have has had i me my you your we us our he him his she her it its they them their this that there here then not no
will would can could""".split())


def load(place: str, people: pathlib.Path = PEOPLE) -> list[dict]:
    d = json.loads((people / f"{place}.json").read_text(encoding="utf-8"))
    return [p for p in d["people"] if p.get("status", "alive") == "alive"]


def card(s: dict) -> list[str]:
    return [f"- situation now: {s['situation']}",
            f"- attitude to a stranger: {s['attitude']}",
            f"- knows and cares about: {s['cares']}",
            f"- register: {s['register']}; replies sit at the {REGISTER_AIM[s['register']]} of each kind's length "
            f"(a greeting about {KIND['greeting'][0]} words, a topic {KIND['local'][0]} to {KIND['local'][1]}, "
            f"directions about {KIND['directions'][0]}), in full plain sentences",
            *[f"- tie: {t['who']}: {t['how']}" for t in s.get("ties", [])],
            *([f"- plan or complaint: {s['plan']}"] if s.get("plan") else []),
            *([f"- toward whoever runs the place: {s['runner']}"] if s.get("runner") else []),
            f"- why: {s['why']}"]


def brief_section(sheet: dict | None) -> list[str]:
    if not sheet:
        return ["## Who you are to talk to", "- no sheet yet: stop and ask for one (place-people gives it)", ""]
    return ["## Who you are to talk to (dialogue-write, \"Who a person is\")", *card(sheet), ""]


def tie_faults(people: list[dict], label: str) -> list[str]:
    """Every tie names a person of the place; a tie is known from both ends."""
    names = {p["name"]: p for p in people}
    out = []
    for p in people:
        for t in (p.get("personality") or {}).get("ties", []):
            o = names.get(t.get("who"))
            if o is None:
                out.append(f"{label}: {p['name']}'s tie names {t.get('who')!r}, no one of the place")
            elif not any(x.get("who") == p["name"] for x in (o.get("personality") or {}).get("ties", [])):
                out.append(f"{label}: {p['name']} has a tie to {o['name']}, whose sheet does not know it")
    return out


_PLACED: dict = {}


def _placed(quests: pathlib.Path) -> dict[str, str]:
    """Each cast id a quest's placement names by the formKey `<place>:actor:<person id>`, with that person id (read
    once per folder: the records are large)."""
    if quests not in _PLACED:
        import yaml
        out: dict[str, str] = {}
        for f in sorted(quests.glob("*/*.yaml")):
            text = f.read_text(encoding="utf-8")
            if ":actor:" not in text:
                continue
            for pl in (yaml.safe_load(text) or {}).get("placements") or []:
                if isinstance(pl, dict) and ":actor:" in str(pl.get("formKey") or "") and pl.get("ref"):
                    out.setdefault(pl["ref"], str(pl["formKey"]).split(":actor:", 1)[1])
        _PLACED[quests] = out
    return _PLACED[quests]


def source_row(cast_id: str, people: pathlib.Path = PEOPLE, quests: pathlib.Path | None = None) -> dict | None:
    """The people-source row of the place person cast as `cast_id` (a quest record's cast id): the row whose `cast`
    key is it, else the row a quest's placement of that cast id names by its formKey `<place>:actor:<person id>`."""
    rows = {}
    for f in sorted(people.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for p in d.get("people", []) if isinstance(d, dict) else []:
            rows[p["id"]] = p
            if p.get("cast") == cast_id:
                return p
    row_id = _placed(quests or ROOT / "newworld" / "story" / "quests").get(cast_id)
    return rows.get(row_id) if row_id else None
    return None


def by_cast(cast_id: str, people: pathlib.Path = PEOPLE, quests: pathlib.Path | None = None) -> dict | None:
    """The sheet of the place person cast as `cast_id` (a quest record's cast id), or None."""
    row = source_row(cast_id, people, quests)
    return (row or {}).get("personality") or None


def of_persona(cast: dict) -> dict | None:
    """The sheet a quest record gives a person no place's people source holds (a quest-only person, such as a
    prisoner the quest places): the `personality` of their cast `persona`, the same keys as a place person's."""
    return (cast.get("persona") or {}).get("personality") or None


def quest_cast(code: str) -> list[dict]:
    """A quest record's cast rows (newworld/story/quests/<line>/<code>.yaml)."""
    import yaml
    f = next(iter(sorted((ROOT / "newworld" / "story" / "quests").glob(f"*/{code.lower().rsplit('.', 1)[-1]}.yaml"))), None)
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("cast", []) if f else []


def pool_members(place: str, talk: pathlib.Path = TALK) -> set[str]:
    """A city's people who speak by pools (talk-write): their own file holds only greetings and talk.self, and a pool
    (`_<faction>.tsv`) answers the rest; their greetings are short and situational, and they need no sheet."""
    if not any(f.stem.startswith("_") and f.stem != "_place" for f in files(place, talk)):
        return set()
    return {f.stem for f in files(place, talk) if not f.stem.startswith("_")
            and set(replies(f)) <= GREETS | {"talk.self"}}


def sheet_faults(p: dict) -> list[str]:
    s = p.get("personality")
    if not s:
        return [f"{p['id']}: no sheet"]
    out = [f"{p['id']}: {k} is empty" for k in ("situation", "cares", "why") if not s.get(k)]
    if s.get("attitude") not in ATTITUDES:
        out.append(f"{p['id']}: attitude {s.get('attitude')!r} is not one of {ATTITUDES}")
    if s.get("register") not in REGISTERS:
        out.append(f"{p['id']}: register {s.get('register')!r} is not one of {REGISTERS}")
    extra = set(s) - {"situation", "attitude", "cares", "register", "why", "ties", "plan", "runner"}
    ties = s.get("ties", [])
    if not isinstance(ties, list) or any(not isinstance(t, dict) or set(t) != {"who", "how"} for t in ties):
        out.append(f"{p['id']}: ties is a list of {{who, how}}, no other key")
    if extra:
        out.append(f"{p['id']}: the sheet holds {sorted(extra)}: no traits, habits or pet subjects")
    return out


def spread_faults(people: list[dict], label: str) -> list[str]:
    """Over eight or more people: most are civil and most speak plain, as Morrowind's do."""
    ss = [p["personality"] for p in people if p.get("personality")]
    if len(ss) < 8:
        return []
    out = []
    civil = sum(s["attitude"] == "civil" for s in ss) / len(ss)
    plain = sum(s["register"] == "plain" for s in ss) / len(ss)
    if civil < 0.4:
        out.append(f"{label}: {civil:.0%} civil (most people are civil: at least 40%)")
    if plain < 0.5:
        out.append(f"{label}: {plain:.0%} plain (most people speak plain: at least 50%)")
    return out


HEARING_GATE = re.compile(r"stage:ARG_SC_\w+:20")


def replies(path: pathlib.Path) -> dict[str, str]:
    by: dict[str, list[str]] = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if "\t" in ln:
            t, x, *g = ln.split("\t", 2)   # a third column gates the answer: its own row of the topic
            if g and HEARING_GATE.fullmatch(g[0].strip()):
                continue    # a hearing's told answer, the answer as it stood with the outcome first (echoes.HEARING_GATE)
            by.setdefault(t.strip() + (f" [{g[0].strip()}]" if g and g[0].strip() else ""), []).append(x.strip())
    return {t: " ".join(xs) for t, xs in by.items()}


def rows(path: pathlib.Path) -> dict[str, list[str]]:
    by: dict[str, list[str]] = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if "\t" in ln:
            t, x, *g = ln.split("\t", 2)   # a third column gates the answer: its own row of the topic
            if g and HEARING_GATE.fullmatch(g[0].strip()):
                continue    # a hearing's told answer, the answer as it stood with the outcome first (echoes.HEARING_GATE)
            by.setdefault(t.strip() + (f" [{g[0].strip()}]" if g and g[0].strip() else ""), []).append(x.strip())
    return by


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z']+", text)


def files(place: str, talk: pathlib.Path = TALK) -> list[pathlib.Path]:
    return [f for f in sorted((talk / place).glob("*.tsv")) if not f.name.endswith(".rumours.tsv")]


def quest_files(arg: str | None = None, quest_lines: pathlib.Path = QUEST_LINES) -> list[pathlib.Path]:
    """Quest-line files: the named file, or the quest code's file (mn02), or every file."""
    if arg:
        p = pathlib.Path(arg)
        return [p if p.exists() else quest_lines / f"{arg.lower().rsplit('.', 1)[-1]}.json"]
    return sorted(quest_lines.glob("*.json"))


def quest_rows(path: pathlib.Path) -> dict[str, dict[str, list[str]]]:
    """A quest-lines file as the place-talk readers see a place: per speaker, topic id -> responses (each info's,
    in order). The same functions then read both."""
    out: dict[str, dict[str, list[str]]] = {}
    for t, d in json.loads(path.read_text(encoding="utf-8")).items():
        for info in d.get("infos", []):
            out.setdefault(d.get("speaker") or "?", {}).setdefault(t, []).extend(info.get("lines", []))
    return out


def quest_replies(path: pathlib.Path) -> dict[str, dict[str, str]]:
    return {who: {t: " ".join(xs) for t, xs in rs.items()} for who, rs in quest_rows(path).items()}


def too_many_responses(name: str, path: pathlib.Path) -> list[str]:
    """An info of more than MAX_RESPONSES responses: Skyrim's 99th percentile for a topic or quest line answer."""
    return [f"{name} {t}: {len(i.get('lines', []))} responses in one info (Skyrim's answers hold at most "
            f"{MAX_RESPONSES}): cut it, or chain it to a follow-on player line as Skyrim does"
            for t, d in json.loads(path.read_text(encoding="utf-8")).items() for i in d.get("infos", [])
            if len(i.get("lines", [])) > MAX_RESPONSES]


def lengths(place: str, talk: pathlib.Path = TALK) -> tuple[dict[str, list[int]], list[str]]:
    """Words per reply by kind over a place, and a flag per kind whose median sits under Skyrim's measure."""
    by: dict[str, list[int]] = {}
    for f in files(place, talk):
        for t, x in replies(f).items():
            if t in TOPIC_KIND:
                by.setdefault(TOPIC_KIND[t], []).append(len(words(x)))
    flags = [f"{place}: {k} replies run {statistics.median(v):.0f} words (Skyrim {SKYRIM[k]}, Morrowind {KIND[k][0]})"
             for k, v in by.items() if statistics.median(v) < UNDER * SKYRIM[k]]
    return by, flags


def frame(text: str, names: frozenset = frozenset()) -> str:
    """A sentence's frame: its first three words, each run of names (capitalised words after the first) as N."""
    out: list[str] = []
    for i, x in enumerate(words(text)):
        tok = "N" if (i and x[0].isupper() and x != "I") or (i == 0 and x in names) else x.lower()
        if not (tok == "N" and out and out[-1] == "N"):
            out.append(tok)
        if len(out) == 3:
            break
    return " ".join(out)


def frames(name: str, rows: dict[str, list[str]], names: frozenset = frozenset()) -> list[str]:
    """One answer built of one shape: two sentences of a topic's responses with the same frame."""
    out = []
    for t, xs in rows.items():
        seen: dict[str, int] = {}
        for x in xs:
            for sen in re.split(r"(?<=[.!?])\s+", x):
                if len(words(sen)) >= 3:
                    f = frame(sen, names)
                    seen[f] = seen.get(f, 0) + 1
        out += [f"{name} {t}: {n} sentences open '{f} ...'" for f, n in seen.items() if n > 1]
    return out


def gimmicks(name: str, by: dict[str, str]) -> list[str]:
    """A tic, beyond the greetings: one two-word opening or closing in two or more of a speaker's replies, or one
    three-word phrase (not glue, not a name) in three or more. Morrowind's speakers open or close at most about one
    reply in six alike; what recurs more in their lines is their topic's own words (a place, a faction), never a tic."""
    out = []
    seen: dict[str, set[str]] = {}
    phrases: dict[str, set[str]] = {}
    for t, x in by.items():
        if t in GREETS:
            continue
        raw = words(x)
        w = [y.lower() for y in raw]
        for i in range(len(w) - 2):
            g = w[i:i + 3]
            if sum(y not in STOP for y in g) >= 2 and not any(y[0].isupper() for y in raw[i + 1:i + 3]):
                phrases.setdefault(" ".join(g), set()).add(t)
        for kind, g, r in (("opening", w[:2], raw[:2]), ("closing", w[-2:], raw[-2:])):
            if len(g) == 2 and not any(y[0].isupper() and y != "I" for y in r[1:] if kind == "opening") \
                    and not any(y[0].isupper() and y != "I" for y in r if kind == "closing"):
                seen.setdefault(f"{kind}: {' '.join(g)}", set()).add(t)
    seen.update({k: ts for k, ts in phrases.items() if len(ts) > 2})
    for k, ts in sorted(seen.items()):
        if len(ts) > 1:
            out.append(f"{name}: '{k}' in {len(ts)} replies ({', '.join(sorted(ts))})")
    return out


ASK_CLOSE = re.compile(r"\b[Aa]sk\s+(?:the\s+)?([A-Z][\w'-]*)[^.!?]*[.!?]?\s*$")
ASK_MOST = 2


def referrals(place: str, by: dict[str, dict[str, str]]) -> list[str]:
    """An "ask X" closing across a place: a reply (beyond the greetings) whose last sentence sends the player to
    someone. A place may close at most two replies so, where a player would otherwise be stuck."""
    hits = [f"{who} {t} (ask {m.group(1)})" for who, rs in sorted(by.items()) for t, x in rs.items()
            if t not in GREETS and (m := ASK_CLOSE.search(x))]
    return [f"{place}: {len(hits)} replies close by sending the player to ask someone: {'; '.join(hits)}"] \
        if len(hits) > ASK_MOST else []


def place_names() -> frozenset:
    """Every word of the new world's place names, for telling a name at a sentence's head."""
    from tools.argonia_world import db
    w = db.open(ROOT / "newworld")
    return frozenset(x for r in w.query("SELECT name FROM place WHERE name IS NOT NULL") for x in words(r["name"]))


def places(talk: pathlib.Path = TALK) -> list[str]:
    return sorted(d.name for d in talk.iterdir() if d.is_dir())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "lengths", "gimmicks", "table"])
    ap.add_argument("--place", action="append")
    ap.add_argument("--quest", help="read quest lines (a story/data/quest_lines file or quest code) in place of place talk")
    a = ap.parse_args()
    ps = a.place or ([] if a.quest else places())
    faults: list[str] = []
    if a.cmd == "table":
        for pl in ps:
            print("| person | situation | attitude | cares | register |\n|---|---|---|---|---|")
            for p in load(pl):
                s = p.get("personality") or {}
                print(f"| {p['name']} | {s.get('situation', '?')} | {s.get('attitude', '?')} | {s.get('cares', '?')} | "
                      f"{s.get('register', '?')} |")
        return 0
    if a.cmd == "check":
        every = []
        for pl in ps:
            people = load(pl)
            every += people
            pooled = pool_members(pl)
            for p in people:
                if p["id"] not in pooled:
                    faults += sheet_faults(p)
            faults += spread_faults(people, pl) + tie_faults(people, pl)
        if not a.place and not a.quest:
            faults += spread_faults(every, "all places")
        if a.quest:     # the quest's cast: each a place person with a sheet, or a quest-only person whose persona has one
            for c in quest_cast(a.quest):
                if by_cast(c["id"]) is None:
                    faults += sheet_faults({"id": c["id"], "personality": of_persona(c)})
    elif a.cmd == "lengths" and a.quest:
        for f in quest_files(a.quest):
            by: dict[str, list[int]] = {}
            for who, rs in quest_replies(f).items():
                for t, x in rs.items():
                    by.setdefault(TOPIC_KIND.get(t, "local"), []).append(len(words(x)))
            for k, v in sorted(by.items()):
                print(f"{f.stem} | {k} | median {statistics.median(v):.0f} | p90 {sorted(v)[int(0.9 * (len(v) - 1))]} | "
                      f"Morrowind {KIND[k][0]} / {KIND[k][1]} | n {len(v)}")
            faults += too_many_responses(f.stem, f)
    elif a.cmd == "gimmicks" and a.quest:
        for f in quest_files(a.quest):
            rows_by = quest_rows(f)
            known = frozenset(w for pl in places() for p in load(pl) for w in words(p["name"])) | place_names()
            for who, rs in rows_by.items():
                faults += gimmicks(who, {t: " ".join(xs) for t, xs in rs.items()}) + frames(who, rs, known)
    elif a.cmd == "lengths":
        for pl in ps:
            by, flags = lengths(pl)
            for k, v in sorted(by.items()):
                print(f"{pl} | {k} | median {statistics.median(v):.0f} | p90 {sorted(v)[int(0.9 * (len(v) - 1))]} | "
                      f"Morrowind {KIND[k][0]} / {KIND[k][1]} | n {len(v)}")
            for x in flags:
                print("FLAG " + x)
    else:
        known = frozenset(w for pl in places() for p in load(pl) for w in words(p["name"])) | place_names()
        for pl in ps:
            names = {p["id"]: p["name"] for p in load(pl)}
            for f in files(pl):
                faults += gimmicks(names.get(f.stem, f.stem), replies(f)) + frames(names.get(f.stem, f.stem), rows(f), known)
            faults += referrals(pl, {names.get(f.stem, f.stem): replies(f) for f in files(pl)})
    for x in faults:
        print("FAIL " + x)
    print(f"personality {a.cmd}: {len(faults)} fault(s)")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
