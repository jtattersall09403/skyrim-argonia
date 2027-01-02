#!/usr/bin/env python3
"""The cards a change cures are marked when it reaches main, named once in its commit message, never by a second
command.

The owner, chat, 2026-12-08: "Why do the cards keep not getting marked? Can we make it automatic?"

A commit names what it does to the board's cards in trailer lines of its message:
    Cures: fault:helstrom:F039, ask:helstrom-local-map, item:118.31
    Open: fault:helstrom:F040 - the frame still cuts the room; next change
A card named anywhere else in the message, by its id or as the owner's item ("#131 items 50, 52"), is marked too; a change
that does part of a card says so: `Open: <card> - <what remains>`.
`land.sh` reads them over the commits it is about to put on main and writes the marks into the same push (an ask's or
quest's fix steps done, a fault row cured with the commit as its cure, an owner item given its commit), so a card is
marked fixed the moment its fix is on main. Only the cards named are marked: never from the paths a change touches.
`make land` refuses a change from a branch that has started cards (`work_status.py start` there, or with the branch
as its lane) and names neither `Cures:` nor `Open:` for each that is still unfixed.

An ask that is met by places reaching their bar needs no name: docs/place-cards.json says which places and items,
the landing that brings them there, or the next tick, marks it with their figures, and one of them falling opens it
again (at_the_bar).

A `Cards:` line only says `none - <why>`: a card on one is marked being worked on, never fixed, and land says so.

    card_marks.py check BASE     the lane check's rule; exit 1 with one line a card to name
    card_marks.py bar            the tick: the cards of docs/place-cards.json marked by their places' figures, or opened again
    card_marks.py mark BASE      land.sh: write the marks of every `Cures:` line in BASE..HEAD; prints what it marked
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARD = re.compile(r"(?:fault:[a-z0-9-]+:F\d+|ask:[a-z0-9-]+(?::[a-z0-9-]+)?|item:\d+\.\d+|quest:[A-Za-z0-9-]+|station:[a-z0-9-]+|talk:[a-z0-9-]+|red-[0-9a-f]{6}|fault:[a-z0-9-]+)")
def canon(card: str) -> str:
    """A card's one spelling. An ask whose slug begins `fault:` is also written without its `ask:` (a place's walk
    fault always carries its F number, so the two are never confused)."""
    return f"ask:{card}" if re.fullmatch(r"fault:[a-z0-9-]+", card) else card


def cards_in(text: str) -> list[str]:
    return [canon(c) for c in CARD.findall(text)]


LEDGER = "docs/red-lessons.jsonl"   # the one ledger of cures and their guards and lessons (tooling/red_lesson.py's)


def parse_body(body: str) -> dict:
    """The commit-line fields of one message: its cards, Guard, Skill, Came-from, Trials and Caused-by."""
    get = lambda k: next((m.group(1).strip() for m in re.finditer(rf"^\s*{k}:\s*(.+)$", body, re.M)), None)   # noqa: E731
    cards = [c for m in re.finditer(r"^\s*Cures:\s*(.+)$", body, re.M) for c in cards_in(m.group(1))]
    return {"cards": cards, "guard": get("Guard"), "skill": get("Skill"), "came_from": get("Came-from"),
            "trials": get("Trials"), "caused_by": get("Caused-by")}


def cure_commits(base: str, cwd: Path) -> list[dict]:
    """Each commit of base..HEAD that names a cure: its sha, the cards, and its Guard:, Skill: and Came-from: lines."""
    out = _git("log", "--reverse", "--format=%H%x00%B%x01", f"{base}..HEAD", cwd=cwd)
    rows = []
    for chunk in out.split("\x01"):
        if "\x00" not in chunk:
            continue
        sha, body = chunk.strip().split("\x00", 1)
        r = parse_body(body)
        if r["cards"]:
            rows.append({"sha": sha, **r})
    return rows


HISTORY = [(re.compile(p, re.I), why) for p, why in (
    (r"\b20\d\d-\d\d-\d\d\b", "a date"), (r"(?<![\w&])#\d{2,}\b", "an issue number"),
    (r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{9,40}\b", "a commit"), (r"\bF0\d\d\b", "a fault id"),
    (r"\b(?:was|were|been|now|got)\s+fixed\b|\bfixed\s+(?:in|on|by|since|after)\b", "'fixed' (as history)"), (r"\bpreviously\b", "'previously'"), (r"\bno longer\b", "'no longer'"),
    (r"\bas of\b", "'as of'"), (r"\bthe owner (said|asked|ruled)\b", "'the owner said'"))]


def skill_lint(lines: list[str]) -> list[str]:
    """History words in a skill's changed lines: a skill reads as a clean recipe, never a patchwork or a history."""
    out = []
    for ln in lines:
        for rx, why in HISTORY:
            m = rx.search(ln)
            if m:
                out.append(f"{why} ({m.group(0)!r} in: {ln.strip()[:90]})")
    return out


