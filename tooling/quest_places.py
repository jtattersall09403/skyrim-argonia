#!/usr/bin/env python3
"""The places a quest change itself touches, from a list of changed paths on stdin: a place counts only where a file
a quest reads or places into was changed (its quest spots, people, a room's references, its stock), or where
a changed quest record's placements point (an anchor's place, a place ref's form key). A
place changed in other ways (its walks, its plan, its ground) is another lane's place work, judged by
check_my_place.sh, and the quest check takes it from the shared test's plans.

    git diff --name-only ... | python3 tooling/quest_places.py      prints the place ids, one line, space separated
    ... | python3 tooling/quest_places.py --quests                  the ids of the quests whose record or lines changed
    ... | python3 tooling/quest_places.py --left <compile output>   the changed paths the game files read, once the
                                                                    quests that wait on a place not made are taken out
    python3 tooling/quest_places.py --used [quest id ...]           the drafted places the quests in the game files are
                                                                    placed in: the set's reach check reads each one's plan
                                                                    (with ids, those quests' places alone)
    python3 tooling/quest_places.py --read-back <forms> <verdicts>  records each quest read back to its design, by the
                                                                    content of its compiled form
    python3 tooling/quest_places.py --owed <forms>                  the quests whose form is not the one last read back;
                                                                    exit 1 when there is one
    python3 tooling/quest_places.py --rows <compile output>         one verdict row for each quest the compiler left
                                                                    out of the game files; exit 1 on a red one

A quest whose spots or doors wait on a place not made yet is left out of the game files by the compiler, so no place's
plan and no plugin can judge it: its form is its whole check until the place is made.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

PLACES = Path("newworld/places")

QUEST_FILES = re.compile(
    r"^newworld/places/(?P<place>[^/]+)/(quests\.jsonl|people\.jsonl|states\.jsonl"
    r"|spaces/[^/]+/refs\.jsonl|stock[^/]*)$")


QUEST_RECORD = re.compile(r"^newworld/story/quests/[^/]+/[^/]+\.yaml$")


def placed_in(record: str) -> set[str]:
    """The places a changed quest record's placements point at: each anchor's place and each place ref's form key
    prefix (`<place>:<kind>:<key>`); a record that cannot be read points at none."""
    import yaml
    try:
        rec = yaml.safe_load(open(record, encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return set()
    out = set()
    for p in rec.get("placements") or []:
        place = (p.get("anchor") or {}).get("place")
        if place:
            out.add(place)
        fk = str(p.get("formKey") or "")
        if fk.count(":") >= 2 and not fk.split(":")[0].endswith((".esp", ".esm")):
            out.add(fk.split(":")[0])
    return out


def quest_places(paths, places: Path = PLACES) -> list[str]:
    """A record's placement into a place with no draft yet (no place.json) counts for nothing: there is nothing of it to
    build, and refresh cannot make it."""
    paths = [p.strip() for p in paths]
    found = {m["place"] for p in paths if (m := QUEST_FILES.match(p))}
    for p in paths:
        if QUEST_RECORD.match(p):
            found |= {pid for pid in placed_in(p) if (places / pid / "place.json").exists()}
    return sorted(found)


LINES = re.compile(r"^story/data/quest_lines/(?P<stem>[^/]+)\.json$")
RECORDS = Path("newworld/story/quests")
# what no step of the quest game files reads: prose, briefs, paper plays, the tests, the agents' own commands, and a
# place's promise list (read by the place's promises check alone)
NOT_READ = re.compile(r"^(docs/|\.claude/|story/(design|playtests|lore)/|tooling/|tools/(tests|playtest)/"
                      r"|newworld/places/[^/]+/promises\.jsonl$)|\.md$")
# tools/questform/rules.py WAITS_ON_PLACE, and a quest that follows one not in the game files (questform compile --world)
WAITS = {"check:not-placed", "check:door-new", "check:block-owed", "check:waits-on-quest"}
UNFIT = re.compile(r"^(quest\.\S+): does not fit \((.*)\)$")
AT = re.compile(r"(?:set its spot at|drafted at|until) ([a-z0-9]+(?:-[a-z0-9]+)*)")


def quest_of(path: str) -> str | None:
    """The quest a changed record or lines file is of."""
    import yaml
    if m := LINES.match(path):
        path = str(next(iter(sorted(RECORDS.glob(f"*/{m['stem']}.yaml"))), ""))
    if not QUEST_RECORD.match(path):
        return None
    try:
        return (yaml.safe_load(open(path, encoding="utf-8")) or {}).get("id")
    except (OSError, yaml.YAMLError):
        return None


def had_ids(q: str, built: str) -> bool:
    """Whether the quest has form ids, so was in the game files before."""
    return bool(re.search(re.escape(q) + r"(?![\w.])", built))


def used(built: str, places: Path = PLACES, only: tuple[str, ...] = ()) -> list[str]:
    """The places of every quest that is in the game files: one that has form ids, or one not built yet whose every
    place is drafted (the next build takes it in). `only`: these quests alone."""
    def goes_in(record: str) -> bool:
        at = placed_in(record)
        if only and quest_of(record) not in only:
            return False
        return had_ids(quest_of(record) or "-", built) or bool(at) and all((places / pid / "place.json").exists() for pid in at)
    return quest_places((str(r) for r in RECORDS.glob("*/*.yaml") if goes_in(str(r))), places)


def read_back_file() -> Path:
    return Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia/state")) / "quest-read-back.json"


def form_shas(forms: Path) -> dict[str, str]:
    """{quest: the hash of its compiled form}. The form holds all that a quest reads: its record and lines, and the
    position, door or form id of every spot, person, door and marker that it points to. Nothing else of a place is in it."""
    out = {}
    for f in sorted(forms.glob("*.json")):
        form = json.loads(f.read_text(encoding="utf-8"))
        if f.stem.startswith("quest."):
            out[f.stem] = hashlib.sha256(json.dumps(form, sort_keys=True).encode()).hexdigest()[:16]
    return out


def record_read_back(forms: Path, verdicts: str, store: Path) -> list[str]:
    """The quests whose read-back matched its design, recorded by their form's hash."""
    seen: dict[str, dict[str, bool]] = {}
    for ln in verdicts.splitlines():
        if ln.strip() and (r := json.loads(ln))["quest"]:
            seen.setdefault(r["quest"], {})[r["check"]] = r["ok"]
    shas = form_shas(forms)
    good = [q for q, c in sorted(seen.items()) if q in shas and c.get("read back") and c.get("matches its design")]
    held = json.loads(store.read_text()) if store.exists() else {}
    held.update({q: shas[q] for q in good})
    store.parent.mkdir(parents=True, exist_ok=True)
    tmp = store.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(held, indent=1, sort_keys=True) + "\n")
    os.replace(tmp, store)
    return good


