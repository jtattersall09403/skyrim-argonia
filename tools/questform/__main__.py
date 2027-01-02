"""The quest form's command line (docs/design/quest-form.md).

    python3 -m tools.questform check <form.json...>              # the schema and every rule, each form with the others
    python3 -m tools.questform check --set <dir|form.json...>    # also the rules over the forms as one set
    python3 -m tools.questform compile <quest id...|--all|--world> [--out dir] [--owed-ok]   # quest record -> form
        (--world: every new-world quest, its YAML view by id; one that does not fit is named and not written)
        (default out/questform; --owed-ok: a quest on the owed list that does not fit is not a failure; the seed's way)
    python3 -m tools.questform compile <record.yaml...>          # a YAML view: every term outside the vocabulary
    python3 -m tools.questform gate                              # make check: every staged record against the owed
        list, and every YAML view under newworld/story/quests refusing nothing
    python3 -m tools.questform acquainted <dir|form.json...> [--write-baseline]   # people met who still greet as
        strangers after (rules.acquainted); the baseline's findings are reported, a new one fails
    python3 -m tools.questform owed --write                      # rewrite the listed quests' terms (never adds one)
    python3 -m tools.questform diff <designed> <built>           # every difference, designed form against built
    python3 -m tools.questform sketch <story.md|file.sketch> [--quest ID] [--no-walk] [--paths] [--no-cache]
                                      [--time-limit SECONDS]
        # an outline's sketch: the rules a quest can meet before its places are built, then the reach walk (each
        # quest's result kept in out/sketch-cache until it or a quest it waits on changes)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tools.argonia_world import db
from tools.questform import compile as qc
from tools.questform import rules

OWED = db.REPO / "story/data/questform_owed.json"
EXAMPLES = Path(__file__).with_name("examples")
PROVING = Path(__file__).with_name("provingground") / "forms"   # the proving ground's stations (block-test.md)
OUT = db.REPO / "out/questform"
VIEWS = db.REPO / "newworld/story/quests"     # the records kept as YAML views (quest-record.md)


def check_file(p: Path, others: list[dict] | None = None) -> list[tuple[str, str]]:
    """The rules over one form file; `others`: the forms checked with it (the quest that starts it among them)."""
    try:
        form = json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [("schema", f"{p}: not readable JSON ({e})")]
    return rules.check(form, others) + base_keys(form)


def base_keys(form: dict) -> list[tuple[str, str]]:
    """A new-world form's load-order keys and item names held to the load order itself (tools/questform/baseindex.py):
    a key in no plugin or of the wrong kind, or a name the game does not show, before any seed. A machine without the
    game's plugins holds them to the kept table and says at the end which keys that lacks (`left_lines`); one with
    neither stops."""
    text = json.dumps(form)
    if "ArgoniaNewWorld.esm" not in text and "ArgoniaNWPlaces.esp" not in text:
        return []
    from tools.questform import baseindex
    try:
        idx = baseindex.new_world()
    except baseindex.NoSource:
        raise
    except (OSError, SystemExit, ImportError):
        return []
    return [("base-key", e) for e in baseindex.form_faults(form, idx)]


def left_lines(idx: dict) -> list[str]:
    """What a run over the kept table (baseindex.Kept) leaves to the build machine: a line a key, then their count.
    Nothing over the load order itself."""
    from tools.questform import baseindex
    if not isinstance(idx, baseindex.Kept):
        return []
    rows = idx.rows()
    return [f"left: {r}" for r in rows] + [f"{len(rows)} record keys not in the kept table, left to the build machine"]


def say_left() -> None:
    from tools.questform import baseindex
    for idx in baseindex.read_kept():
        print(*(f"questform: {ln}" for ln in left_lines(idx)), sep="\n")


_ALL: dict[int, list[dict]] = {}


def all_forms(w: db.World) -> list[dict]:
    """Every staged quest record compiled (fitting or not), once per world: the forms a quest is checked with."""
    if id(w) not in _ALL:
        _ALL[id(w)] = [f for f in (qc.compile_quest(w, q)[0] for q in qc.staged_quests(w)) if f is not None]
    return _ALL[id(w)]


def terms_of(w: db.World, qid: str) -> tuple[dict | None, list[str], list[str]]:
    """(form or None, the quest's owed terms, one line per refusal or failure)."""
    form, refused = qc.compile_quest(w, qid)
    lines = [f"{t} at {where}: {hint}" for t, where, hint in refused]
    terms = {t for t, _, _ in refused}
    if form is not None:
        fails = rules.check(form, all_forms(w))
        # the rows its own stages add to it once built (a trigger waiting on a stage of the same quest), so that a quest
        # whose places are not drafted, which no `check --set` can read yet, meets the limit as well
        fails += [f for f in rules.check_set([form]) if f[0] == "result-limits" and f not in fails]
        terms |= {f"check:{r}" for r, _ in fails}
        lines += [f"check:{r}: {m}" for r, m in fails]
    return form, sorted(terms), lines


def wait_on_quests(out: Path, had: str | None = None) -> list[str]:
    """The new quests taken back out of the set because a quest they follow is not in it: a start written with its main
    quest (quest-system, "A main quest brings its riddle with it") waits for that quest as it would for a place. A
    quest with form ids was in the game files before, so it stays and the set check says what it lost."""
    ids = db.REPO / "newworld/story/quests/formids.json"
    had = (ids.read_text(encoding="utf-8") if ids.exists() else "") if had is None else had
    gone = []
    while True:
        forms = {f["quest"]["id"]: (f, p) for p in sorted(out.glob("quest.*.json")) for f in load_forms([p])}
        late = {q: w for q, (f, _) in forms.items() if f'"{q}' not in had and (w := rules.follows(f) - set(forms))}
        if not late:
            return gone
        for q, w in sorted(late.items()):
            forms[q][1].unlink()
            gone.append(q)
            print(f"{q}: does not fit (check:waits-on-quest)")
            print(f"  check:waits-on-quest: it follows {', '.join(sorted(w))}, which is not in the game files yet")


def load_owed() -> dict[str, list[str]]:
    return json.loads(OWED.read_text(encoding="utf-8"))["quests"] if OWED.exists() else {}


def save_owed(quests: dict[str, list[str]]) -> None:
    doc = {"_about": "Quest records with stages that do not yet fit the quest form, each with its refused terms "
                     "(docs/design/quest-form.md). make check fails on a quest that does not fit and is not listed, "
                     "on a listed quest that now fits, and on a listed quest whose terms changed; the list only "
                     "shrinks (python3 -m tools.questform owed --write rewrites listed rows, never adds one).",
           "quests": {k: quests[k] for k in sorted(quests)}}
    OWED.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def gate(w: db.World) -> list[str]:
    errs = []
    from tools.questform import baseindex
    baseindex.new_world()       # stops here when this machine can look no record up: stations.faults would pass over it
    for p in sorted(EXAMPLES.glob("*.json")):
        errs += [f"example {p.name}: {r}: {m}" for r, m in check_file(p, load_forms([EXAMPLES]))]
    # the stations: every rule, save a thing in the hall before the place's draft gives the hall its cell
    from tools.questform.provingground import stations, tally
    hall = stations._room_cell() is not None
    for p in sorted(PROVING.glob("*.json")):
        errs += [f"station {p.name}: {r}: {m}" for r, m in check_file(p, load_forms([PROVING]))
                 if hall or r != "not-placed"]
    errs += [f"stations set: {r}: {m}" for r, m in rules.check_set(load_forms([PROVING]))]
    errs += [f"stations: {e}" for e in stations.faults()]
    if gaps := stations.gaps():
        print(f"stations: {len(gaps)} shapes differ between the stations and the quests, no fault: the quest walk proves a "
              "shape (list: python3 -m tools.questform.provingground.stations check)")
    if tally.main(["--check"]):
        errs.append("stations: tally.json is stale (python3 -m tools.questform.provingground.tally)")
    owed = load_owed()
    staged = qc.staged_quests(w)
    for qid in staged:
        _, terms, _ = terms_of(w, qid)
        listed = owed.get(qid)
        if terms and listed is None:
            errs.append(f"{qid} does not fit the quest form and is not on the owed list: {', '.join(terms)}")
        elif not terms and listed is not None:
            errs.append(f"{qid} now fits the quest form: take it off {OWED.name}")
        elif terms and sorted(listed) != terms:
            errs.append(f"{qid}: its owed terms changed to {', '.join(terms)} (python3 -m tools.questform owed "
                        "--write)")
    errs += [f"{qid} is on {OWED.name} and is not a staged quest record" for qid in owed if qid not in staged]
    fit = fitting(w)
    errs += [f"set: {r}: {m}" for r, m in rules.check_set(fit)]
    from tools.questform import gifts           # a spoken gift with no give 
    errs += [f"gift: {m}" for m in gifts.faults()]
    base = rules.acquainted_baseline()   # a met person greeting as a stranger after: the baseline's reported, a new one fails
    errs += [f"acquainted: {m}: give them a quest greeting gated to that stage (quest-write section 4)"
             for f in fit for m in rules.acquainted(rules.Form(f)) if m not in base]
    for p in sorted(VIEWS.glob("*/*.yaml")):
        errs += [f"{p.relative_to(db.REPO)}: {t} at {where}: {hint}" for t, where, hint in qc.lint_view(w, p)[0]]
    from tools.questform import scenes          # every place's overheard scenes: their rules, then each built form's
    for place in scenes.places():
        doc = scenes.load(place)
        bad = scenes.faults(doc)
        errs += [f"scenes: {f}" for f in bad]
        if not bad:
            for sc in doc["scenes"]:
                if not scenes.shared_hours(doc, sc):      # a scene that could never play is not built (scenes check names it)
                    continue
                form = scenes.form_of(doc, sc)
                errs += [f"scene {form['quest']['id']}: {r}: {m}" for r, m in rules.check(form)]
    return errs


def fitting(w: db.World) -> list[dict]:
    """The forms of every staged quest record that fits, compiled together (the set the seed builds)."""
    out = []
    for qid in qc.staged_quests(w):
        form, terms, _ = terms_of(w, qid)
        if form is not None and not terms:
            out.append(form)
    return out


def load_forms(paths) -> list[dict]:
    files = [f for p in map(Path, paths) for f in (sorted(p.glob("*.json")) if p.is_dir() else [p])]
    return [json.loads(f.read_text(encoding="utf-8")) for f in files]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["proven"]:      # the proven set's check (tools/questform/proven.py), beside the C# questcheck
        from tools.questform import proven
        rc = proven.main(argv[1:])
        say_left()
        return rc
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("files", nargs="+")
    c.add_argument("--set", action="store_true", help="the files (or directories) are one set: check it whole too")
    k = sub.add_parser("compile")
    k.add_argument("quests", nargs="*")
    k.add_argument("--all", action="store_true")
    k.add_argument("--world", action="store_true", help="every new-world quest (its YAML view under newworld/story/quests)")
    k.add_argument("--out", default=str(OUT))
    k.add_argument("--owed-ok", action="store_true")
    k.add_argument("--paper", action="store_true", help="write a form that waits only on its places or on unbuilt blocks, with stand-in "
                   "spots, for the paper game alone (never built)")
    sub.add_parser("gate")
    aq = sub.add_parser("acquainted", help="people met in a quest who still greet as strangers after (rules.acquainted)")
    aq.add_argument("files", nargs="+")
    aq.add_argument("--write-baseline", action="store_true", help="the findings now become the baseline (report-only)")
    o = sub.add_parser("owed")
    o.add_argument("--write", action="store_true")
    df = sub.add_parser("diff")
    df.add_argument("designed")
    df.add_argument("built")
    df.add_argument("--each", action="store_true", help="every designed form against its quest id's built form")
    df.add_argument("--quiet-zero", action="store_true", help="with --each: no line for a form with no difference")
    df.add_argument("--results", help="with --each: one '<quest id> <read back> <matches>' line a form")
    sk = sub.add_parser("sketch")
    sk.add_argument("file")
    sk.add_argument("--quest")
    sk.add_argument("--no-walk", action="store_true", help="skip the reach walk (the rules only)")
    sk.add_argument("--paths", action="store_true", help="print the walk's shortest path to each ending")
    sk.add_argument("--no-cache", action="store_true", help="walk every quest again, keeping nothing")
    sk.add_argument("--time-limit", type=float, help="seconds each quest's walk may take (default 180)")
    a = ap.parse_args(argv)
    if a.cmd == "sketch":
        from tools.questform import sketch
        return sketch.main(Path(a.file), a.quest, not a.no_walk, a.paths, not a.no_cache,
                           a.time_limit or sketch.TIME_LIMIT)
    if a.cmd == "acquainted":
        files = [f for p in map(Path, a.files) for f in (sorted(p.glob("*.json")) if p.is_dir() else [p])]
        found = [m for f in files for m in rules.acquainted(rules.Form(json.loads(f.read_text(encoding="utf-8"))))]
        base = rules.acquainted_baseline()
        for m in found:
            print(("baseline " if m in base else "NEW ") + m)
        if a.write_baseline:
            rules.ACQUAINTED_BASELINE.write_text(json.dumps(sorted(set(found) | base), indent=1) + "\n")
        print(f"{len(found)} stranger greetings after a meeting, {sum(m not in base for m in found)} new")
        return 1 if any(m not in base for m in found) and not a.write_baseline else 0
    if a.cmd == "diff":
        from tools.questform import diff
        if a.each:
            return diff.main_each(a.designed, a.built, a.quiet_zero, a.results)
        return diff.main(a.designed, a.built)
    if a.cmd == "check":
        bad = 0
        files = [str(f) for p in map(Path, a.files) for f in (sorted(p.glob("*.json")) if p.is_dir() else [p])]
        try:
            together = load_forms(files)
        except (OSError, json.JSONDecodeError):
            together = None
        for f in files:
            fails = check_file(Path(f), together)
            bad += bool(fails)
            print(f"{f}: " + ("passes" if not fails else f"{len(fails)} failure(s)"))
            for r, m in fails:
                print(f"  {r}: {m}")
        if a.set:
            fails = rules.check_set(load_forms(files))
            bad += bool(fails)
            print(f"the set of {len(files)}: " + ("passes" if not fails else f"{len(fails)} failure(s)"))
            for r, m in fails:
                print(f"  {r}: {m}")
        say_left()
        return 1 if bad else 0
    w = db.open()
    if a.cmd == "compile":
        qids = qc.staged_quests(w) if a.all else a.quests
        if a.world:
            from tools.argonia_world import quest_record
            qids = qids + [quest_record.load_yaml(p)["id"] for p in sorted(quest_record.VIEWS.glob("*/*.yaml"))]
        bad = 0
        owed = load_owed() if a.owed_ok else {}
        for qid in qids:
            if qid.endswith(".yaml"):           # a record kept as its YAML view: its terms, no form yet
                refused, owed_blocks = qc.lint_view(w, Path(qid))
                bad += bool(refused)
                print(f"{qid}: " + (f"refused ({len(refused)})" if refused else "fits the form's vocabulary")
                      + (f"; owed blocks: {', '.join(sorted({t for t, _, _ in owed_blocks}))}" if owed_blocks else ""))
                for t, where, hint in refused:
                    print(f"  {t} at {where}: {hint}")
                continue
            form, terms, lines = terms_of(w, qid)
            if not terms:
                print(f"{qid}: wrote {qc.write(form, Path(a.out))}")
                continue
            if qid in owed:
                print(f"{qid}: owed, not built ({', '.join(terms)})")
                continue
            if a.paper:
                from tools.questform import paper
                if paper.waits_only(terms):
                    print(f"{qid}: wrote {qc.write(paper.stand_ins(form), Path(a.out))} for the paper game alone ({', '.join(terms)})")
                    continue
            bad += 1
            print(f"{qid}: does not fit ({', '.join(terms)})")
            for ln in lines:
                print(f"  {ln}")
        if a.world:
            bad += len(wait_on_quests(Path(a.out)))
        say_left()
        return 1 if bad else 0
    if a.cmd == "gate":
        errs = gate(w)
        for e in errs:
            print(f"questform: {e}")
        if not errs:
            n = len(qc.staged_quests(w))
            print(f"questform: {n} staged quest records: {n - len(load_owed())} fit, {len(load_owed())} owed")
        say_left()
        return 1 if errs else 0
    owed = load_owed()
    for qid in list(owed):
        owed[qid] = terms_of(w, qid)[1]
    if a.write:
        save_owed({k: v for k, v in owed.items() if v})
    print(json.dumps(owed, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
