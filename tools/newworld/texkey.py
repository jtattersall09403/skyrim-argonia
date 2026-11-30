"""The data-relative texture path the engine reads, for the read-back's texture rows (tools/newworld/verify.py).

A nif may name its author's absolute path (Mud Mother Grove: `...\\Data\\Textures\\GV_Textures\\...`): the path is read
from the last folder named `textures`, never from a folder that only ends in the word (`gv_textures`).
`use()` sets this reading on tools/newworld/place/texsets.py in the read-back's own process; the place stage adopts it
at its next rebuild (docs/phases/owner-111.md)."""
from __future__ import annotations


def tex_key(p: str) -> str:
    p = p.lower().replace("/", "\\").strip()
    i = ("\\" + p).rfind("\\textures\\")
    return p[i:] if i >= 0 else "textures\\" + p.lstrip("\\")


def use() -> None:
    from tools.newworld.place import texsets
    texsets.tex_key = tex_key