def skill_lines(sha: str, path: str, cwd: Path) -> list[int]:
    """The skill's length in lines before and after the commit: growth shows in the ledger."""
    before = _git("show", f"{sha}^:{path}", cwd=cwd)
    after = _git("show", f"{sha}:{path}", cwd=cwd)
    return [len(before.splitlines()), len(after.splitlines())]


def _cure_problems(sha: str, guard: str, skill: str, cwd: Path) -> list[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import red_lesson
    return red_lesson.cure_problems(sha, guard, skill, cwd, on_main=False)


def guard_faults(base: str, cwd: Path) -> list[str]:
    """A commit that cures a card says what stops a repeat and how the skill was read whole and its recipe rewritten
    so a follower cannot make the fault, or why not (owner, chat,
    2026-12-08: "Put something in place that somehow enforces you not to do the 'Cured once, with nothing stopping a
    repeat' thing again"); a red of the shared test always teaches a skill."""
    bad = []
    for r in cure_commits(base, cwd):
        bad += record_faults(r, r["sha"][:9], cwd, r["sha"])
    return bad


def record_faults(r: dict, short: str, cwd: Path, sha: str | None, parent: str = "HEAD") -> list[str]:
    """The rules of one commit's lines (Guard, Skill, Trials, Caused-by), the one implementation: the lane check asks it of
    every commit of the branch (sha), the commit-msg hook of the commit being made (sha None: the staged change against
    `parent`), so the two never differ."""
    bad = []
    if sha:
        files = _git("show", "--name-only", "--format=", sha, cwd=cwd).split()
        exists = lambda path: subprocess.run(["git", "-C", str(cwd), "cat-file", "-e", f"{sha}:{path}"],   # noqa: E731
                                             capture_output=True).returncode == 0
        diff_of = lambda path: _git("show", "--format=", "-U0", sha, "--", path, cwd=cwd).splitlines()   # noqa: E731
        before_of = lambda path: _git("show", f"{sha}^:{path}", cwd=cwd)   # noqa: E731
    else:
        files = _git("diff", "--cached", "--name-only", parent, cwd=cwd).split()
        exists = lambda path: subprocess.run(["git", "-C", str(cwd), "cat-file", "-e", f":{path}"],   # noqa: E731
                                             capture_output=True).returncode == 0
        diff_of = lambda path: _git("diff", "--cached", "-U0", parent, "--", path, cwd=cwd).splitlines()   # noqa: E731
        before_of = lambda path: _git("show", f"{parent}:{path}", cwd=cwd)   # noqa: E731
    named = ", ".join(r["cards"])
    if not r["guard"] or (r["guard"].lower().startswith("none") and not re.match(r"none\s+[-\u2013\u2014]\s+\S", r["guard"], re.I)):
        bad.append(f"{short} cures {named}: add `Guard: <what in a tool now stops or catches a "
                   "repeat, and its test's name>` or `Guard: none - <why>`")
    elif not r["guard"].lower().startswith("none"):
        # the ledger's own rule (red_lesson.cure_problems), so the lane check and the ledger never differ
        if any("guard names" in p for p in _cure_problems(sha or "", r["guard"], r["skill"] or "", cwd)):
            bad.append(f"{short} cures {named}: its Guard: names no test file that exists; write "
                       "`Guard: <what stops a repeat>; test <path to the test file, such as tools/tests/test_x.py>` "
                       "or `Guard: none - <why>`")
    # a walked fault whose cause was tried in the game is cured from its trials file, named in the commit
    for c in r["cards"]:
        m = re.fullmatch(r"fault:([a-z0-9-]+):(F\d+)", c)
        tf = f"newworld/places/{m.group(1)}/walk-trials-{m.group(2)}.md" if m else ""
        if tf and (cwd / tf).exists() and tf not in (r.get("trials") or ""):
            bad.append(f"{short} cures {c}: its cause was tried in the game; start the cure from {tf} and name it "
                       f"in the commit (`Trials: {tf}`)")
    sk = r["skill"] or ""
    reds = [c for c in r["cards"] if c.startswith("red-")]
    if not sk or (sk.lower().startswith("none") and not re.match(r"none\s+[-\u2013\u2014]\s+\S", sk, re.I)):
        bad.append(f"{short} cures {named}: add `Skill: <skill file> - read whole and rewritten so "
                   "the recipe prevents this: <what a follower now does differently>` or `Skill: none - <why>`")
    elif reds and sk.lower().startswith("none"):
        bad.append(f"{short} cures the shared test's red {', '.join(reds)}: `Skill: none` is not accepted for a red; "
                   "read the skill that owns the work whole and rewrite its recipe so a follower cannot make this fault, and "
                   "name it: `Skill: .claude/skills/<s>/SKILL.md - read whole and rewritten so the recipe prevents this: ...`")
    elif not sk.lower().startswith("none"):
        path = sk.split()[0].rstrip(":,")
        gone = not exists(path)
        if path.startswith(".claude/skills/") and gone:
            bad.append(f"{short}: its Skill: {path} names a skill that does not exist (renamed or merged? name the "
                       "skill that holds its part now; `skill_lessons.py rename OLD NEW` records a rename)")
        elif path not in files:
            bad.append(f"{short}: its Skill: {path} is not changed in that commit (read it whole and rewrite its recipe)")
        else:
            diff = diff_of(path)
            # the file headers only: a recipe line may itself begin "--" (a flag wrapped to a line's start)
            added = [ln[1:] for ln in diff if ln.startswith("+") and not re.match(r"\+\+\+ (b/|/dev/null)", ln)]
            removed = [ln[1:] for ln in diff if ln.startswith("-") and not re.match(r"--- (a/|/dev/null)", ln)]
            bad += [f"{short}: {path} reads as history, not a clean recipe: {h}" for h in skill_lint(added)]
            bad += caused_by_faults(short, r.get("caused_by"), path, removed, before_of(path))
    return bad


def message_faults(msg: str, cwd: Path = ROOT, amend: bool = False) -> list[str]:
    """What the commit-msg hook refuses: the same rules the lane check applies to the commits, asked of the message
    being written and the change staged for it."""
    body = "\n".join(ln for ln in msg.splitlines() if not ln.startswith("#"))
    r = parse_body(body)
    if not r["cards"]:
        return []
    return record_faults(r, "this commit", cwd, None, "HEAD^" if amend else "HEAD")


def caused_by_faults(short: str, cb: str | None, skill: str, removed: list[str], before: str) -> list[str]:
    """A cure that teaches a skill says which step of it produced the fault, and rewrites that step: changed or
    removed text, never only new lines beside it (owner, chat, 2026-12-11: "We must do this every time we find one of
    our skills causing a fault")."""
    form = (f"add `Caused-by: {skill} - <the step that produced the fault, quoted or by its heading>` or "
            "`Caused-by: no skill step - <why>`")
    sugg = next((l.strip().replace('"', "'") for l in removed if len(l.strip()) >= 8), "")
    if sugg:
        form += f"; paste: `Caused-by: {skill} - \"{sugg[:100]}\"`"
    if not cb:
        return [f"{short}: {form}"]
    if re.match(r"no skill step\s+[-\u2013\u2014]\s+\S", cb, re.I):
        return []
    path, _, step = cb.partition(" - ")
    path, step = path.strip(), step.strip()
    if not step:
        return [f"{short}: {form}"]
    if path != skill:
        return [f"{short}: its Caused-by: names {path}, its Skill: {skill}; the step that caused the fault is rewritten "
                "in the skill the commit changes"]
    if not removed:
        return [f"{short}: {skill} only gains lines; rewrite the step that produced the fault ({step[:80]}) where it "
                "stands, changing or removing its text, not only adding new recipe beside it"]
    quoted = [q for q in re.findall(r"[\"`\u201c](.{6,}?)[\"`\u201d]", step)] or [step.lstrip("#").strip()]
    flat = lambda t: " ".join(t.split()).lower()   # noqa: E731
    if not any(flat(q) in flat(before) for q in quoted):
        import difflib
        near = difflib.get_close_matches(quoted[0].strip(), [l.strip() for l in before.splitlines() if len(l.strip()) >= 8], 1, 0.3)
        hint = f"; closest line as it stood, paste: `Caused-by: {skill} - \"{near[0][:100].replace(chr(34), chr(39))}\"`" if near else ""
        return [f"{short}: its Caused-by: step ({step[:80]}) is not in {skill} before the commit; quote its words or "
                f"its heading as they stood{hint}"]
    return []


def rewrites_head(action: str) -> bool:
    """Whether the commit being written replaces HEAD (an amend, or a rebase's reword, which commits as an amend), so
    its change is HEAD's against HEAD^."""
    return "amend" in action or "reword" in action


def main_hook(argv: list[str]) -> int:
    """card_marks.py msg FILE: the commit-msg hook's entry."""
    import os
    msg = Path(argv[0]).read_text()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import blackout
    except ImportError:
        blackout = None
    if blackout and blackout.active():   # the trial: the wording rules skipped, logged; the no-assets hook stays
        blackout.log("commit-msg hook", "commit-line rules", ["python3", "tooling/card_marks.py", "check", "origin/main"],
                      ref="", cwd=str(Path.cwd()))
        print(blackout.banner(1), file=sys.stderr)
        return 0
    bad = message_faults(msg, Path.cwd(), amend=rewrites_head(os.environ.get("GIT_REFLOG_ACTION", "")))
    for b in bad:
        print(f"commit message refused: {b}", file=sys.stderr)
    if bad:
        print("fix the message above; git commit -e -F .git/COMMIT_EDITMSG keeps what you wrote", file=sys.stderr)
    return 1 if bad else 0


def _git(*a: str, cwd: Path = ROOT) -> str:
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True).stdout


