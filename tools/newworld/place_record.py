"""The record of a place (docs/design/place-record.md): one JSON record a place in newworld/sources/research/places/*.json,
read here by everything that wants a place's design, and checked against the form.

    python3 -m tools.newworld.place_record check                      every record; exit 1 on a fault
    python3 -m tools.newworld.place_record check --base origin/main   only the places whose record changed since BASE
    python3 -m tools.newworld.place_record show PLACE                 the record as a person reads it
    python3 -m tools.newworld.place_record owed [--out FILE]          what each place still has to have rewritten: sections
                                                                      over their limit, writing faults, no name_from
    python3 -m tools.newworld.place_record approve A,B                store the owner's approval of these places' records as they stand
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORDS = "newworld/sources/research/places"
QUESTS = ROOT / "newworld/story/quests"
KITS = ROOT / "newworld/places/kits.jsonl"
MAJOR = ("city", "town")
# the prose sections in the order a reader meets them, each with its limit in words for a minor place (twice for a major one)
SECTIONS = {"look": ("What you see", 65), "under": ("Under it and inside", 50), "people": ("Who lives here", 40),
            "economy": ("What they live by", 45), "history": ("Its past", 40),
            "dangers": ("Dangers", 20)}
SUMMARY = 50
CHARACTER = ("idea", "conflict", "arrival")                    # a drafted place's own (docs/design/town-character.md)
# what a built place's people, stock and quests were made from; shown on no page, and never written for a place not yet built
BUILT_FROM = ("present",)
NEED = ("id", "name", "status", "footprint_radius_m", "siting", "danger_band_id", "importance", "statement_tier_id", "lore_page",
        "aliases", "summary", "notes", "lore", "gives", "terrain_needs")
MAY = ("what", "name_from", "place_kind_id", "culture_id", "symbol_id", "at", "held_by", "population", "under", "quest_needs", "made",
       "demographics", "influences", "the_state")
MADE = ("method", "family", "shape", "crown", "outline", "materials", "kits", "interiors", "pieces", "blocks", "source_note", "brief")
# what stays as it is of a place the owner has signed off (`kept`); how it is made and what a quest needs of it may still be
# settled by its builder and the quests
SIGNED = ("name", "what", "name_from", "summary", "under", "notes", "lore", "gives")
SCALES = ("none", "small", "large", "sprawling")
NOT_PLACES = {"proving-ground"}


def _text(path: str, base: str | None, root: Path) -> str:
    if base is None:
        return (root / path).read_text(encoding="utf-8")
    r = subprocess.run(["git", "-C", str(root), "show", f"{base}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else '{"records": []}'


def records(base: str | None = None, root: Path = ROOT) -> dict[str, dict]:
    """{place id: its record}, as the tree has it or as it was at a revision."""
    if base is None:
        paths = sorted(str(p.relative_to(root)) for p in (root / RECORDS).glob("*.json"))
    else:
        paths = subprocess.run(["git", "-C", str(root), "ls-tree", "--name-only", base, RECORDS + "/"], capture_output=True,
                               text=True, check=True).stdout.split()
    return {r["id"]: r for p in paths if p.endswith(".json") for r in json.loads(_text(p, base, root))["records"]}


def note(rec: dict, aspect: str) -> str:
    return next((n["text"] for n in rec.get("notes") or [] if n["aspect"] == aspect), "")


def population(rec: dict) -> int | None:
    """The people who live there: the sum of its demographics where it has them, else the record's own figure; a stored 0
    beside demographics says that they work the place and none of them lives there."""
    d = rec.get("demographics")
    return sum(d["counts"].values()) if d and rec.get("population") != 0 else rec.get("population")


def governor(rec: dict) -> dict | None:
    return next((i for i in rec.get("influences") or [] if i.get("role") == "governs" and i.get("faction") != "none"), None)


def held_by(rec: dict) -> str | None:
    """Who has the place: the body that governs it, in the influence's words, else the record's own."""
    g = governor(rec)
    return f"{g['faction']}: {g['what']}" if g else rec.get("held_by")


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z'\"])", (text or "").strip()) if s]


def _norm(s: str) -> str:
    return re.sub(r"\W+", " ", s.lower()).strip()


def kind_of(rec: dict, place: dict | None) -> str | None:
    return rec.get("place_kind_id") or (place or {}).get("place_kind_id")


def over(rec: dict, major: bool) -> list[str]:
    """Each section longer than its limit."""
    k = 2 if major else 1
    said = {"summary": (rec["summary"], SUMMARY)} | {a: (note(rec, a), n) for a, (_, n) in SECTIONS.items()}
    return [f"{a} has {len(t.split())} words (at most {n * k})" for a, (t, n) in said.items() if len(t.split()) > n * k]


def written(rec: dict, major: bool) -> list[str]:
    """What a place's writing has to meet when it is written: its sections' limits and, for a minor place, one extrapolation
    (docs/design/places-of-wonder.md, rule 2)."""
    ours = sum(not e.get("source") for e in rec.get("lore") or [])
    return over(rec, major) + ([] if major or ours == 1 else [f"lore has {ours} extrapolations (a row with no source): exactly one, the one thing changed"])


def kept(root: Path = ROOT) -> set[str]:
    """The places a main quest or a faction's line sends the player to: they stand as the owner signed them off. The list is his
    ruling's own row (newworld/places/rulings.jsonl, kept-destinations) and is written nowhere else."""
    rows = (json.loads(x) for x in (root / "newworld/places/rulings.jsonl").read_text(encoding="utf-8").splitlines() if x.strip())
    return {i for r in rows if (r.get("rule") or {}).get("reauthor") == "no" for i in r["rule"]["kept"]}


