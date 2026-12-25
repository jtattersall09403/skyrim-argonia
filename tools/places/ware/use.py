"""What makes a bed or a seat of ours one a person can use, worked out from its row in the shape table.

In the game's own files two things do it together: the model carries a furniture marker on its root (a spot, a heading,
lie or sit, and the sides a person gets on from) and the record is a FURN whose flags say the same. A builder gives the
row's `lie` or `sit` and its `enter`; `use_of` turns them into the marker (build.seated writes it into the model) and the
held record the piece's own is copied from (kit_intake.statics keeps it as `copy`).

Read from Skyrim.esm's models on 23 December 2026: all 13 raised beds have the marker 37.093 units over the floor, over
surfaces from 0.47 to 0.65 m, its heading away from the head and the pillow's middle 0.72 to 0.77 m from it; a sitter looks
along the heading and is marked 34 units up over a seat of 0.42 to 0.46 m.
"""
from __future__ import annotations

import math

UNITS = 70.0
LIE, SIT = 2, 1
BED_Z, SEAT_Z = 37.0931, 34.0033
TO_PILLOW = 0.73      # from the lie marker to the pillow's middle
RAISED = 0.35         # a lying surface lower than this is a mat on the floor
WAY = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}
BED, MAT = "Skyrim.esm:030091", "Skyrim.esm:01899D"            # CommonBed01, BedrollHay01
SEATS = {(1, 13): "Skyrim.esm:02EC1C", (1, 1): "Skyrim.esm:06B691", (2, 1): "Skyrim.esm:0C2A00",
         (2, 3): "Skyrim.esm:0A4AD6", (3, 1): "Skyrim.esm:02E6CF"}  # {(persons, entry sides): a held seat marked so}


def _bits(sides, h: float) -> int:
    """The entry sides as the marker says them: 1 before, 2 behind, 4 to the right, 8 to the left of its heading."""
    c, s, out = math.cos(h), math.sin(h), 0
    for x, y in (WAY[k] for k in sides):
        across, ahead = x * c - y * s, x * s + y * c
        out |= (4 if across > 0 else 8) if abs(across) > abs(ahead) else (1 if ahead > 0 else 2)
    return out


def use_of(row: dict) -> dict:
    """{sig, copy, name, markers} for a row of the table that is a made bed or seat, {} for anything else."""
    if row["kind"] not in ("bed", "seat"):
        return {}
    said = row.get("lie" if row["kind"] == "bed" else "sit")
    if not said:
        raise ValueError(f"{row.get('form')}: a {row['kind']} says `{'lie' if row['kind'] == 'bed' else 'sit'}`")
    sides = {e["side"] for e in row["enter"]}
    if row["kind"] == "bed":
        hx, hy = WAY[said["head"]]
        h = math.atan2(-hx, -hy)
        px, py = said["pillow"]
        raised = said["z"] >= RAISED
        at = (round((px - hx * TO_PILLOW) * UNITS, 4), round((py - hy * TO_PILLOW) * UNITS, 4), BED_Z if raised else round(said["z"] * UNITS, 4))
        return dict(sig="FURN", copy=BED if raised else MAT, name="Bed", markers=[(*at, h, LIE, _bits(sides, h))])
    fx, fy = WAY[said["faces"]]
    h = math.atan2(fx, fy)
    bits, n = _bits(sides, h), len(said["at"])
    if (n, bits) not in SEATS:      # a bench got onto from its front, or from before and behind it: the game's have no other
        bits = 3 if n == 2 and bits & 3 == 3 else 13 if n == 1 and bits & 13 == 13 else 1      # a stool open all round: before and both sides
    if (n, bits) not in SEATS:
        raise ValueError(f"{row.get('form')}: no held seat takes {n} persons")
    z = SEAT_Z + max(0.0, round((said["z"] - 0.46) * UNITS, 4))
    return dict(sig="FURN", copy=SEATS[n, bits], name="Chair" if n == 1 else "Bench",
                markers=[(round(x * UNITS, 4), round(y * UNITS, 4), z, h, SIT, bits) for x, y in said["at"]])
