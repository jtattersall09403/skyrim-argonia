"""python3 -m tools.dialogue_review <step> --label NAME [--round N] [--tree DIR]: the dialogue text review's steps.
The run folder is ~/.argonia/state/talk-review/NAME (or --run DIR, never scratch); round N's files are in rN/."""
import argparse
import sys
from pathlib import Path

from tools.dialogue_review import explain, steps, store


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tools.dialogue_review")
    ap.add_argument("step", choices=["collect", "fold", "batch-read", "gather", "batch-rewrite", "apply", "lint",
                                     "verdict", "status", "explain-back", "explain-check"])
    ap.add_argument("--run", type=Path, default=None)
    ap.add_argument("--label", help="the run's name: the place or lane (gideon)")
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--knows", type=Path, default=None, help="batch-read: the player-knows list for the readers")
    ap.add_argument("--tree", type=Path, default=store.TREE_DEFAULT)
    ap.add_argument("--size", type=int, default=None, help="batch size (read 100, rewrite 60 unless a measurement says otherwise)")
    ap.add_argument("--race", default="argonian")
    ap.add_argument("--list", type=Path, default=None, help="explain-back: tsv id, concept[, text, before]")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    a.run = steps.run_dir(a.run, a.label)
    a.run.mkdir(parents=True, exist_ok=True)
    s = a.step
    if s == "collect":
        steps.collect(a.run, a.tree, a.force)
    elif s == "fold":
        steps.fold(a.run, a.force)
    elif s == "batch-read":
        steps.batch_read(a.run, a.size or 100, a.round, a.knows)
    elif s == "gather":
        steps.gather(a.run, a.round)
    elif s == "batch-rewrite":
        steps.batch_rewrite(a.run, a.size or 60, a.round)
    elif s == "apply":
        steps.apply(a.run, a.tree, a.round)
    elif s == "lint":
        steps.lint(a.run, a.race, a.round)
    elif s == "verdict":
        sys.exit(steps.verdict(a.run))
    elif s == "explain-back":
        explain.explain_back(a.run, a.tree, a.list, a.size or 40)
    elif s == "explain-check":
        explain.explain_check(a.run)
    else:
        steps.status(a.run)


if __name__ == "__main__":
    main()
