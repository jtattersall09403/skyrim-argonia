"""Which kit a place is built from: use one that exists, extend it, or make a new one.

    python3 -m tools.newworld.which_kit <place>      a place's id or name
    python3 -m tools.newworld.which_kit --all        one line a place: what each still to be built waits for
    python3 -m tools.newworld.which_kit --scores     every kit's latest score, poorest first

Reads the place's design (the `made` part of its record), the register of kits as it stands today, and each kit's own
pages. A kit that is still being made has its true row, its USE.md (what it gives) and its requirements.md (what each place
asks of it) on its branch, so those are read there and not from main, where the same kit may still read "planned".

It answers what the files can answer: which kits, whether each exists, where, what it gives this place and what nobody
makes yet. Whether a listed piece can be had by new arguments to a part or needs a new part is the builder's to judge, by
the rule in the skill place-kit-session, "Use, extend or make new".
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from tools.newworld import frame as f
from tools.newworld import place_record

BEGUN = ("in work", "exported", "taken in", "in game")


KITS = f.ROOT / "places" / "kits.jsonl"                                   # our copy of the register (place_designs kits writes it)
STATES = ("planned", "in work", "exported", "taken in", "in game", "retired")      # tools/register.py of the kit repository


def lines(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def kit_repo() -> Path | None:
    """The kit repository: where KIT_REPO says, in the home folder, or beside this one (a cloud session)."""
    for p in (os.environ.get("KIT_REPO"), Path.home() / "codex-city-kit-builder", f.ROOT.parent.parent / "codex-city-kit-builder"):
        if p and (Path(p) / ".git").exists():
            return Path(p)
    return None


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=False).stdout


def live(repo: Path, ours: list[dict] | None = None) -> dict[str, dict]:
    """Every kit's row as it stands: main's, or its own branch's (kits/ for a people's kit, build/ for a
    place's) while that holds work main has not. `ref` says which. A kit we have taken in since stays so: our copy
    (`ours`) is further on than the branch it was built on."""
    def rows(ref: str) -> list[dict]:
        text = git(repo, "show", f"{ref}:kits/register.json")
        return json.loads(text)["kits"] if text else []
    out = {k["id"]: k | {"ref": "origin/main"} for k in rows("origin/main")}
    for ref in git(repo, "for-each-ref", "--no-merged=origin/main", "--format=%(refname:short)", "refs/remotes/origin/kits",
                   "refs/remotes/origin/build").split():
        for k in rows(ref):
            if f"origin/{k.get('branch')}" == ref:
                out[k["id"]] = out.get(k["id"], {}) | k | {"ref": ref}      # what only main's row says stays
    for k in lines(KITS) if ours is None else ours:
        row = out.get(k["id"])
        if row and k["state"] in STATES[3:] and STATES.index(k["state"]) > STATES.index(row["state"]):
            row["state"] = k["state"]
    return out


BAR = 95                                                            # tools/scores.py of the kit repository


def at_bar(score: dict | None) -> bool:
    """Every scene and room passed; for a city judged by its place's figures, the figure."""
    return bool(score) and (score["passed"] == score["of"] if "of" in score else score["is"] >= BAR)


def words(score: dict | None) -> str:
    if not score:
        return "NEVER SCORED: read it against its studies first, then bring it to 95"
    how = f"{score['passed']} of {score['of']} scenes and rooms passed" if "of" in score else score["from"]
    return (f"{score['is']:g} of 100, {how}, {score['at']}: "
            + ("at the bar" if at_bar(score) else "UNDER 95: bringing this kit to 95 is part of building the place" if score["is"] < BAR
               else f"{score['of'] - score['passed']} NOT PASSED YET: bringing them to 95 is part of building the place"))


def short(score: dict | None) -> str:
    """What is left to do, poorest first."""
    s = score or {}
    return "; ".join(x for x in (", ".join(f"{n} {v:g}" for n, v in (s.get("short") or {}).items()),
                                 "never read: " + ", ".join(s["unread"]) if s.get("unread") else "") if x)


def page(repo: Path | None, kit: dict, name: str) -> tuple[str, str]:
    """(where, text) of a kit's USE.md or requirements.md; empty where it has none."""
    if not repo:
        return "", ""
    ref = kit.get("ref", "origin/main")
    places = [f"{d.rstrip('/')}/{name}" for d in kit.get("folders") or []]
    if name == "requirements.md":
        places = [f"docs/identities/{(kit.get('branch') or '').removeprefix('kits/id-')}/{name}", *places]
    for p in places:
        if text := git(repo, "show", f"{ref}:{p}"):
            return f"{ref}:{p}", text
    return "", ""


def asked(text: str, place: str) -> list[tuple[str, str]]:
    """What a requirements page says this place asks: (part, who makes it), from the rows of its tables that list the place."""
    out = []
    for ln in text.splitlines():
        if ln.startswith("|") and re.search(rf"(?<![\w-]){re.escape(place)}(?![\w-])", ln):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) > 2:
                out.append((cells[0], next((c for c in cells[1:] if re.search("make|made|held|library|left for|borrow", c, re.I)), "")))
    return out


def find(said: str, records: dict[str, dict]) -> str | None:
    key = said.strip().lower()
    return next((i for i, r in records.items() if key in (i.lower(), r["name"].lower())), None)


