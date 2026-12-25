#!/usr/bin/env python3
"""The owner's rulings a stretch of work is held to: the list, and each agent's own ledger of its rows.

The recipe is the skill rulings-ledger; this is its hands.

  rulings_ledger.py parts DIR [--since YYYY-MM-DD] [--no-issues]
        every ruling source cut into parts one Read holds whole, no line shortened, each line marked `file:line|`;
        DIR/parts.tsv says which lines each part holds. --since: the handover's notes from that day on (3 days back)
  rulings_ledger.py covered DIR
        fails for each part whose rows file (DIR/<part>.rows.md) is not there or does not say its last line; prints
        the "Read in full" lines for the foot of the list
  rulings_ledger.py form [LIST]
        the list's form: each row its id, the owner's words, its source and what it holds the agent to
  rulings_ledger.py take LEDGER SECTION...
        writes the rows of the sections (a number or a word of the heading; "Every agent" always with them, and
        a section whose `With:` line has the number of one of them) into the
        ledger's section "Rulings I am held to", his words as the list has them; a status already written stays
  rulings_ledger.py check LEDGER
        the rows with no status, the list's new rows not taken, words that differ; exit 1 when any
  rulings_ledger.py find [WORD]
        the ledgers under the state folder that have the section (a lane's name, or none for all)
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = ROOT / "docs" / "rulings-for-current-work.md"
STATE = Path(os.environ.get("ARGONIA_STATE", Path.home() / ".argonia" / "state"))
MEMORY = Path.home() / ".claude/projects/-home-ubuntu-skyrim-argonia/memory"
HEADING = "## Rulings I am held to"
BROKEN = "Likely being broken now"
READ = "Read in full"
TRACKED = ("docs/owner-rulings.md", "docs/rulings-index.jsonl", "story/design/owner-bar.md",
           "newworld/places/rulings.jsonl", "docs/research/writing/owner-rulings-on-factions.md", "CLAUDE.md",
           "docs/skill-fixes.md", "docs/owner-items.jsonl")
PART = 60_000    # characters: under the 25,000 tokens one Read returns
FIRST_ISSUE = "2026-10-01T00:00:00Z"   # before his first issue
WRAP = 1_500     # characters: a Read shortens a longer line
ROW = re.compile(r"(?ms)^- \*\*(?P<id>[^*]+)\*\* ?(?P<body>.*?)(?=^- |^#|\Z)")
STATUS = re.compile(r"(?m)^  - status: (.*)$")


# ---- the sources, in parts

def sources(since: str, issues: bool) -> list[tuple[str, list[tuple[int, str]]]]:
    """Every ruling source as (name, [(line number, text)]), every line."""
    files = [(p, ROOT / p) for p in TRACKED]
    sys.path.insert(0, str(ROOT))
    from tools.places import variant
    files += [(p.relative_to(ROOT).as_posix(), p) for d in variant.place_folders() if (p := d / "rulings.jsonl").exists()]
    files += [(f"memory/{p.name}", p) for p in sorted(MEMORY.glob("*.md"))]
    out = [(n, list(enumerate(p.read_text(encoding="utf-8").splitlines(), 1))) for n, p in files]
    hand = STATE / "handover.md"
    if hand.exists():
        out.append(("handover.md", recent(hand.read_text(encoding="utf-8").splitlines(), since)))
    if issues:
        sys.path.insert(0, str(ROOT / "tooling"))
        import owner_inbox
        text = "\n".join(f"#{number} {title} ({at}) {url}\n{body}"
                         for at, number, title, body, url, _ in owner_inbox.owner_items(FIRST_ISSUE))
        out.append(("issue comments", list(enumerate(text.splitlines(), 1))))
    return out


def recent(lines: list[str], since: str) -> list[tuple[int, str]]:
    """The handover's notes dated `since` or later: a dated line and what follows it."""
    keep, on = [], False
    for n, ln in enumerate(lines, 1):
        m = re.match(r"\W*(\d{4}-\d\d-\d\d)", ln)
        if m:
            on = m.group(1) >= since
        if on:
            keep.append((n, ln))
    return keep


