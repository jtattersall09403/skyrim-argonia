"""The key of the quests' placement check (PlaceCheck.cs `placecheck`): what it reads, so a reseed that moved none of it
reuses the last verdict and output in place of its four passes over the load order (about 100 s).

It reads: the quests plugin's records but its talk and quests (the refs it places, their bases, models and cells:
DIAL, INFO, QUST, DLBR, DLVW and SCEN are not read), of the places plugin what the quests' view holds
(places_view.py: the records named and the cells and squares round the placements), every other plugin of the load
order (our own by content, the large staged masters by size and time), and the tool's build (its folder is named by its sources' hash).

    python3 -m tools.questform.placecheck_key <quests esp> <tool dir> <load order...>   prints the key
"""
import hashlib
import sys
from pathlib import Path

from tools.argonia_world.esm import Plugin
from tools.questform import places_view

UNREAD = {"DIAL", "INFO", "QUST", "DLBR", "DLVW", "SCEN"}


def key(quests: Path, tool: str, order: list[Path]) -> str:
    h = hashlib.sha256(tool.encode() + b"\0")
    pl = Plugin.read(quests)
    h.update("\0".join(pl.masters).encode())
    for r in pl.records():
        if r.sig not in UNREAD:
            places_view._whole(h, r)
    places = [p for p in order if p.name == "ArgoniaNWPlaces.esp"]
    for p in order:
        if p in places or p.resolve() == quests.resolve():
            continue
        st = p.stat()
        if st.st_size < 32 << 20:   # our own plugins (rebuilt, so their times move) by content
            h.update(p.name.encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest())
        else:                       # the game's and the mods' masters, staged once, by size and time
            h.update(f"{p.name}\0{st.st_size}\0{st.st_mtime_ns}\0".encode())
    for p in places:   # the places plugin by what the quests read of it, never its whole bytes
        h.update(places_view.digest(p, [quests]).encode())
    return h.hexdigest()[:16]


if __name__ == "__main__":
    print(key(Path(sys.argv[1]), sys.argv[2], [Path(a) for a in sys.argv[3:]]))
