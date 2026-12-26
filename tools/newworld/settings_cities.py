"""The major cities the settings page shows on the map from the start, kept pointing at the world file's own markers.

The FormList ARG_CitiesOnMap (plugin/Argonia/FormLists/ARG_CitiesOnMap - 910001_Argonia.esp.yaml), which ARG_Settings reads
by GetFormFromFile, lists each city of newworld/sources/map/cities_on_map.json by its map marker's form id in
ArgoniaNewWorld.esm. A writing of the world file numbers the markers afresh, so the list is read against the world file after each one:
`check` fails unless the list is exactly the markers ANW_MapMarker_<city>, `fix` writes their current form ids into the
YAML (run by world-build's markers stage). The list of retired markers (ARG_MapMarkersRetired, key "retired") is kept
the same way: its markers are found by editor id, so a name the world file lacks fails.

    python3 -m tools.newworld.settings_cities check|fix [--esm out/newworld/plugin/ArgoniaNewWorld.esm]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
YAML = ROOT / "plugin/Argonia/FormLists/ARG_CitiesOnMap - 910001_Argonia.esp.yaml"
RETIRED_YAML = ROOT / "plugin/Argonia/FormLists/ARG_MapMarkersRetired - 910002_Argonia.esp.yaml"
CITIES = ROOT / "newworld/sources/map/cities_on_map.json"
ESM = ROOT / "out/newworld/plugin/ArgoniaNewWorld.esm"
LINE = re.compile(r"^(- )([0-9A-F]{6}):ArgoniaNewWorld\.esm$")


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
    src = json.loads(CITIES.read_text())
    markers = read_markers(a.esm)
    rc = 0
    for label, yaml, names in (("city", YAML, src["cities"]), ("retired", RETIRED_YAML, src["retired"])):
        rc |= one(a.mode, label, yaml, names, markers)
    return rc


def one(mode: str, label: str, yaml: Path, names: list[str], markers: dict[str, str]) -> int:
    ids = want(markers, names)
    text = yaml.read_text()
    have = held(text)
    if len(have) != len(ids):
        print(f"settings_cities: {yaml.name} holds {len(have)} {label} markers, newworld/sources/map/cities_on_map.json "
              f"names {len(ids)}", file=sys.stderr)
        return 1
    if have == ids:
        print(f"settings_cities: ok, {len(ids)} {label} markers point at their markers")
        return 0
    if mode == "fix":
        yaml.write_text(rewrite(text, ids))
        print(f"settings_cities: fixed {sum(h != w for h, w in zip(have, ids))} of {len(ids)} {label} markers: {' '.join(ids)}")
        return 0
    bad = [f"{c}: {h} (want {w})" for c, h, w in zip(names, have, ids) if h != w]
    print(f"settings_cities: stale {label} markers in {yaml.name}, run fix:\n  " + "\n  ".join(bad), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