def trailers(base: str, cwd: Path = ROOT) -> tuple[dict[str, str], dict[str, str]]:
    """({card: the commit that cures it}, {card: why it stays open}) of every commit in base..HEAD."""
    cures, opens = {}, {}
    out = _git("log", "--reverse", "--format=%H%x00%B%x01", f"{base}..HEAD", cwd=cwd)
    for chunk in out.split("\x01"):
        if "\x00" not in chunk:
            continue
        sha, body = chunk.strip().split("\x00", 1)
        for line in body.splitlines():
            m = re.match(r"^\s*(Cures|Open):\s*(.+)$", line)
            if not m:
                continue
            if m.group(1) == "Cures":
                for c in cards_in(m.group(2)):
                    cures[c] = sha
                    opens.pop(c, None)
            else:
                ids = cards_in(m.group(2))
                why = re.split(r"\s[-–—]\s", m.group(2), maxsplit=1)
                for c in ids:
                    if c not in cures:
                        opens[c] = why[1].strip() if len(why) > 1 else ""
    return cures, opens


# files that only say what is asked, ruled or marked: a commit of these alone records a card, it does not fix it
RECORDS = re.compile(r"docs/(?:work-status|asks|owner-items|work-dropped|projection-history|place-progress-history|rulings-index)\.jsonl$|docs/owner-rulings\.md$")
NAMED = re.compile(r"\bask:((?:fault:)?[a-z0-9-]+)|\b(i\d+-[a-z0-9-]+)\b")
ITEMS = re.compile(r"#(\d+)[,:]? items? (\d+(?:(?:, | and |, and )\d+)*)(?![\d-]| to )", re.I)