def cut(srcs: list, size: int = PART, wrap: int = WRAP) -> list[tuple[str, list[str]]]:
    """[(text, [ranges])]: every line of every source, a long one wrapped, in parts of at most `size` characters."""
    parts, text, held, used = [], [], {}, 0

    def close():
        nonlocal text, held, used
        if text:
            parts.append(("\n".join(text) + "\n", [f"{n} {a}-{b}" for n, (a, b) in held.items()]))
        text, held, used = [], {}, 0

    for name, lines in srcs:
        for n, ln in lines:
            pieces = [ln[i:i + wrap] for i in range(0, len(ln), wrap)] or [""]
            block = [f"{name}:{n}{'+' if i else ''}|{p}" for i, p in enumerate(pieces)]
            cost = sum(len(b) + 1 for b in block)
            if used and used + cost > size:
                close()
            text += block
            used += cost
            held[name] = (held.get(name, (n, n))[0], n)
    close()
    return parts


def write_parts(folder: Path, since: str, issues: bool) -> int:
    folder.mkdir(parents=True, exist_ok=True)
    for old in list(folder.glob("part-*")) + list(folder.glob("parts.tsv")):
        old.unlink()
    try:
        srcs = sources(since, issues)
    except SystemExit as e:   # GitHub's hour is spent, or it is not to be reached: nothing is cut without his comments
        print(f"NOT CUT: his issue comments could not be read ({e}); run it again, or say --no-issues and read them later")
        return 1
    parts = cut(srcs)
    rows = []
    for i, (text, ranges) in enumerate(parts, 1):
        (folder / f"part-{i:02d}.txt").write_text(text, encoding="utf-8")
        rows.append(f"part-{i:02d}\t{len(text)}\t{'; '.join(ranges)}")
    (folder / "parts.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(parts)} parts, {sum(len(t) for t, _ in parts)} characters: {folder}/parts.tsv")
    return 0


def covered(folder: Path) -> tuple[list[str], list[str]]:
    """(what is missing, the read lines): a part is read when its rows file ends with `read to: <its last mark>`."""
    bad, said = [], []
    for row in (folder / "parts.tsv").read_text(encoding="utf-8").splitlines():
        part, _, ranges = row.split("\t")
        last = (folder / f"{part}.txt").read_text(encoding="utf-8").splitlines()[-1].split("|", 1)[0].rstrip("+")
        f = folder / f"{part}.rows.md"
        if not f.exists():
            bad.append(f"{part}: not read (no {f.name})")
        elif [x.rstrip("+ ") for x in f.read_text(encoding="utf-8").splitlines()[-1:]] != [f"read to: {last}"]:
            bad.append(f"{part}: its rows file does not end with `read to: {last}`")
        said.append(f"- {ranges}")
    return bad, said


# ---- the list

def sections(text: str) -> list[tuple[str, str]]:
    """[(heading, body)] of the `## ` sections."""
    got = re.split(r"(?m)^## (.+)$", text)
    return list(zip(got[1::2], got[2::2]))


def rows(body: str) -> dict[str, str]:
    """{id: the row's text after its id}, trailing space taken off."""
    return {m["id"]: m["body"].rstrip() for m in ROW.finditer(body)}


def said(row: str) -> str:
    """A row without its status: what the list and a ledger must agree on."""
    return STATUS.sub("", row).rstrip()


def words(row: str) -> str:
    return row.split("\n", 1)[0].strip()