def seal(rec: dict) -> str:
    """The signed part of a record in twelve letters: what `approve` stores when the owner has approved a change to it."""
    return hashlib.sha1(json.dumps([rec.get(k) for k in SIGNED], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def approved(root: Path = ROOT) -> dict[str, str]:
    """{place: the seal of its record as the owner has approved it, text and length} (kept-destinations, rule.approved)."""
    rows = (json.loads(x) for x in (root / "newworld/places/rulings.jsonl").read_text(encoding="utf-8").splitlines() if x.strip())
    return {i: s for r in rows if (r.get("rule") or {}).get("reauthor") == "no" for i, s in (r["rule"].get("approved") or {}).items()}


def approve(ids: list[str], root: Path = ROOT) -> None:
    """Store the seals of these places as their records now stand: only for changes that the owner has approved."""
    p, recs = root / "newworld/places/rulings.jsonl", records(root=root)
    out = []
    for x in p.read_text(encoding="utf-8").splitlines():
        r = json.loads(x) if x.strip() else {}
        if (r.get("rule") or {}).get("reauthor") == "no":
            seals = r["rule"].setdefault("approved", {})
            seals |= {i: seal(recs[i]) for i in ids}
            x = json.dumps(r, ensure_ascii=False)
        out.append(x)
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def signed(old: dict, new: dict, seals: dict[str, str] | None = None) -> list[str]:
    """What a change has done to a place that the owner signed off; a change he has approved has its seal (`approve`)."""
    if (approved() if seals is None else seals).get(new.get("id")) == seal(new):
        return []
    return [f"{k} is changed, and the owner has signed this place off (newworld/places/rulings.jsonl, kept-destinations)"
            for k in SIGNED if new.get(k) != old.get(k)]


def faults(rec: dict, kind: str | None, kits: set[str], quests: set[str], root: Path = ROOT,
           stands: set[str] = frozenset()) -> list[str]:
    """What is wrong with the shape of one record: its fields, its facts stored twice, what it points at. `stands`: `kept`."""
    i, out = rec["id"], []
    major, whole = kind in MAJOR, i not in NOT_PLACES
    out += [f"no {k}" for k in NEED if k not in rec]
    out += [f"{k}: not a field of the form (docs/design/place-record.md)" for k in rec if k not in NEED + MAY]
    if "demographics" in rec and rec.get("population"):
        out.append("population is stored beside the demographics it is the sum of")
    if governor(rec) and "held_by" in rec:
        out.append("held_by is stored beside the influence that governs")
    if not governor(rec) and not rec.get("held_by"):
        out.append("no held_by, and no influence governs")
    aspects = Counter(n["aspect"] for n in rec.get("notes") or [])
    out += [f"two {a} notes" for a, n in aspects.items() if n > 1]
    out += [f"note {a}: not a section of the form" for a in aspects
            if a not in SECTIONS and a not in CHARACTER and not (a in BUILT_FROM and (root / "newworld/places" / i).is_dir())]
    if whole:
        out += [f"no {a} note" for a in SECTIONS if a not in aspects and not (a == "under" and (major or not rec.get("under")))]
        if not rec.get("what") and not major and i not in stands:
            out.append("no what: two to seven plain words under its name")
        if rec.get("under") not in (*SCALES, None):
            out.append(f"under is {rec['under']!r}, want one of {', '.join(SCALES)}")
        if not rec.get("lore"):
            out.append("no lore: say what it rests on")
    seen: dict[str, str] = {}
    for where, text in [("summary", rec.get("summary"))] + [(n["aspect"], n["text"]) for n in rec.get("notes") or []]:
        for s in sentences(text):
            if len(s.split()) > 4 and seen.setdefault(_norm(s), where) != where:
                out.append(f"{where} repeats a sentence of {seen[_norm(s)]}: {s[:60]!r}")
    for n, e in enumerate(rec.get("lore") or []):
        loc = (e.get("source") or {}).get("locator") or ""
        if not e.get("source") and not e.get("rests"):
            out.append(f"lore {n}: neither a source nor what rests on it")
        if re.match(r"(story|newworld|docs)/", loc) and not (root / loc.split("#")[0].split(":")[0]).exists():
            out.append(f"lore {n}: {loc} does not exist")
    m = rec.get("made") or {}
    out += [f"made.{k}: not a field of the form" for k in m if k not in MADE]
    out += [f"made.kits: {k['kit']} is not in newworld/places/kits.jsonl" for k in m.get("kits") or [] if k["kit"] not in kits]
    for q in rec.get("quest_needs") or []:
        if not q.get("asked_by") or not q.get("needs"):
            out.append("a quest need wants asked_by and needs")
        out += [f"quest_needs: no quest {a}" for a in q.get("asked_by") or [] if re.fullmatch(r"[a-z]{2}\d\d", a) and a not in quests]
        out += [f"quest_needs: {a!r} is a tie or a journey, whose home is ties.jsonl or network.json" for a in q.get("asked_by") or []
                if re.match(r"(?i)(ties?|travel)\b", a)]
    return out


def places(root: Path = ROOT) -> dict[str, dict]:
    p = root / "newworld/story/data/db/place.jsonl"
    return {r["id"]: r for r in map(json.loads, filter(str.strip, p.read_text(encoding="utf-8").splitlines()))} if p.exists() else {}


def _known() -> tuple[set[str], set[str]]:
    return ({json.loads(x)["id"] for x in KITS.read_text(encoding="utf-8").splitlines() if x.strip()},
            {p.stem for p in QUESTS.glob("*/*.yaml")})


def check(base: str | None = None) -> tuple[int, list[str]]:
    """(records read, faults). With a base, only the records changed since; a changed record's sections keep their limits."""
    now, at, (kits, quests) = records(), places(), _known()
    old, stands, seals = records(base) if base else {}, kept(), approved()
    todo = {i: r for i, r in now.items() if not base or old.get(i) != r}
    out = [f"{i}: its record is gone, and the owner has signed it off" for i in old if i in stands and i not in now]
    for i, r in sorted(todo.items()):
        kind = kind_of(r, at.get(i))
        bad = faults(r, kind, kits, quests, stands=stands)
        if "lore" in old.get(i, {}):                            # written again by hand: what the change made worse is judged too
            if i in stands:
                out += [f"{i} ({r['name']}): {x}" for x in bad + signed(old[i], r)]
                continue
            was = written(r if seals.get(i) == seal(r) else old[i], kind in MAJOR)   # text he approved stands at its length
            bad += [x for x in written(r, kind in MAJOR) if x not in was]
        out += [f"{i} ({r['name']}): {x}" for x in bad]
    whats = Counter(r["what"].lower() for r in now.values() if r.get("what"))
    out += [f"{i} ({r['name']}): its what is also another place's: {r['what']}" for i, r in todo.items()
            if r.get("what") and whats[r["what"].lower()] > 1]
    return len(todo), out


def owed() -> dict[str, list[str]]:
    """{place: what its next writer has to cure}: length, the owner's writing rules, the name's origin."""
    from tools.newworld import prose_lint
    lint, at, stands, out = prose_lint._lint(), places(), kept(), {}
    for i, r in records().items():
        if i in NOT_PLACES or i in stands:
            continue
        got = written(r, kind_of(r, at.get(i)) in MAJOR)
        if not r.get("name_from"):
            got.append("name_from is missing: where its name comes from")
        for k, t in prose_lint.record_fields(r):
            hard, warn = prose_lint.hits(lint, k, t, True)
            got += [f"{k}: {h}" for h in hard] + [f"{k}: read {w}" for w in warn]
        if got:
            out[i] = got
    return out


def show(rec: dict) -> str:
    L = [f"# {rec['name']}" + (f": {rec['what']}" if rec.get("what") else ""), "", rec["summary"], ""]
    for a, (head, _) in SECTIONS.items():
        if t := note(rec, a):
            L += [f"**{head}.** " + (f"({rec['under']}) " if a == "under" and rec.get("under") else "") + t, ""]
    L += ["**What you find and do.** " + "; ".join(g["detail"] for g in sorted(rec["gives"], key=lambda g: not g.get("sharp"))), ""]
    for q in rec.get("quest_needs") or []:
        L.append(f"- {', '.join(q['asked_by'])}: {q['needs']}")
    L += ["", "**What it rests on.** " + "; ".join(((e.get("source") or {}).get("title", "") + ": " if e.get("source") else "") + e.get("rests", "")
                                                  for e in rec.get("lore") or [])]
    if nf := rec.get("name_from"):
        L.append("Its name: " + "; ".join(str(v) for k, v in nf.items() if k not in ("from", "words")) + "".join(f"; {w['word']}, {w['means']} ({w['source']})" for w in nf.get("words") or []))
    m = rec.get("made") or {}
    L += ["", f"**How it is made.** {', '.join(k['kit'] for k in m.get('kits') or []) or m.get('method')}. {m.get('materials', '')} {m.get('interiors', '')} {m.get('brief', '')}"]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("check", "show", "owed", "approve"))
    ap.add_argument("place", nargs="?", help="a place id; for approve, several with commas between them")
    ap.add_argument("--base")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if a.do == "show":
        print(show(records()[a.place]))
        return 0
    if a.do == "approve":
        approve((a.place or "").split(","))
        return 0
    if a.do == "owed":
        got = owed()
        text = "".join(f"## {i}\n" + "".join(f"- {x}\n" for x in v) for i, v in sorted(got.items()) if a.place in (None, i))
        if a.out:
            a.out.write_text(text, encoding="utf-8")
        print(f"{len(got)} places owe {sum(map(len, got.values()))} cures" if a.out or not a.place else text)
        return 0
    n, bad = check(a.base)
    print("\n".join(bad + [f"place records: {n} read, {len(bad)} fault(s)"]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