def state(kit: dict, use: str) -> str:
    """exists, or not begun: read from what it has, never from the word in its row alone."""
    return "exists" if use or kit.get("state") in BEGUN and (kit.get("folders") or kit.get("models")) else "not begun"


def answer(place: str, rec: dict, kits: dict[str, dict], repo: Path | None, uses: Counter | None = None) -> list[str]:
    """uses: {kit: places whose design asks for it}."""
    made = rec.get("made") or {}
    want = {k["kit"]: k.get("part") or "" for k in made.get("kits") or []}
    for i, k in kits.items():                                   # a kit split off since the design was written lists the place itself
        if place in k.get("places", []) and i not in want and k["kind"] in ("family", "city") and not (uses or {}).get(i):
            want[i] = "its own row lists this place"
    out = [f"{rec['name']} ({place}): {rec.get('what', '')}", f"  how it is made: {made.get('method') or 'no design yet'}"
           + (f"; materials: {made['materials']}" if made.get("materials") else "")]
    if made.get("method") in ("drafted", "owner"):
        out.append("  IT STANDS, or has the owner's own kit: change it by the skill place-change, never build it again")
    if made.get("method") == "source":
        out.append("  FROM A SOURCE PLACE, by the owner's word: the skill place-source")
    if not want:
        return [*out, "  NO KIT IN ITS DESIGN. Find who built it in newworld/sources/styles/identities.json, take the kit of that people's "
                "other places (run this on one of them), and write it in the design"]
    new, low = [], []
    for i, part in want.items():
        k = kits.get(i)
        if not k:
            new.append(i)
            out.append(f"  {i}: NO ROW in the register")
            continue
        at, use = page(repo, k, "USE.md")
        has = state(k, use)
        if has == "not begun":
            new.append(i)
        out.append(f"  {i}: {'USE IT, and extend it where it falls short' if has == 'exists' else 'NOT BEGUN, make it'} ({k['state']}, {k.get('ref', 'our copy')})"
                   f"{': ' + part if part else ''}")
        if has == "exists":
            out.append(f"    SCORE: {words(k.get('score'))}")
            if left := short(k.get("score")):
                out.append(f"    short, poorest first: {left}")
            if not at_bar(k.get("score")):
                low.append(i)
        out.append(f"    it is: {k['look']}; for {(uses or {}).get(i) or len(k.get('places', []))} places in all")
        if at:
            out.append(f"    what it gives: {at}")
        elif has == "exists":
            out.append(f"    where: {', '.join(k.get('folders') or ['-'])}; its pieces: python3 -m tools.newworld.place_designs register {i}")
        if k.get("lends"):
            out.append(f"    lends: {'; '.join(k['lends'])}")
        rat, text = page(repo, k, "requirements.md")
        if rows := asked(text, place):
            out.append(f"    what this place asks of it ({rat}): " + "; ".join(a + (f" [{b}]" if b else "") for a, b in rows))
    if made.get("pieces"):
        out.append("  particular to this place, look for each in the kits above before making it: " + "; ".join(made["pieces"]))
    lend = [k for k in kits.values() if k.get("lends") and k["id"] not in want and k["kind"] == "city" and set(k.get("family") or []) & set(want)]
    out += [f"  may also lend: {k['id']}: {'; '.join(k['lends'])}" for k in lend]
    out.append("  SO: " + (f"make {', '.join(new)} first, as a kit for all its places and not for this one" if new else
                           "no new kit. Start from the parts above; what is missing extends the kit it belongs to")
               + " (skill place-kit-session, \"Use, extend or make new\")")
    if low:
        out.append(f"  AND: bring {', '.join(low)} to 95 in the same work, the parts this place uses first (same section, step 3)")
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("place", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--scores", action="store_true", help="every kit's latest score, poorest first")
    a = ap.parse_args(argv)
    repo, records = kit_repo(), place_record.records()
    if repo:
        if subprocess.run(["git", "-C", str(repo), "fetch", "-q", "origin"], capture_output=True, check=False).returncode:
            print("the kit repository could not be fetched: read as last fetched", file=sys.stderr)
        kits = live(repo)
    else:
        print("no kit repository here (clone jtattersall09403/codex-city-kit-builder beside this one, or set KIT_REPO): our copy of the "
              "register is read, without what each kit gives", file=sys.stderr)
        kits = {k["id"]: k for k in lines(KITS)}
    if a.scores:
        for i, k in sorted(kits.items(), key=lambda x: (at_bar(x[1].get("score")), (x[1].get("score") or {"is": -1})["is"])):
            print(f"{i} ({k['state']}): {words(k.get('score')) if k['state'] != 'planned' else 'not begun'}")
        return 0
    if a.all:
        has = {i: state(k, page(repo, k, "USE.md")[1]) for i, k in kits.items()}
        for i, r in sorted(records.items()):
            m = r.get("made") or {}
            if m.get("method") == "kit":
                lack = [k["kit"] for k in m.get("kits") or [] if has.get(k["kit"]) != "exists"]
                print(f"{i}: " + (f"waits for {', '.join(lack)}" if lack else "every kit exists"))
        return 0
    if not a.place:
        ap.error("a place, or --all")
    place = find(" ".join(a.place), records)
    if not place:
        print(f"no place {' '.join(a.place)!r} in the records: write its record and design first (skill place-research)")
        return 1
    uses = Counter(k["kit"] for r in records.values() for k in (r.get("made") or {}).get("kits") or [])
    print("\n".join(answer(place, records[place], kits, repo, uses)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