def form(text: str) -> list[str]:
    bad = []
    secs = sections(text)
    heads = [h for h, _ in secs]
    if not any("Every agent" in h for h in heads):
        bad.append('no section "Every agent"')
    for need in (BROKEN, READ):
        if need not in heads:
            bad.append(f'no section "{need}"')
    for h, body in secs:
        if h in (BROKEN, READ):
            if not re.search(r"(?m)^- ", body):
                bad.append(f"{h}: empty")
            continue
        got = ROW.findall(body)
        ids = [i for i, _ in got]
        for i in sorted({i for i in ids if ids.count(i) > 1}):
            bad.append(f"{h}: {i} twice")
        m = re.search(r"\((\d+)\)$", h)
        if m and int(m.group(1)) != len(got):
            bad.append(f"{h}: {len(got)} rows")
        for i, row in rows(body).items():
            lines = row.split("\n")
            if not re.match(r'(recorded as: )?"', lines[0].strip()):
                bad.append(f"{i}: no words of his in quotes")
            if len(lines) < 3 or not lines[1].startswith("  - ") or "holds the agent to:" in lines[1]:
                bad.append(f"{i}: no source line")
            if "  - holds the agent to: " not in row:
                bad.append(f"{i}: no `holds the agent to:` line")
    return bad


# ---- a ledger

def ledger_rows(text: str) -> dict[str, str]:
    return next((rows(b) for h, b in sections(text) if f"## {h}" == HEADING), {})


def taken(text: str) -> list[str]:
    m = re.search(r"(?m)^Sections: (.+)$", text)
    return [x.strip() for x in m.group(1).split(";")] if m else []


def pick(list_text: str, asked: list[str]) -> list[tuple[str, dict[str, str]]]:
    secs = [(h, b) for h, b in sections(list_text) if h not in (BROKEN, READ)]
    out = [s for s in secs if "Every agent" in s[0]]
    for a in asked:
        hit = [s for s in secs if (s[0].startswith(f"{a}.") if a.isdigit() else a.lower() in s[0].lower())]
        if not hit:
            raise SystemExit(f"no section {a!r}; the list has: " + "; ".join(h for h, _ in secs))
        out += [s for s in hit if s not in out]
    # a section every agent of some kinds is held to says which: `With: 3; 4` brings it with sections 3 and 4
    for h, b in secs:
        m = re.search(r"(?m)^With: (.+)$", b)
        if m and (h, b) not in out and any(o.startswith(f"{n.strip()}. ") for o, _ in out for n in m.group(1).split(";")):
            out.append((h, b))
    return [(h, rows(b)) for h, b in out]


def plain(heading: str) -> str:
    return re.sub(r"^\d+\. | \(\d+\)$", "", heading)


def take(ledger: Path, asked: list[str], list_text: str) -> str:
    """The ledger's section written: the list's rows, the statuses that stood, and rows the list does not have."""
    old_text = ledger.read_text(encoding="utf-8") if ledger.exists() else ""
    old = ledger_rows(old_text)
    chosen = pick(list_text, asked or taken(old_text))
    out = [HEADING, "", "Read whole after every compaction and before every landing or hand-over (skill rulings-ledger).",
           "Sections: " + "; ".join(plain(h) for h, _ in chosen), ""]
    seen = set()
    for _, got in chosen:
        for i, row in got.items():
            if i in seen:
                continue
            seen.add(i)
            st = STATUS.search(old.get(i, ""))
            status = st.group(1) if st and words(old[i]) == words(row) else "owed"
            out += [f"- **{i}** {row}", f"  - status: {status}"]
    out += [f"- **{i}** {row}" for i, row in old.items() if i not in seen]
    block = "\n".join(out) + "\n"
    m = re.search(rf"(?ms)^{re.escape(HEADING)}$.*?(?=^## |\Z)", old_text)
    if m:
        return old_text[:m.start()] + block + ("\n" if old_text[m.end():] else "") + old_text[m.end():]
    return (old_text.rstrip("\n") + "\n\n" if old_text else "") + block


def check(text: str, list_text: str) -> list[str]:
    if HEADING not in text.splitlines():
        return [f'no section "{HEADING[3:]}": rulings_ledger.py take <ledger> <sections>']
    mine, bad = ledger_rows(text), []
    want = {i: r for _, got in pick(list_text, taken(text)) for i, r in got.items()}
    for i in want:
        if i not in mine:
            bad.append(f"{i}: on the list, not taken")
        elif words(mine[i]) != words(want[i]):
            bad.append(f"{i}: his words differ from the list's")
    for i, row in mine.items():
        st = STATUS.search(row)
        if i not in want:
            bad.append(f"{i}: not on the list: add it there, or take it out where a later ruling replaced it")
        if not st or not re.match(r"(met|short): \S", st.group(1)):
            bad.append(f"{i}: owed (met: <how checked>, or short: <what is being changed>)")
    return bad


