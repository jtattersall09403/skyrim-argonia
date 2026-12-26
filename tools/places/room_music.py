"""Every room of ours plays the new world's own music: a room's music type (CELL XCMO) is a type of the world file
(ArgoniaNewWorld.esm), never a source cell's carried type (Skyrim's, King of the Murkmire's or its copy in our plugin,
all of which hold Skyrim's tracks) and never none (the room then plays whatever the engine falls back to). Decision 0012
keeps vanilla music out of the new world; the place build sets each room's type (ArgoniaPlaces Write.RoomMusic).

A room whose space says `"music": "hall"` (a seat of rule) or `"tavern"` (an inn or lodge) plays its place's type of
that kind, a type of the world file in the kind's range (NewWorldMusic.RoomMusic), once the place's pieces of the kind
are made (newworld/sources/music/pieces.json, role `hall music` or `tavern music`); until then it plays the place's
own (docs/design/music.md "Hall music", "Tavern music"). A type the world file was written too early to hold is made in
our plugin by the place build, under the same editor id (Write.OwnMusic, from `table` beside the plugin).

    python3 -m tools.places.room_music [ArgoniaNWPlaces.esp]    # one line per faulty room; exit 1 when any
"""
from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

WORLD = "ArgoniaNewWorld.esm"
KIND_IDS = {"hall": (0x0901E2, 0x0901F0), "tavern": (0x0901F1, 0x0901FF)}   # a place's type of the kind (idspace row `music`)
PREFIX = {"hall": "ANW_MUSHall_", "tavern": "ANW_MUSTavern_"}
PIECES = Path(__file__).resolve().parents[2] / "newworld" / "sources" / "music" / "pieces.json"
ESP = Path(__file__).resolve().parents[2] / "out" / "places" / "plugin" / "ArgoniaNWPlaces.esp"


def _subs(d: bytes) -> list[tuple[bytes, bytes]]:
    out, i = [], 0
    while i < len(d):
        n, s = d[i:i + 4], struct.unpack_from("<H", d, i + 4)[0]
        if n == b"XXXX":
            big = struct.unpack_from("<I", d, i + 6)[0]; i += 10
            out.append((d[i:i + 4], d[i + 6:i + 6 + big])); i += 6 + big; continue
        out.append((n, d[i + 6:i + 6 + s])); i += 6 + s
    return out


def rooms(data: bytes) -> tuple[list[str], list[tuple[str, int | None]]]:
    """The plugin's masters and each interior cell's (editor id, music form id as written, or None)."""
    hsz = struct.unpack_from("<I", data, 4)[0]
    masters = [v[:-1].decode("cp1252") for n, v in _subs(data[24:24 + hsz]) if n == b"MAST"]
    found: list[tuple[str, int | None]] = []

    def walk(o: int, end: int) -> None:
        while o < end:
            if data[o:o + 4] == b"GRUP":
                sz = struct.unpack_from("<I", data, o + 4)[0]; walk(o + 24, o + sz); o += sz; continue
            sz, fl = struct.unpack_from("<II", data, o + 4)
            if data[o:o + 4] == b"CELL":
                body = data[o + 24:o + 24 + sz]
                if fl & 0x40000:
                    body = zlib.decompress(body[4:])
                d = dict(_subs(body))
                if "XCLC".encode() not in d:
                    edid = d.get(b"EDID", b"?\0")[:-1].decode("cp1252")
                    found.append((edid, struct.unpack("<I", d[b"XCMO"])[0] if b"XCMO" in d else None))
            o += 24 + sz

    walk(24 + hsz, len(data))
    return masters, found


