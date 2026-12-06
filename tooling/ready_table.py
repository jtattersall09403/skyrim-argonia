#!/usr/bin/env python3
"""The table a "ready" verdict was judged from: every place in the plugin, each check's verdict, and the game files
each check was run against. Kept as verdicts.json inside the checked game files (infra/gpu-box/places_deploy.sh) and
copied into state/ready.json, so a reader can check "ready" in one look.

  tooling/ready_table.py <checked game files folder>   print the table; exit 1 unless every row is green and was
                                                         judged against these very game files
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def judge(folder: Path) -> tuple[bool, list[str], dict]:
    """(every row green against these game files, the table's lines, the table)."""
    v = folder / "verdicts.json"
    if not v.exists():
        return False, [f"{folder.name}: no table of the checks it was judged from (made before tables were kept)"], {}
    t = json.loads(v.read_text())
    esp = folder / "places/plugin/ArgoniaNWPlaces.esp"
    real = hashlib.sha256(esp.read_bytes()).hexdigest()[:16] if esp.exists() else ""
    lines, ok = [], bool(t.get("places"))
    if t.get("game_files") != real:
        ok = False
        lines.append(f"the table names game files {t.get('game_files')!r}, these are {real!r}")
    held = sorted(json.loads((folder / "places/plugin/build.json").read_text()).get("all_places")
                  or json.loads((folder / "places/plugin/build.json").read_text()).get("held") or [])
    seen = [r["place"] for r in t.get("places", [])]
    if held and sorted(seen) != held:
        ok = False
        lines.append(f"the table names {', '.join(seen)}; the plugin holds {', '.join(held)}")
    for r in t.get("places", []):
        same = r["checked_against"] == real
        red = [f"{k} {v}" for k, v in r["checks"].items() if v != "green"]
        good = same and bool(r["checks"]) and not red
        ok &= good
        why = "green" if good else ("; ".join(red) if same and r["checks"] else
                                    f"checked against other game files ({r['checked_against'] or 'never'})")
        lines.append(f"  {'ok ' if good else 'NO '} {r['place']:<22} {len(r['checks'])} checks  {why}")
    return ok, lines, t


def main(argv: list[str]) -> int:
    ok, lines, _ = judge(Path(argv[0]))
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