def cards_line(base: str, cwd: Path = ROOT) -> list[str]:
    """Cards a `Cards:` line names with neither `Cures:` nor `Open:`: named, and not said cured or part done."""
    cures, opens = trailers(base, cwd)
    body = _git("log", "--format=%B", f"{base}..HEAD", cwd=cwd)
    named = [c for m in re.finditer(r"^\s*Cards:\s*(.+)$", body, re.M) for c in cards_in(m.group(1))]
    return sorted({c for c in named if c not in cures and c not in opens and not settled(c, cwd)})


def mentioned(base: str, cwd: Path = ROOT) -> dict[str, str]:
    """{card: the commit} of every ask a commit of base..HEAD names anywhere in its message, by its id (`ask:i131-50`,
    `i131-50`) or as the owner's item (`#131 items 50, 52`: its ask and its ledger row). Not a card on an `Open:` line of
    the change, nor one in a commit that only records (RECORDS). A dozen landings of 2026-12-23 named their items so and
    left the cards open."""
    _, opens = trailers(base, cwd)
    got: dict[str, str] = {}
    for sha in _git("log", "--reverse", "--format=%H", f"{base}..HEAD", cwd=cwd).split():
        files = _git("show", "--format=", "--name-only", sha, cwd=cwd).split("\n")
        if all(RECORDS.search(x) for x in files if x):
            continue
        body = "\n".join(ln for ln in _git("show", "-s", "--format=%B", sha, cwd=cwd).splitlines()
                         if not re.match(r"\s*(Open|Cures|Caused-by|Came-from|Cards):", ln))
        cards = [f"ask:{a or b}" for a, b in NAMED.findall(body)]
        for issue, ks in ITEMS.findall(body):
            for k in re.findall(r"\d+", ks):
                cards += [f"ask:i{issue}-{k}", f"item:{issue}.{k}"]
        for c in cards:
            if c not in opens and (m := re.match(r"ask:i(\d+)-(\d+)$", c)) and f"item:{m[1]}.{m[2]}" in opens:
                continue
            if c not in opens and not settled(c, cwd):
                got[c] = sha
    return got


