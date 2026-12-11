"""python3 -m tools.dialogue_review <step> [--run DIR] [--tree DIR]: the dialogue text review's steps."""
import argparse
import datetime
from pathlib import Path

from tools.dialogue_review import explain, steps, store


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tools.dialogue_review")
    ap.add_argument("step", choices=["collect", "fold", "batch-read", "gather", "batch-rewrite", "find-models", "save-models", "apply", "lint",
                                     "reread", "status", "explain-back", "explain-check"])
    ap.add_argument("--run", type=Path, default=Path.home() / ".argonia/scratch/review" / datetime.date.today().isoformat())
    ap.add_argument("--tree", type=Path, default=store.TREE_DEFAULT)
    ap.add_argument("--size", type=int, default=None, help="batch size (read 100, rewrite 60 unless a measurement says otherwise)")
    ap.add_argument("--race", default="argonian")
    ap.add_argument("--list", type=Path, default=None, help="explain-back: tsv id, concept[, text, before]")
    ap.add_argument("--briefs", type=Path, default=None, help="batch-rewrite: folder of speaker briefs (talk_place briefs)")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    a.run.mkdir(parents=True, exist_ok=True)
    s = a.step
    if s == "collect":
        steps.collect(a.run, a.tree, a.force)
    elif s == "fold":
        steps.fold(a.run, a.force)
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
        steps.apply(a.run, a.tree)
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
