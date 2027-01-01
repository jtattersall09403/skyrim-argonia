"""The census's tables as one: each record as the last plugin of the list has it. `World(plugins)`: bases, cells, watr, and
the references as arrays of numbers (a base's and a cell's key by its number in `keys`), so the whole game is about 100 MB."""
from __future__ import annotations

import json
from functools import cached_property
from pathlib import Path

import numpy as np

from tools.water.census import GAME, OUT


def rows(p: Path):
    with p.open() as f:
        for x in f:
            yield json.loads(x)


class World:
    def __init__(self, plugins: list[str] = GAME, out: Path = OUT):
        self.plugins, self.out = plugins, out
        self.bases = self._last("bases")
        self.cells = self._last("cells")
        w = self._last("watr")
        self.watr = {k: v for k, v in w.items() if v["what"] == "watr"}
        self.worlds = {k: v for k, v in w.items() if v["what"] == "world"}
        names: dict[str, int] = {}
        ids, base, cell, pos = [], [], [], []
        for n in plugins:
            z = np.load(out / f"{n}.refs.npz")
            own = np.array([names.setdefault(m, len(names)) for m in [*z["masters"].tolist(), n]], "u8")

            def wide(v, own=own):
                return own[np.minimum(v >> 24, len(own) - 1)] << np.uint64(24) | (v & 0xFFFFFF).astype("u8")
            keys = np.array([names.setdefault(k.split(":")[1], len(names)) << 24 | int(k.split(":")[0], 16) for k in z["keys"].tolist()], "u8")
            ids.append(wide(z["id"]))
            base.append(keys[z["base"]] if len(keys) else np.zeros(0, "u8"))
            cell.append(wide(z["cell"]))
            pos.append(z["pos"])
        self.names = list(names)
        ids, base, cell, pos = (np.concatenate(x) for x in (ids, base, cell, pos))
        _, at = np.unique(ids[::-1], return_index=True)
        at = np.sort(len(ids) - 1 - at)
        self.ids, self.base, self.cell, self.pos = ids[at], base[at], cell[at], pos[at]
        self._order = np.argsort(self.base, kind="stable")
        self._sorted = self.base[self._order]

    def _last(self, what: str) -> dict[str, dict]:
        return {r["id"]: r for n in self.plugins for r in rows(self.out / f"{n}.{what}.jsonl")}

    def key(self, v) -> str:
        return f"{int(v) & 0xFFFFFF:06X}:{self.names[int(v) >> 24]}"

    def num(self, key: str) -> int:
        f, n = key.split(":")
        return self.names.index(n) << 24 | int(f, 16) if n in self.names else -1

    def of(self, base: str) -> np.ndarray:
        """The references of a base, by their place in the arrays."""
        v = np.uint64(max(self.num(base), 0))
        return self._order[np.searchsorted(self._sorted, v):np.searchsorted(self._sorted, v, "right")]

    @cached_property
    def extra(self) -> dict[str, dict]:
        return self._last("extra")

    @cached_property
    def snd(self) -> dict[str, dict]:
        return self._last("snd")

    def space(self, i) -> str:
        """The room (its cell) or the outdoor world a reference stands in."""
        k = self.key(self.cell[i])
        c = self.cells.get(k)
        return "?" if not c else (c["edid"] or k) if c["flags"] & 1 else c["world"] or k

    def indoors(self, i) -> bool:
        return bool(self.cells.get(self.key(self.cell[i]), {"flags": 0})["flags"] & 1)