def own_types(data: bytes) -> dict[int, str]:
    """{form id without its plugin: editor id} of the hall and tavern types this plugin makes itself."""
    out: dict[int, str] = {}
    o = 24 + struct.unpack_from("<I", data, 4)[0]
    while o < len(data):
        sz = struct.unpack_from("<I", data, o + 4)[0]
        if data[o + 8:o + 12] == b"MUSC":
            i = o + 24
            while i < o + sz:
                n, fl, fid = struct.unpack_from("<III", data, i + 4)
                body = data[i + 24:i + 24 + n]
                edid = dict(_subs(zlib.decompress(body[4:]) if fl & 0x40000 else body)).get(b"EDID", b"?\0")[:-1].decode("cp1252")
                if edid.startswith(tuple(PREFIX.values())):
                    out[fid & 0xFFFFFF] = edid
                i += 24 + n
        o += sz
    return out


def table(pieces: Path = PIECES) -> dict[str, dict[str, list[str]]]:
    """kind -> a place, as its type's editor id writes it -> its made pieces in order: what the place build's writer reads."""
    import json
    out: dict[str, dict[str, list[str]]] = {k: {} for k in KIND_IDS}
    for p in json.loads(pieces.read_text())["pieces"]:
        kind = str(p.get("role") or "").removesuffix(" music")
        if kind in out and not p.get("pending"):
            out[kind].setdefault(p["place"].replace("-", "_"), []).append(p["id"])
    return out


def faults(data: bytes) -> list[str]:
    masters, found = rooms(data)
    own = own_types(data)
    bad = []
    for edid, fid in found:
        if edid.endswith("_MerchantChests"):
            continue   # a traders' holding cell no player enters (Skyrim's merchant chest cells have no music either)
        if fid is None:
            bad.append(f"{edid}: no music type (the room must play the place's own)")
            continue
        idx = fid >> 24
        owner = masters[idx] if idx < len(masters) else "this plugin"
        if owner != WORLD and not (idx == len(masters) and fid & 0xFFFFFF in own):
            bad.append(f"{edid}: music type {fid & 0xFFFFFF:06X} of {owner}, not one of {WORLD}'s")
    return bad


def made(kind: str, pieces: Path = PIECES) -> set[str]:
    """The places whose pieces of the kind are made (one is enough for their type to exist)."""
    import json
    return {p["place"] for p in json.loads(pieces.read_text())["pieces"]
            if p.get("role") == f"{kind} music" and not p.get("pending")}


def kind_faults(data: bytes, rooms_of: dict[str, tuple[str, str]], done: dict[str, set[str]] | None = None) -> list[str]:
    """rooms_of: a room's editor id -> (its kind, hall or tavern; its place). Each such room of a place whose pieces of
    the kind are made must play a type of that kind of the world file, or its own type made in this plugin."""
    done = {k: made(k) for k in KIND_IDS} if done is None else done
    masters, found = rooms(data)
    own = own_types(data)
    bad = []
    for edid, fid in found:
        if edid not in rooms_of:
            continue
        kind, place = rooms_of[edid]
        if place not in done.get(kind, set()):
            continue
        idx = None if fid is None else fid >> 24
        owner = masters[idx] if idx is not None and idx < len(masters) else None
        lo, hi = KIND_IDS[kind]
        if idx == len(masters) and own.get(fid & 0xFFFFFF) == PREFIX[kind] + place.replace("-", "_"):
            continue
        if owner != WORLD or not lo <= fid & 0xFFFFFF <= hi:
            got = "none" if fid is None else f"{fid & 0xFFFFFF:06X} of {owner or 'this plugin'}"
            bad.append(f"{edid}: a {kind} of {place} plays {got}, not its {kind} type ({PREFIX[kind]}{place.replace('-', '_')})")
    return bad


@__import__("tools.places.heavy_lock", fromlist=["heavy_main"]).heavy_main("room-music")
def main(argv: list[str]) -> int:
    esp = Path(argv[0]) if argv else ESP
    bad = faults(esp.read_bytes())
    for b in bad:
        print("FAIL room music:", b)
    print(f"room music: {len(bad)} rooms of {esp.name} not on the new world's own music")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