def owed(forms: Path, store: Path) -> list[str]:
    held = json.loads(store.read_text()) if store.exists() else {}
    return [q for q, sha in form_shas(forms).items() if held.get(q) != sha]


def unfit(log: str) -> dict[str, tuple[set[str], list[str]]]:
    """{quest: (its owed terms, one line per fault)} of every quest the compiler left out, from its output."""
    out, cur = {}, None
    for ln in log.splitlines():
        if m := UNFIT.match(ln):
            cur = out[m[1]] = (set(m[2].split(", ")), [])
        elif cur and ln.startswith("  "):
            cur[1].append(ln.strip())
        else:
            cur = None
    return out


def waiting(log: str, built: str = "") -> set[str]:
    """The quests left out for a place not made and for nothing else. One that already has form ids was in the game
    files before, so losing a spot is a fault of the change and never a wait."""
    return {q for q, (terms, _) in unfit(log).items() if terms <= WAITS and not had_ids(q, built)}


def left(paths, log: str, built: str = "") -> list[str]:
    off = waiting(log, built)
    return [p for p in (p.strip() for p in paths) if p and not NOT_READ.search(p) and quest_of(p) not in off]


def rows(log: str, built: str = "") -> tuple[bool, list[str]]:
    ok, out, off = True, [], waiting(log, built)
    for q, (terms, faults) in sorted(unfit(log).items()):
        waits = [f for f in faults if f.split(": ")[0] in WAITS]
        if q in off:
            at = sorted({m[1] for f in waits if (m := AT.search(f))})
            out.append(f"  ok  quest {q:<16} form: no fault; not in the game files yet: {len(waits)} spots and doors "
                       f"wait on {', '.join(at) or 'its places'}")
        else:
            ok, lost = False, had_ids(q, built)
            out.append(f"  NO  quest {q:<16} form: " + ("was in the game files and no longer fits: " if lost else "")
                       + "; ".join(f for f in faults if lost or f not in waits))
    return ok, out


def main(argv: list[str]) -> int:
    ids = RECORDS / "formids.json"
    built = ids.read_text(encoding="utf-8") if ids.exists() else ""
    if argv[:1] == ["--quests"]:
        print(" ".join(sorted({q for p in sys.stdin if (q := quest_of(p.strip()))})))
    elif argv[:1] == ["--left"]:
        print("\n".join(left(sys.stdin, Path(argv[1]).read_text(encoding="utf-8"), built)))
    elif argv[:1] == ["--used"]:
        print(" ".join(used(built, only=tuple(argv[1:]))))
    elif argv[:1] == ["--read-back"]:
        good = record_read_back(Path(argv[1]), Path(argv[2]).read_text(encoding="utf-8"), read_back_file())
        print(f"read back to their design and recorded: {len(good)} quests")
    elif argv[:1] == ["--owed"]:
        late = owed(Path(argv[1]), read_back_file())
        print("owed a read-back: " + (" ".join(late) or "none"))
        return 1 if late else 0
    elif argv[:1] == ["--rows"]:
        ok, out = rows(Path(argv[1]).read_text(encoding="utf-8"), built)
        print("\n".join(out))
        return 0 if ok else 1
    else:
        print(" ".join(quest_places(sys.stdin)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