def ledgers(word: str = "") -> list[Path]:
    got = sorted((p for p in STATE.glob("*.md") if p.exists()),   # a link may lead nowhere
                 key=lambda p: (not (word and re.fullmatch(re.escape(word) + r"(-[a-z]{3}\d+)?", p.stem)), -p.stat().st_mtime))
    return [p for p in got if word in p.stem and HEADING in p.read_text(encoding="utf-8", errors="ignore").splitlines()]


def lane_warning(paths: list[str], branch: str) -> str:
    """The lane check's line for a lane that changes a place and has no ledger, or rows with no status; '' when fine.
    It is said and never blocks."""
    if not any(re.match(r"newworld/places/[^/]+/", p) for p in paths) or not branch or branch in ("HEAD", "main"):
        return ""
    got = ledgers(branch)
    if not got:
        return (f"WARNING rulings: no state file {STATE}/{branch}*.md with a section \"{HEADING[3:]}\": "
                f"python3 tooling/rulings_ledger.py take {STATE}/{branch}.md <your sections> (skill rulings-ledger)")
    text = got[0].read_text(encoding="utf-8")
    owed = check(text, LIST.read_text(encoding="utf-8")) if LIST.exists() else []
    return f"WARNING rulings: {len(owed)} rows to settle: python3 tooling/rulings_ledger.py check {got[0]}" if owed else ""


def lanes(trees: Path = Path.home() / "argonia-wt") -> list[str]:
    """For the tick: each worktree that changes a place and has no ledger, or rows not settled; the lead's own too."""
    import subprocess
    out = [] if ledgers("lead-rulings") else [f"the lead has no ledger: rulings_ledger.py take {STATE}/lead-rulings.md lead"]
    for t in sorted(trees.iterdir()) if trees.is_dir() else []:
        def git(*a):
            return subprocess.run(["git", "-C", str(t), *a], capture_output=True, text=True).stdout.split()
        w = lane_warning(git("diff", "--name-only", "origin/main...HEAD") + git("diff", "--name-only", "HEAD"), t.name)
        if w:
            out.append(f"{t.name}: {w.removeprefix('WARNING rulings: ')}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="verb", required=True)
    p = sub.add_parser("parts")
    p.add_argument("folder", type=Path)
    p.add_argument("--since", default=(datetime.date.today() - datetime.timedelta(days=3)).isoformat())
    p.add_argument("--no-issues", action="store_true")
    sub.add_parser("covered").add_argument("folder", type=Path)
    sub.add_parser("form").add_argument("list", type=Path, nargs="?", default=LIST)
    p = sub.add_parser("take")
    p.add_argument("ledger", type=Path)
    p.add_argument("sections", nargs="*")
    sub.add_parser("check").add_argument("ledger", type=Path)
    sub.add_parser("find").add_argument("word", nargs="?", default="")
    a = ap.parse_args(argv)
    if a.verb == "parts":
        return write_parts(a.folder, a.since, not a.no_issues)
    if a.verb == "covered":
        bad, said_ = covered(a.folder)
        print("\n".join(bad or said_))
        return 1 if bad else 0
    if a.verb == "form":
        bad = form(a.list.read_text(encoding="utf-8"))
    elif a.verb == "take":
        a.ledger.parent.mkdir(parents=True, exist_ok=True)
        text = take(a.ledger, a.sections, LIST.read_text(encoding="utf-8"))
        a.ledger.write_text(text, encoding="utf-8")
        print(f"{len(ledger_rows(text))} rows: {a.ledger}")
        return 0
    elif a.verb == "check":
        bad = check(a.ledger.read_text(encoding="utf-8"), LIST.read_text(encoding="utf-8"))
    else:
        print("\n".join(str(p) for p in ledgers(a.word)) or "none")
        return 0
    print("\n".join(bad) or "ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