def _ts(s: str) -> float:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def _status(cwd: Path) -> list[dict]:
    f = cwd / "docs" / "work-status.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []


def _main_status(cwd: Path) -> list[dict]:
    text = _git("show", "origin/main:docs/work-status.jsonl", cwd=cwd)
    return [json.loads(x) for x in text.splitlines() if x.strip()]


def started(branch: str, base: str, cwd: Path = ROOT) -> set[str]:
    """The cards this branch started: start rows written in its own commits, or naming it as their lane."""
    mine = {json.dumps(r, sort_keys=True) for r in _status(cwd)} - {json.dumps(r, sort_keys=True) for r in _main_status(cwd)}
    out = set()
    for r in _status(cwd):
        if r.get("state") != "start":
            continue
        if json.dumps(r, sort_keys=True) in mine or (branch and r.get("lane") == branch):
            out.add(r["item"])
    return out


def settled(card: str, cwd: Path = ROOT) -> bool:
    """A card already fixed (its fix marked after its last start) or settled for good."""
    rows = _status(cwd)
    starts = [_ts(r["at"]) for r in rows if r.get("item") == card and r.get("state") == "start"]
    since = max(starts, default=0.0)
    if card.startswith("fault:"):
        _, place, fid = card.split(":")
        f = cwd / "newworld" / "places" / place / "walk-faults.jsonl"
        for x in (f.read_text().splitlines() if f.exists() else []):
            r = json.loads(x) if x.strip() else {}
            if r.get("id") == fid:
                return r.get("state") in ("cured", "seen", "not-a-fault", "accepted", "void") or bool(r.get("look"))
        return True   # no such row: nothing to name
    if card.startswith("item:"):
        issue, k = card[5:].split(".")
        f = cwd / "docs" / "owner-items.jsonl"
        for x in (f.read_text().splitlines() if f.exists() else []):
            r = json.loads(x) if x.strip() else {}
            if r.get("kind", "item") == "item" and str(r.get("issue")) == issue and str(r.get("k")) == k:
                return bool(r.get("commit")) or r.get("state") in ("done", "merged", "dropped")
        return True
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import projection as P
    return any(str(r.get("item", "")).startswith(card + ":") and r.get("state") == "done" and _ts(r["at"]) >= since
               for r in rows + P.item_marks(cwd))


