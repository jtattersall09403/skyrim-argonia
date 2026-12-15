"""The major cities the settings page shows on the map from the start, kept pointing at the world file's own markers.

ARG_Settings (plugin/Argonia/Quests/ARG_Settings - 910000_Argonia.esp.yaml) lists each city of
newworld/sources/map/cities_on_map.json by its map marker's form id in ArgoniaNewWorld.esm. A world rebuild numbers the
markers afresh, so the list is read against the world file after each one: `check` fails unless the list is exactly the
markers ANW_MapMarker_<city>, `fix` writes their current form ids into the YAML (run by world-build's markers stage).

    python3 -m tools.newworld.settings_cities check|fix [--esm out/newworld/plugin/ArgoniaNewWorld.esm]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
YAML = ROOT / "plugin/Argonia/Quests/ARG_Settings - 910000_Argonia.esp.yaml"
CITIES = ROOT / "newworld/sources/map/cities_on_map.json"
ESM = ROOT / "out/newworld/plugin/ArgoniaNewWorld.esm"
LINE = re.compile(r"^(\s*Object: )([0-9A-F]{6}):ArgoniaNewWorld\.esm$")


def marker_id(city: str) -> str:
    return "ANW_MapMarker_" + city.replace("-", "_")


def want(markers: dict[str, str], cities: list[str]) -> list[str]:
    """The form ids (6 hex digits) the list must hold, in the cities' order; a missing marker is an error."""
    miss = [c for c in cities if marker_id(c) not in markers]
    if miss:
        raise SystemExit(f"settings_cities: no map marker in the world file for {', '.join(miss)}")
    return [markers[marker_id(c)] for c in cities]


def held(text: str) -> list[str]:
    return [m.group(2) for line in text.splitlines() if (m := LINE.match(line))]


def rewrite(text: str, ids: list[str]) -> str:
    lines, it = text.splitlines(keepends=True), iter(ids)
    out = []
    for line in lines:
        m = LINE.match(line.rstrip("\n"))
        out.append(f"{m.group(1)}{next(it)}:ArgoniaNewWorld.esm\n" if m else line)
    return "".join(out)


def read_markers(esm: Path) -> dict[str, str]:
    from tools.argonia_world.esm import Plugin
    p = Plugin.read(esm, {"WRLD"})
    return {r.edid: f"{r.formid & 0xFFFFFF:06X}" for r in p.records("REFR")
            if r.edid and r.edid.startswith("ANW_MapMarker_")}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("check", "fix"))
    ap.add_argument("--esm", type=Path, default=ESM)
    a = ap.parse_args(argv)
    cities = json.loads(CITIES.read_text())["cities"]
    ids = want(read_markers(a.esm), cities)
    text = YAML.read_text()
    have = held(text)
    if len(have) != len(ids):
        print(f"settings_cities: the YAML holds {len(have)} city markers, the cities are {len(ids)}", file=sys.stderr)
        return 1
    if have == ids:
        print(f"settings_cities: ok, {len(ids)} cities point at their markers")
        return 0
    if a.mode == "fix":
        YAML.write_text(rewrite(text, ids))
        print(f"settings_cities: fixed {sum(h != w for h, w in zip(have, ids))} of {len(ids)}: {' '.join(ids)}")
        return 0
    bad = [f"{c}: {h} (want {w})" for c, h, w in zip(cities, have, ids) if h != w]
    print("settings_cities: stale city markers, run fix:\n  " + "\n  ".join(bad), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
