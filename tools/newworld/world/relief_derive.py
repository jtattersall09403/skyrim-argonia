"""The arrays every reader of heights reads over the new hills (tools/newworld/world/relief_read.py), derived from the
base by the base's own formulas (landcover's slope, micro relief and cliff rule); run by the ground-patch stage."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

from tools.newworld import landcover as L
from tools.newworld.world.relief_read import BAND, HALO, NAMES, STEP_UNITS, hand_rows, hand_steps, manifest


def _save(p: Path, a: np.ndarray) -> None:
    tmp = p.with_name(p.name + ".tmp.npy")
    np.save(tmp, a)
    os.replace(tmp, p)


def derive(out: Path) -> dict:
    out = Path(out)
    m = manifest(out)
    rd = out / "relief/read"
    done = rd / "done.json"
    if m is None:      # off: the readers read the base; the record says so, for the stages that read it
        rd.mkdir(parents=True, exist_ok=True)
        for f in rd.glob("*.npy"):
            f.unlink()
        doc = {"key": None, "off": True}
        done.write_text(json.dumps(doc))
        return doc
    hand = hand_rows(out)                                     # the ground laid by hand stands in what every reader reads
    hk = hashlib.sha256(json.dumps(hand, sort_keys=True).encode()).hexdigest()[:16] if hand else None
    was = json.loads(done.read_text()) if done.exists() else {}
    if was.get("key") == m["key"] and was.get("hand") == hk:
        return was
    if m.get("content") and was.get("content") == m["content"] and was.get("hand") == hk:
        doc = dict(was, key=m["key"])    # the same heights: what was derived from them stands
        done.write_text(json.dumps(doc, indent=1))
        return doc
    rd.mkdir(parents=True, exist_ok=True)
    if done.exists():
        done.unlink()
    delta = np.load(out / "relief/delta.npy", mmap_mode="r")
    hm0 = np.load(out / NAMES["heightmap"], mmap_mode="r")
    lim0 = np.load(out / NAMES["limited"], mmap_mode="r")
    sl0 = np.load(out / NAMES["slope"], mmap_mode="r")
    rf0 = np.load(out / NAMES["relief"], mmap_mode="r")
    hb0 = np.load(out / NAMES["habitat"], mmap_mode="r")
    flags = np.load(out / "landcover/flags.npy", mmap_mode="r")   # bit 1: water
    legend = json.loads((out / "landcover/legend.json").read_text())
    H, W = hm0.shape
    assert delta.shape == (H, W), (delta.shape, (H, W))
    laid = hand_steps(out, (H, W), *legend["origin_world"])
    if laid is not None:
        delta = np.asarray(delta, np.int32) + laid
    habs = legend["habitats"][1:]
    cliff = legend["habitats"].index("cliff_face")
    fields = L.Fields((H, W), habs + ["_band", "_stand", "_glade"])
    outs = {n: np.lib.format.open_memmap(rd / f"{n}.tmp.npy", "w+", a.dtype, (H, W))
            for n, a in (("heightmap", hm0), ("limited", lim0), ("slope", sl0), ("relief", rf0), ("habitat", hb0))}
    counts = {"samples_changed": 0, "cliff_added": 0, "slope_raised": 0}
    for r0 in range(0, H, BAND):
        r1 = min(r0 + BAND, H)
        a0, a1 = max(r0 - HALO, 0), min(r1 + HALO, H)
        d = np.asarray(delta[a0:a1], np.int32)
        k = slice(r0 - a0, r0 - a0 + (r1 - r0))
        outs["limited"][r0:r1] = (np.asarray(lim0[r0:r1], np.int64) + d[k]).astype(lim0.dtype)
        if not d.any():
            outs["heightmap"][r0:r1] = hm0[r0:r1]
            for n, a in (("slope", sl0), ("relief", rf0), ("habitat", hb0)):
                outs[n][r0:r1] = a[r0:r1]
            continue
        # where the relief lifts the ground, the heights are the LAND's own (the limited steps + the layer, x 8), so a
        # thing seated on them sits on the ground the game draws; elsewhere the base's heights as they are
        lim_d = (np.asarray(lim0[a0:a1], np.float32) + d) * STEP_UNITS
        h = np.where(d != 0, lim_d, np.asarray(hm0[a0:a1], np.float32)).astype(np.float32)
        outs["heightmap"][r0:r1] = h[k]
        near = ndi.maximum_filter(d != 0, size=2 * HALO // 4 + 1)[k]   # samples a change can reach through the filters
        hs = ndi.gaussian_filter(h, 1.5)
        gy, gx = np.gradient(hs, L.SAMPLE)
        slope = np.clip(np.rint(np.degrees(np.arctan(np.hypot(gx, gy)))), 0, 90).astype(np.uint8)[k]
        relief = L.micro_relief(hs)[k]
        s, rr, hb = np.array(sl0[r0:r1]), np.array(rf0[r0:r1]), np.array(hb0[r0:r1])
        s[near], rr[near] = slope[near], relief[near]
        counts["slope_raised"] += int((slope[near] > sl0[r0:r1][near]).sum())
        counts["samples_changed"] += int((d[k] != 0).sum())
        idx = np.nonzero(near & ((np.asarray(flags[r0:r1]) & 1) == 0) & (hb != 0))
        if idx[0].size:
            rrr = (idx[0] + r0).astype(np.float32)
            ccc = idx[1].astype(np.float32)
            wr, wc = fields.coords(rrr, ccc)
            nb = fields.at("_band", wr, wc)
            c = s[idx] >= 29 + 3 * nb
            new = c & (hb[idx] != cliff)
            counts["cliff_added"] += int(new.sum())
            hb[idx[0][c], idx[1][c]] = cliff
        outs["slope"][r0:r1], outs["relief"][r0:r1], outs["habitat"][r0:r1] = s, rr, hb
    for n, a in outs.items():
        a.flush()
        del a
        os.replace(rd / f"{n}.tmp.npy", rd / f"{n}.npy")
    doc = {"key": m["key"], "content": m.get("content"), **({"hand": hk} if hk else {}), **counts}
    done.write_text(json.dumps(doc, indent=1))
    print(f"relief read: {counts}")
    return doc




def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=Path("out/newworld"))
    derive(ap.parse_args(argv).out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