def check(base: str, cwd: Path = ROOT) -> list[str]:
    """One line for each card this branch started that is still unfixed and that no commit names."""
    branch = _git("rev-parse", "--abbrev-ref", "HEAD", cwd=cwd).strip()
    cures, opens = trailers(base, cwd)
    named = set(cures) | {c for c, why in opens.items() if why}   # open only with a reason
    mine = started(branch, base, cwd)
    left = sorted(c for c in mine if c not in named and not settled(c, cwd))
    bad = [f"{c}: started on this branch and not named: add to a commit message `Cures: {c}` (its fix is in this "
           f"change) or `Open: {c} - <why it stays open>`" for c in left]
    # a change that names no card at all says so in one line, so no work runs for hours under "not started"
    if not mine and not cures and not opens and not none_said(base, cwd):
        bad.append("no card named: add to a commit message the card this change works on, `Cures: <card>` or "
                   "`Open: <card> - <why>`, or `Cards: none - <why>` when it works on no card of the board")
    bad += [f"{c}: on a `Cards:` line, which only says `none - <why>`: write `Cures: {c}` (all of it is in this "
            f"change) or `Open: {c} - <what is left>`" for c in cards_line(base, cwd) if c not in left]
    return bad + unknown(cures, cwd) + guard_faults(base, cwd)


def unknown(cards, cwd: Path = ROOT) -> list[str]:
    """Each card a `Cures:` line names that no ledger holds: an ask, quest, talk or station card not on the board
    (tooling/work_pile.json), a place's fault not among its walk's rows. A card is never invented for a commit."""
    sys.path.insert(0, str(cwd / "tooling"))
    import projection as P
    board = {i.get("card") for i in P.load_pile(cwd)["items"]}
    bad = []
    for c in sorted(set(cards)):
        kind = c.split(":", 1)[0]
        if kind in ("ask", "quest", "talk", "station") and c not in board:
            bad.append(f"{c}: named in a Cures line and not a card of the board: name the card the work is on "
                       f"(python3 tooling/work_status.py list), or add the ask first (work_status.py add)")
        elif kind == "fault":
            _, place, fid = c.split(":")
            f = cwd / "newworld" / "places" / place / "walk-faults.jsonl"
            ids = {json.loads(x).get("id") for x in (f.read_text().splitlines() if f.exists() else []) if x.strip()}
            if fid not in ids:
                bad.append(f"{c}: named in a Cures line and not a fault row of {place}'s walk")
    return bad


def none_said(base: str, cwd: Path = ROOT) -> bool:
    """A commit of base..HEAD says, with a reason, that the change works on no card (`Cards: none - why`)."""
    body = _git("log", "--format=%B", f"{base}..HEAD", cwd=cwd)
    return bool(re.search(r"^\s*Cards:\s*none\s+[-\u2013\u2014]\s+\S", body, re.M))


def _fix_steps(card: str, cwd: Path) -> list[str]:
    sys.path.insert(0, str(cwd / "tooling"))
    import projection as P
    pile = P.load_pile(cwd)
    return [i["id"] for i in pile["items"] if i.get("card") == card and not i.get("check")]


