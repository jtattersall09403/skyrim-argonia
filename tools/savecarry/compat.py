"""Save-safe form ids: fails when a change would move a record a running save points at.

A save names every changed record by its plugin and form id (docs/design/save-carry.md). So between a base (main) and
the working tree, in every form-id ledger of every plugin in the play load order:

  gone     a key the base held is missing          (the save's record would vanish or be another)
  moved    a key the base held has another id       (the save's state would land on the wrong record)
  reused   a new key takes an id the base gave to another key that still stands (two records, one id)

A key gone whose id a new key takes is a rename of the one record (a reworded line's key), which a save survives as
the same form id: allowed. A key taken out on purpose is accepted by a row in tools/savecarry/gone.jsonl
{"plugin", "key", "id", "why"}; its id is never given to another key (checked here against every row).

    python3 -m tools.savecarry.compat [--base origin/main]     exit 1 naming each fault: plugin, key, ids
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

# plugin -> ledger paths (a glob for the places: one map per place, all in ArgoniaNWPlaces.esp)
LEDGERS: dict[str, list[str]] = {
    "Argonia.esp": ["plugin/questform-formids.json"],
    "ArgoniaNewWorld.esm": ["newworld/sources/world_formids.json"],
    "ArgoniaMapMarkers.esp": ["plugin/ArgoniaMapMarkers.formids.json"],
    "ArgoniaNWPlaces.esp": ["newworld/places/*/formids*.json", "newworld/places/copyids.json"],
    "ArgoniaScenes.esp": ["newworld/story/scenes/formids.json"],
    "ArgoniaQuests.esp": ["newworld/story/quests/formids.json"],
}


def flatten(doc: dict, prefix: str = "") -> dict[str, int]:
    """{key: id} of a ledger: the FormIds kind ({"blocks", "ids": {block: {key: "0x.."}}}) or a flat {key: int}."""
    if "ids" in doc and isinstance(doc["ids"], dict):
        return {f"{prefix}{b}/{k}": int(v, 16) if isinstance(v, str) else int(v)
                for b, m in doc["ids"].items() for k, v in m.items()}
    return {f"{prefix}{k}": int(v, 16) if isinstance(v, str) else int(v) for k, v in doc.items()}


def _git(*a: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, check=True).stdout


def read_tree(pattern: str, root: Path = REPO) -> dict[str, dict]:
    return {str(p.relative_to(root)): json.loads(p.read_text(encoding="utf-8")) for p in sorted(root.glob(pattern))}


def read_base(pattern: str, base: str) -> dict[str, dict]:
    import fnmatch
    names = [n for n in _git("ls-tree", "-r", "--name-only", base).splitlines() if fnmatch.fnmatch(n, pattern)]
    return {n: json.loads(_git("show", f"{base}:{n}")) for n in names}


def plugin_map(files: dict[str, dict]) -> dict[str, int]:
    """One plugin's {key: id}; a place's keys carry its folder so two places' keys never meet."""
    out: dict[str, int] = {}
    for path, doc in files.items():
        pre = path.split("/")[2] + ":" if path.startswith("newworld/places/") else ""
        out.update(flatten(doc, pre))
    return out


def faults(old: dict[str, int], new: dict[str, int], accepted: frozenset[str] = frozenset()) -> list[str]:
    out = []
    new_ids = set(new.values())
    for k, v in old.items():
        if k not in new:
            if v not in new_ids and k not in accepted:   # renamed (its id taken by a new key): the same record
                out.append(f"gone   {k} (was {v:#08x})")
        elif new[k] != v:
            out.append(f"moved  {k} {v:#08x} -> {new[k]:#08x}")
    owner = {}
    for k, v in old.items():
        if k in new:
            owner.setdefault(v, k)
    for k, v in new.items():
        if k not in old and v in owner:
            out.append(f"reused {k} takes {v:#08x}, which the base gave {owner[v]}")
    return out


GONE = REPO / "tools/savecarry/gone.jsonl"


def gone_rows(path: Path | None = None) -> list[dict]:
    path = path or GONE
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def accepted(plugin: str) -> frozenset[str]:
    return frozenset(r["key"] for r in gone_rows() if r["plugin"] == plugin)


def check(base: str) -> list[str]:
    out = []
    for plugin, pats in LEDGERS.items():
        old, new = {}, {}
        for pat in pats:
            old.update(plugin_map(read_base(pat, base)))
            new.update(plugin_map(read_tree(pat)))
        out += [f"{plugin}: {f}" for f in faults(old, new, accepted(plugin))]
        dead = {int(r["id"], 16): r["key"] for r in gone_rows() if r["plugin"] == plugin}
        out += [f"{plugin}: reused {k} takes {v:#08x}, which {dead[v]} held (gone.jsonl)"
                for k, v in new.items() if v in dead and k != dead[v]]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="origin/main")
    a = ap.parse_args(argv)
    bad = check(a.base)
    for f in bad:
        print(f)
    print(f"save-safe form ids against {a.base}: " + ("ok" if not bad else f"{len(bad)} faults"))
    if bad:
        print("cure: give the key back its id (never renumber a landed key); a record taken out keeps its ledger "
              "entry and its id is never given again (docs/design/save-carry.md)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
