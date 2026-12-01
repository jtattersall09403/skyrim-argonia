"""The sea's waves on the shore, as Skyrim plays them: sound markers on the waterline, never a region's sound
(docs/design/soundscape.md "Shore waves").

    python3 -m tools.newworld.world.shore_sound [--out out/newworld/plugin] [--landcover <dir>]   (run by the rebuild's `mist` stage)

Writes `<out>/refs/shore/cy<+NNN>.jsonl` in the placed-refs hook (world/cells.py's format) and its manifest.

Measured in Skyrim.esm (ArgoniaPlugin `wavestudy`): no region of Skyrim plays the coast's waves. They are 74 placed
`AMBWaterCoastWavesLP` markers along Tamriel's sea coasts, on the water's surface at the waterline (the marker's z the
water's, the land under it a median 2 m below), a median 6,065 units (87 m) from the next; its descriptor plays on
SOMStereoRad04000, full to 150 units and silent at 4,000 units (57 m), falling to half within the first quarter.
Beside them 33 `AMBWaterCoastWavesDistantLP` markers, a median 12,537 units apart, on SOMMono10000LinearCoastWaves
(silent at the marker, loudest half way out, silent at 12,383 units, 177 m): the far sea heard from up the beach.

Ours the same: the sea's waterline is every land sample beside sea water (ocean, shallow coast, bay; not an estuary,
a river or a lake), read from the fixed base's landcover; the province is cut into squares of each marker's spacing and
each square with a waterline takes one marker on the waterline sample nearest its centre, at the water's height. A
pair closer than half the spacing keeps the first. So the waves are heard within 57 m of a sea shore and the far sea
within 177 m, and nowhere inland, whatever the region.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

REPO = Path(__file__).resolve().parents[3]
LC = REPO / "out/newworld/landcover"   # the fixed base's landcover (a module path: the small world re-roots it)
SEA_KINDS = ("ocean", "shallow-coast", "bay")
# (base, spacing in units): Skyrim's two markers and their median spacing along its coasts
MARKERS = (("Skyrim.esm:AMBWaterCoastWavesLP", 6065.0), ("Skyrim.esm:AMBWaterCoastWavesDistantLP", 12537.0))
HEARD_UNITS = {"Skyrim.esm:AMBWaterCoastWavesLP": 4000, "Skyrim.esm:AMBWaterCoastWavesDistantLP": 12383}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def waterline(kind, flags, kinds: list[str]) -> np.ndarray:
    """Land samples with sea water among their eight neighbours."""
    water = (np.asarray(flags) & 1) == 1
    sea = water & np.isin(np.asarray(kind), [kinds.index(k) for k in SEA_KINDS if k in kinds])
    return ~water & ndi.binary_dilation(sea, structure=np.ones((3, 3), bool))


def pick(edge: np.ndarray, spacing_samples: float) -> list[tuple[int, int]]:
    """One waterline sample per square of the spacing, nearest the square's centre; a pair under half the spacing apart
    keeps the first (row-major order of the squares)."""
    rows, cols = np.nonzero(edge)
    s = spacing_samples
    sq = (rows // s).astype(np.int64) * 100000 + (cols // s).astype(np.int64)
    d = (rows % s - s / 2) ** 2 + (cols % s - s / 2) ** 2
    order = np.lexsort((d, sq))
    first = np.ones(len(order), bool)
    first[1:] = sq[order][1:] != sq[order][:-1]
    chosen = [(int(rows[i]), int(cols[i])) for i in order[first]]
    kept, grid = [], {}
    for r, c in chosen:
        g = (int(r // s), int(c // s))
        near = [p for dy in (-1, 0, 1) for dx in (-1, 0, 1) for p in grid.get((g[0] + dy, g[1] + dx), [])]
        if any((r - p[0]) ** 2 + (c - p[1]) ** 2 < (s / 2) ** 2 for p in near):
            continue
        kept.append((r, c))
        grid.setdefault(g, []).append((r, c))
    return kept


def build(out: Path, lc: Path) -> dict:
    man = json.loads((out / "land/manifest.json").read_text())
    legend = json.loads((lc / "legend.json").read_text())
    if legend["build_id"] != man["build_id"]:
        raise RuntimeError("landcover is another terrain build: rerun landcover")
    sample = float(legend["sample_units"]) if not isinstance(legend["sample_units"], dict) else 128.0
    ox, oy = legend["origin_world"]
    edge = waterline(np.load(lc / "kind.npy", mmap_mode="r"), np.load(lc / "flags.npy", mmap_mode="r"), legend["kinds"])
    water_z = float(man["grid"]["water"])
    region = np.load(lc / "region.npy", mmap_mode="r")
    by_row, counts, by_region = {}, Counter(), Counter()
    for base, spacing in MARKERS:
        for r, c in pick(edge, spacing / sample):
            x, y = ox + (c + 0.5) * sample, oy - (r + 0.5) * sample
            cy = int(np.floor(y / 4096))
            by_row.setdefault(cy, []).append(json.dumps({"base": base, "x": round(x, 1), "y": round(y, 1), "z": round(water_z, 1),
                                                         "rx": 0, "ry": 0, "rz": 0, "scale": 1.0}))
            counts[base] += 1
            by_region[legend["regions"][int(region[r, c])]] += 1
    d = out / "refs/shore"
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.jsonl"):
        old.unlink()
    for cy, lines in sorted(by_row.items()):
        (d / f"cy{cy:+04d}.jsonl").write_text("\n".join(lines) + "\n")
    res = {"build_id": man["build_id"], "refs": int(sum(counts.values())), "by_base": dict(counts), "by_region": dict(sorted(by_region.items())),
           "waterline_samples": int(edge.sum()), "heard_units": HEARD_UNITS}
    (d / "manifest.json").write_text(json.dumps(res, indent=1))
    log(f"shore sound: {res['refs']} markers {dict(counts)} on {res['waterline_samples']} waterline samples")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=REPO / "out/newworld/plugin")
    ap.add_argument("--landcover", type=Path, default=None)
    a = ap.parse_args(argv)
    build(a.out, a.landcover or LC)
    return 0


if __name__ == "__main__":
    sys.exit(main())
