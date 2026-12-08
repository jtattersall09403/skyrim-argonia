"""The table a set of game files is judged from: every place the places plugin holds, each check's verdict, and the
game files each check was run against. One maker for the background job (infra/gpu-box/places_deploy.sh, kept as
verdicts.json in the checked game files) and for an agent checking its own change (tooling/check_my_place.sh).

  python -m tools.places.verdicts [--out out/places] [--commit SHA] [--json FILE]   print it; exit 1 unless all green
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tools.places.plugin_places import all_places



def _stands(out: Path, pid: str) -> bool:
    try:
        from tools.places.refresh import stands
    except ImportError:   # a tree without the place tools (a test's own repo): only an exact read stands
        return False
    return stands(out, pid)

def table(out: Path, commit: str = "", only: list[str] | None = None, quests: bool = True) -> dict:
    b = json.loads((out / "plugin" / "build.json").read_text())
    rows = []
    for pid in [p for p in all_places(b) if not only or p in only]:
        c = out / "shards" / pid / "check.json"
        r = json.loads(c.read_text()) if c.exists() else {}
        rows.append({"place": pid, "checked_against": (r.get("esp_sha256") or "")[:16],
                     "stands": bool(r) and _stands(out, pid),
                     "checks": {k: ("green" if v["ok"] else f"red {v['n']}")
                                for k, v in sorted((r.get("results") or {}).items())}})
    from tools.questform.quest_table import rows as quest_rows
    return {"commit": commit, "game_files": (b.get("esp_sha256") or "")[:16], "places": rows,
            "quests": quest_rows(Path(".")) if quests else []}


def lines(t: dict, real: str | None = None) -> tuple[bool, list[str]]:
    """(every row green against these game files, one line a row)."""
    real = t.get("game_files") if real is None else real
    ok, out = bool(t.get("places") or t.get("quests")), []
    if t.get("commit"):
        out.append(f"  judged main at {t['commit'][:9]}, game files {real}")
    for r in t.get("places", []):
        same = r["checked_against"] == real or bool(r.get("stands"))   # or its own inputs unchanged
        red = [f"{k} {v}" for k, v in r["checks"].items() if v != "green"]
        good = same and bool(r["checks"]) and not red
        ok &= good
        why = "green" if good else ("; ".join(red) if same and r["checks"] else
                                    f"its check does not stand for its inputs ({r['checked_against'] or 'never'})")
        out.append(f"  {'ok ' if good else 'NO '} {r['place']:<22} {len(r['checks'])} checks  {why}")
    for r in t.get("quests", []):
        bad = [f"{k} {v}" for k, v in r["checks"].items() if v != "green"]
        ok &= not bad
        out.append(f"  {'NO ' if bad else 'ok '} quest {r['quest']:<16} {len(r['checks'])} checks  {'; '.join(bad) or 'green'}")
    return ok, out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/places")
    ap.add_argument("--commit", default="")
    ap.add_argument("--json")
    ap.add_argument("--places", nargs="*")
    ap.add_argument("--quests-only", action="store_true", help="only the quests' rows")
    a = ap.parse_args(argv)
    t = table(Path(a.out), a.commit, a.places, quests=not a.places)
    if a.quests_only:
        t["places"] = []
    if a.json:
        Path(a.json).write_text(json.dumps(t, indent=1) + "\n")
    ok, ls = lines(t)
    print("\n".join(ls))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