def at_the_bar(cwd: Path, now: str) -> list[str]:
    """The asks that are met by places reaching their bar (docs/place-cards.json): the landed step of each marked done with
    the figures as they stand on main, and opened again when one of its places has fallen under since. Each landing does it,
    and each tick (`card_marks.py bar`), for a figure or a check moves with no landing that knows the card."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import place_progress
    try:
        all_ = place_progress.cards(cwd)
    except (OSError, ValueError, KeyError, ImportError) as e:
        print(f"card marks: NOT MARKED the cards met by place figures: {type(e).__name__}: {e}", file=sys.stderr)
        return []
    got, last = [], {r["item"]: r.get("state") for r in _status(cwd)}
    for ask, (said, lacks, measured) in all_.items():
        steps = _fix_steps(f"ask:{ask}", cwd)
        if not lacks:
            rows = [{"item": s, "state": "done", "evidence": f"the places' figures on main: {said}", "at": now} for s in steps if last.get(s) != "done"]
        elif measured:
            rows = [{"item": s, "state": "open", "evidence": f"under its bar on main again: {'; '.join(measured)}", "at": now} for s in steps if last.get(s) == "done"]
        else:
            rows = []        # its figures stand; a thing nobody has stated opens nothing a hand marked done
        with (cwd / "docs" / "work-status.jsonl").open("a") as h:
            h.writelines(json.dumps(r) + "\n" for r in rows)
        got += [f"ask:{ask}" + (" (open again)" if lacks else "")] if rows else []
    return got


def ledger_rows(base: str, cwd: Path = ROOT) -> list[str]:
    """Each cure of base..HEAD into the one ledger (docs/red-lessons.jsonl, never rotated): card, cure sha, guard,
    skill, came from; a red of the shared test is closed there by its skill line (as red_lesson.py close)."""
    f = cwd / LEDGER
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ledgers   # by id, one row a red: an unclosed copy a merge left never stands beside its closed row
    rows = [json.loads(x) for x in ledgers.single(LEDGER, f.read_text().splitlines())] if f.exists() else []
    seen = {(r.get("card"), r.get("cure")) for r in rows if r.get("kind") == "cure"}
    at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    done = []
    for c in cure_commits(base, cwd):
        for card in c["cards"]:
            if card.startswith("red-"):
                red = next((r for r in rows if r.get("id") == card), None)
                if red is not None and red.get("state") != "closed":
                    red.update(state="closed", lesson={"commit": c["sha"][:9], "at": at, "skill": c["skill"],
                                                       "guard": c["guard"]})
                    done.append(card)
                continue
            if (card, c["sha"][:9]) in seen:
                continue
            sk = c["skill"] or ""
            lines = skill_lines(c["sha"], sk.split()[0].rstrip(":,"), cwd) if sk and not sk.lower().startswith("none") else None
            rows.append({"id": f"cure-{card}-{c['sha'][:9]}", "kind": "cure", "state": "cure", "skill_lines": lines,
                         "key": f"cure: {card} {c['sha'][:9]}", "card": card, "cure": c["sha"][:9],
                         "guard": c["guard"], "skill": c["skill"], "caused_by": c.get("caused_by"),
                         "came_from": c["came_from"], "at": at})
            done.append(card)
    if done:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    return done


def born_fixed(base: str, opens: dict, cwd: Path = ROOT) -> list[str]:
    """A walk row this change adds for new work of its own (origin new-scope: the walk is to judge what the change
    made) is born fixed, waiting for its walk: marked `look` with the commit that added it, whatever tool wrote it.
    A row named `Open:` stays to fix; a row a walk saw (a still, a missed fault) is a fault, never born fixed."""
    done = []
    for rel in _git("diff", "--name-only", f"{base}...HEAD", "--", "newworld/places/*/walk-faults.jsonl",
                    cwd=cwd).split():
        f = cwd / rel
        if not f.exists():
            continue
        old = {json.loads(x).get("id") for x in _git("show", f"{base}:{rel}", cwd=cwd).splitlines() if x.strip()}
        place = rel.split("/")[2]
        rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        moved = False
        for r in rows:
            card = f"fault:{place}:{r.get('id')}"
            if (r.get("id") in old or r.get("state") != "open" or r.get("look") or card in opens
                    or (r.get("origin") or {}).get("kind") != "new-scope"):
                continue
            sha = _git("log", "-1", "--format=%h", f"{base}..HEAD", "-S", f'"id": "{r["id"]}"', "--", rel, cwd=cwd).strip()
            r["look"] = True
            r["note"] = f"born with its fix ({sha or 'this change'}): a look in the game at work already made"
            r.setdefault("log", []).append({"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                            "state": "open", "look": True, "note": f"born fixed in {sha}"})
            moved = True
            done.append(card)
        if moved:
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    return done


def mark(base: str, cwd: Path = ROOT) -> list[str]:
    """Write the marks of every card a `Cures:` line names; return what was marked."""
    cures, opens = trailers(base, cwd)
    cures = {**mentioned(base, cwd), **cures}
    done = []
    # started too: a card first named by this change (Cures or Open) has its start row, with the branch as its lane
    branch = _git("rev-parse", "--abbrev-ref", "HEAD", cwd=cwd).strip()
    have = {r["item"] for r in _status(cwd) if r.get("state") == "start"}
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with (cwd / "docs" / "work-status.jsonl").open("a") as h:
        for card in cards_line(base, cwd):   # never left "not started"; land prints it to be settled
            opens.setdefault(card, "named on a Cards line")
        for card in opens:   # a card cured here is fixed, never "being worked on": only an open one is started
            if card.startswith("red-"):
                continue
            if card not in have and opens.get(card):
                h.write(json.dumps({"item": card, "state": "start", "by": branch, "lane": branch,
                                    "evidence": f"named in a commit of {branch}", "at": at}) + "\n")
                have.add(card)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for card, sha in cures.items():
        subject = _git("show", "-s", "--format=%s", sha, cwd=cwd).strip()[:120]
        ev = f"{sha[:9]}: {subject}"
        if card.startswith("fault:"):
            _, place, fid = card.split(":")
            f = cwd / "newworld" / "places" / place / "walk-faults.jsonl"
            if not f.exists():
                continue
            rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
            row = next((r for r in rows if r.get("id") == fid), None)
            if row is None or row.get("state") in ("cured", "seen", "not-a-fault", "accepted", "void"):
                continue
            row["state"] = "cured"
            row["log"] = (row.get("log") or []) + [{"at": now, "state": "cured", "cure": sha[:9], "note": f"named cured by {ev}"}]
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
            done.append(card)
        elif card.startswith("item:"):
            issue, k = card[5:].split(".")
            f = cwd / "docs" / "owner-items.jsonl"
            rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f.exists() else []
            row = next((r for r in rows if r.get("kind", "item") == "item" and str(r.get("issue")) == issue
                        and str(r.get("k")) == k), None)
            if row is None or row.get("commit") or row.get("state") in ("done", "merged", "dropped"):
                continue
            row.update(state="doing", commit=sha[:9])
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
            done.append(card)
        else:
            steps = _fix_steps(card, cwd)   # done again after a reopening: the newer fix is what moves the card on
            if not steps:
                continue
            with (cwd / "docs" / "work-status.jsonl").open("a") as h:
                for s in steps:
                    h.write(json.dumps({"item": s, "state": "done", "evidence": ev, "at": now}) + "\n")
            done.append(card)
    done += [c for c in at_the_bar(cwd, now) if c not in done]
    done += [c for c in ledger_rows(base, cwd) if c not in done]
    done += [c for c in born_fixed(base, opens, cwd) if c not in done]
    return done


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 2 and argv[0] == "msg":   # the commit-msg hook (tooling/guards/install_hooks.sh)
        return main_hook(argv[1:])
    if argv == ["bar"]:
        got = at_the_bar(ROOT, datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        print(f"card marks: by their places' figures: {', '.join(got) or 'none moved'}")
        return 0
    if len(argv) != 2 or argv[0] not in ("check", "mark"):
        print(__doc__)
        return 2
    if argv[0] == "check":
        bad = check(argv[1])
        for b in bad:
            print(f"card marks: {b}")
        return 1 if bad else 0
    loose = cards_line(argv[1])
    got = mark(argv[1])
    for c in loose:   # said by land.sh even while the lane check's rule is off
        print(f"card marks: NOT MARKED FIXED {c}: named on a `Cards:` line; if all of it is in this change run "
              f"`python3 tooling/work_status.py done {c}:landed --evidence <sha>`", file=sys.stderr)
    print(f"card marks: marked {', '.join(got)}" if got else "card marks: nothing named cured")
    return 0


if __name__ == "__main__":
    sys.exit(main())
