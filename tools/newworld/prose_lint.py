"""The prose of the place, region and culture records, listed and linted (newworld/sources/research).

    python3 -m tools.newworld.prose_lint --all [--out FILE]     # every prose field, with its hard hits and warnings
    python3 -m tools.newworld.prose_lint --base origin/main      # only fields new or changed since BASE: 1 on a hard hit
    python3 -m tools.newworld.prose_lint --dump FILE             # every prose field as JSONL (key, text), for readers

A field is keyed `<file>|<record id>|<field>` (a note by its aspect, a give by its kind and index). The linter
(.claude/skills/dialogue-write/lint.py, with the record-scoped bans) catches only the mechanical faults; every other
writing rule is judged by a reader agent (the text-review skill). The land gate runs `--base`, so new and rewritten
prose is held to the linter while rows not yet rewritten are left to be reported by `--all`.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = "newworld/sources/research"
LINT = ROOT / ".claude/skills/dialogue-write/lint.py"


def _lint():
    spec = importlib.util.spec_from_file_location("dialogue_lint", LINT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def files(root: Path = ROOT) -> list[str]:
    r = root / RESEARCH
    return sorted(str(p.relative_to(root)) for p in [*r.glob("places/*.json"), *r.glob("regions/*.json"),
                                                     r / "cultures.json"] if p.exists())


def fields(path: str, doc: dict) -> list[tuple[str, str]]:
    """Every prose field of one research file, as (key, text)."""
    out = []
    for rec in doc.get("records", []):
        rid = rec.get("id", "?")

        def add(field, text):
            if isinstance(text, str) and text.strip():
                out.append((f"{path}|{rid}|{field}", text))
        for f in ("summary", "held_by", "climate", "landform", "biome", "people", "about", "why"):
            add(f, rec.get(f))
        for n in rec.get("notes") or []:
            add(f"note:{n.get('aspect')}", n.get("text"))
        for i, g in enumerate(rec.get("gives") or []):
            add(f"give:{g.get('kind')}:{i}", g.get("detail"))
        for i, t in enumerate(rec.get("terrain_needs") or []):
            add(f"terrain_need:{i}", t.get("why"))
        d = rec.get("demographics") or {}
        add("demographics:reasoning", d.get("reasoning"))
    return out


def all_fields(root: Path = ROOT) -> dict[str, str]:
    return {k: t for p in files(root) for k, t in fields(p, json.loads((root / p).read_text()))}


def base_fields(base: str) -> dict[str, str]:
    out = {}
    for p in files():
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{base}:{p}"], capture_output=True, text=True)
        if r.returncode == 0:
            out.update(dict(fields(p, json.loads(r.stdout))))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--base")
    g.add_argument("--dump")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    now = all_fields()
    if a.dump:
        Path(a.dump).write_text("".join(json.dumps({"key": k, "text": t}) + "\n" for k, t in now.items()))
        print(f"{len(now)} prose fields to {a.dump}")
        return 0
    old = base_fields(a.base) if a.base else {}
    todo = {k: t for k, t in now.items() if not a.base or old.get(k) != t}
    lint = _lint()
    rows, hard_n = [], 0
    for k, t in todo.items():
        hard, warn = lint.record_hits(t)
        hard_n += bool(hard)
        if hard or warn:
            rows.append({"key": k, "hard": hard, "warn": warn, "text": t})
    if a.out:
        Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    if a.base:
        for r in rows:
            if r["hard"]:
                print(f"{r['key']}: {'; '.join(r['hard'])}")
    print(f"prose lint: {len(todo)} field(s) read, {hard_n} with a hard hit, "
          f"{sum(bool(r['warn']) for r in rows)} with warnings to read")
    return 1 if (a.base and hard_n) else 0


if __name__ == "__main__":
    sys.exit(main())
