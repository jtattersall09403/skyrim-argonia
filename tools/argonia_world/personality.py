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
No trait scales, no habits, no pet subjects and no catchphrases: Morrowind's people have none (dialogue-write,
"Who a person is").

    python3 -m tools.argonia_world.personality check [--place P ...]     sheets present and valid, spread
    python3 -m tools.argonia_world.personality lengths [--place P ...]   answer lengths by kind; no sentence over a response
    python3 -m tools.argonia_world.personality gimmicks [--place P ...]  a phrase, opening or closing said as a tic
    python3 -m tools.argonia_world.personality table --place P           the place's sheets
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
# A response, the piece of an answer shown at once, is cut at sentence ends to at most PIECE characters
# (tools/ArgoniaPlugin QuestForm.Pieces); a single sentence longer than this cannot be cut and is a fault.
PIECE = 150
# A place sits wholly under Morrowind when the median of a kind's replies is under this share of Morrowind's median.
UNDER = 0.6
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
            f"- why: {s['why']}"]


def brief_section(sheet: dict | None) -> list[str]:
    if not sheet:
        return ["## Who you are to talk to", "- no sheet yet: stop and ask for one (place-people gives it)", ""]
    return ["## Who you are to talk to (dialogue-write, \"Who a person is\")", *card(sheet), ""]


def by_cast(cast_id: str, people: pathlib.Path = PEOPLE) -> dict | None:
    """The sheet of the place person cast as `cast_id` (a quest record's cast id), or None."""
    for f in sorted(people.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for p in d.get("people", []) if isinstance(d, dict) else []:
            if p.get("cast") == cast_id and p.get("personality"):
                return p["personality"]
    return None


def sheet_faults(p: dict) -> list[str]:
    s = p.get("personality")
    if not s:
        return [f"{p['id']}: no sheet"]
    out = [f"{p['id']}: {k} is empty" for k in ("situation", "cares", "why") if not s.get(k)]
    if s.get("attitude") not in ATTITUDES:
        out.append(f"{p['id']}: attitude {s.get('attitude')!r} is not one of {ATTITUDES}")
    if s.get("register") not in REGISTERS:
        out.append(f"{p['id']}: register {s.get('register')!r} is not one of {REGISTERS}")
    extra = set(s) - {"situation", "attitude", "cares", "register", "why"}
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


def replies(path: pathlib.Path) -> dict[str, str]:
    by: dict[str, list[str]] = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        if "\t" in ln:
            t, x = ln.split("\t", 1)
            by.setdefault(t.strip(), []).append(x.strip())
    return {t: " ".join(xs) for t, xs in by.items()}


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z']+", text)


def files(place: str, talk: pathlib.Path = TALK) -> list[pathlib.Path]:
    return [f for f in sorted((talk / place).glob("*.tsv")) if not f.name.endswith(".rumours.tsv")]


def lengths(place: str, talk: pathlib.Path = TALK) -> tuple[dict[str, list[int]], list[str]]:
    """Words per reply by kind over a place, and a flag per kind whose median sits wholly under Morrowind's."""
    by: dict[str, list[int]] = {}
    for f in files(place, talk):
        for t, x in replies(f).items():
            if t in TOPIC_KIND:
                by.setdefault(TOPIC_KIND[t], []).append(len(words(x)))
    flags = [f"{place}: {k} replies run {statistics.median(v):.0f} words (Morrowind {KIND[k][0]})"
             for k, v in by.items() if statistics.median(v) < UNDER * KIND[k][0]]
    return by, flags


def long_sentences(name: str, by: dict[str, str]) -> list[str]:
    """Sentences too long for one response: the builder cuts an answer only at sentence ends."""
    return [f"{name} {t}: a sentence of {len(x)} characters (a response holds {PIECE}): {x[:60]}..."
            for t, a in by.items() for x in re.split(r"(?<=[.!?])\s+", a) if len(x) > PIECE]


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


def places(talk: pathlib.Path = TALK) -> list[str]:
    return sorted(d.name for d in talk.iterdir() if d.is_dir())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "lengths", "gimmicks", "table"])
    ap.add_argument("--place", action="append")
    a = ap.parse_args()
    ps = a.place or places()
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
            for p in people:
                faults += sheet_faults(p)
            faults += spread_faults(people, pl)
        if not a.place:
            faults += spread_faults(every, "all places")
    elif a.cmd == "lengths":
        for pl in ps:
            by, flags = lengths(pl)
            for k, v in sorted(by.items()):
                print(f"{pl} | {k} | median {statistics.median(v):.0f} | p90 {sorted(v)[int(0.9 * (len(v) - 1))]} | "
                      f"Morrowind {KIND[k][0]} / {KIND[k][1]} | n {len(v)}")
            for x in flags:
                print("FLAG " + x)
            names = {p["id"]: p["name"] for p in load(pl)}
            for f in files(pl):
                faults += long_sentences(names.get(f.stem, f.stem), replies(f))
    else:
        for pl in ps:
            names = {p["id"]: p["name"] for p in load(pl)}
            for f in files(pl):
                faults += gimmicks(names.get(f.stem, f.stem), replies(f))
    for x in faults:
        print("FAIL " + x)
    print(f"personality {a.cmd}: {len(faults)} fault(s)")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
