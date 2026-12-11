"""python3 -m tools.dialogue_review <step> [--run DIR] [--tree DIR]: the dialogue text review's steps."""
import argparse
import datetime
from pathlib import Path

from tools.dialogue_review import answers, explain, sample, steps, store


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tools.dialogue_review")
    ap.add_argument("step", choices=["collect", "fold", "batch-read", "gather", "batch-rewrite", "find-models", "save-models", "apply", "lint",
                                     "reread", "status", "explain-back", "explain-check", "sample", "repeats", "drift"])
    ap.add_argument("--run", type=Path, default=Path.home() / ".argonia/scratch/review" / datetime.date.today().isoformat())
    ap.add_argument("--tree", type=Path, default=store.TREE_DEFAULT)
    ap.add_argument("--size", type=int, default=None, help="batch size (read 100, rewrite 60 unless a measurement says otherwise)")
    ap.add_argument("--race", default="argonian")
    ap.add_argument("--list", type=Path, default=None, help="explain-back: tsv id, concept[, text, before]")
    ap.add_argument("--briefs", type=Path, default=None, help="batch-rewrite: folder of speaker briefs (talk_place briefs)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("paths", nargs="*", help="repeats: a store file or a tree; drift: before, after (tsv, folder or git revision)")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--allow-drop", default="", help="apply, drift: answer ids (u0001,u0002) exempt from the named-fact check")
    a = ap.parse_args(argv)
    s = a.step
    allow = [x.strip() for x in a.allow_drop.split(",") if x.strip()]
    if s == "sample":
        return sample.main(["--seed", str(a.seed if a.seed is not None else 0), "--tree", str(a.tree)]
                           + (["--out", str(a.out)] if a.out else []))
    if s == "repeats":
        answers.run_repeats(Path(a.paths[0]) if a.paths else a.tree, a.tree, a.out)
        return
    if s == "drift":
        if len(a.paths) != 2:
            raise SystemExit("drift: give <before> <after>")
        if not answers.run_drift(a.paths[0], a.paths[1], allow):
            raise SystemExit(1)
        return
    a.run.mkdir(parents=True, exist_ok=True)
    if s == "collect":
        steps.collect(a.run, a.tree, a.force)
    elif s == "fold":
        steps.fold(a.run, a.force, a.tree)
    elif s == "batch-read":
        steps.batch_read(a.run, a.size or 100)
    elif s == "gather":
        steps.gather(a.run)
    elif s == "batch-rewrite":
        steps.batch_rewrite(a.run, a.size or 60, a.tree, a.briefs)
    elif s == "find-models":
        steps.find_models(a.run, a.tree, a.size or 40)
    elif s == "save-models":
        steps.save_models(a.run, a.tree)
    elif s == "apply":
        if not steps.apply(a.run, a.tree, allow):
            raise SystemExit(1)
    elif s == "lint":
        steps.lint(a.run, a.race)
    elif s == "reread":
        steps.reread(a.run, a.size or 100)
    elif s == "explain-back":
        explain.explain_back(a.run, a.tree, a.list, a.size or 40)
    elif s == "explain-check":
        explain.explain_check(a.run)
    else:
        steps.status(a.run)


if __name__ == "__main__":
    main()
