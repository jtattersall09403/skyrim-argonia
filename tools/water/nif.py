"""Every block of a Skyrim model as plain values, read by the format's own published description (NifTools' nif.xml).

    n = nif.read(data)          n.blocks: [Block(type, name, fields...)]; n.bad: blocks whose length did not come out right
    n.root, n.world(i)          a block's place in the model: (3x3 turn times scale, shift)

The game's own readers in this repository (nifdump, nifly) give shapes and textures; a moving sheet of water also needs
its controllers, their keys and its particle systems, which only the whole description covers. Each block's length is in
the file's header, so a block read wrongly is known: it is listed in `bad` and the next one is still read right.
"""
from __future__ import annotations

import re
import struct
import urllib.request
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

import numpy as np

XML = Path.home() / ".argonia" / "ref" / "nif.xml"
URL = "https://raw.githubusercontent.com/niftools/nifxml/develop/nif.xml"
BASIC = {"uint64": "Q", "int64": "q", "ulittle32": "I", "uint": "I", "int": "i", "ushort": "H", "short": "h", "char": "B",
         "sbyte": "b", "byte": "B", "normbyte": "B", "bool": "B", "BlockTypeIndex": "H", "FileVersion": "I", "float": "f",
         "hfloat": "e", "Ptr": "i", "Ref": "i", "StringOffset": "I", "NiFixedString": "i"}
OPS = {"#ADD#": "+", "#SUB#": "-", "#MUL#": "*", "#DIV#": "//", "#AND#": " and ", "#OR#": " or ", "#LT#": "<", "#GT#": ">",
       "#LTE#": "<=", "#GTE#": ">=", "#EQ#": "==", "#NEQ#": "!=", "#RSH#": ">>", "#LSH#": "<<", "#BITAND#": "&", "#BITOR#": "|",
       "&&": " and ", "||": " or "}


def _ver(s: str) -> int:
    p = [int(x) for x in s.lstrip("V").replace("_", ".").split(".")]
    p += [0] * (4 - len(p))
    return p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3]


class Format:
    def __init__(self, path: Path):
        root = ET.parse(path).getroot()
        self.verexpr = {v.get("token"): v.get("string") for t in root.iter("token") for v in t if t.get("name") == "verexpr"}
        self.kinds: dict[str, tuple] = {}
        for e in root:
            n = e.get("name")
            if e.tag in ("enum", "bitflags", "bitfield"):
                self.kinds[n] = ("basic", BASIC[e.get("storage")])
            elif e.tag in ("struct", "niobject"):
                self.kinds[n] = (e.tag, e.get("inherit"), [dict(f.attrib) for f in e if f.tag == "field"])
        for n, c in BASIC.items():
            self.kinds[n] = ("basic", c)
        self.enums = {e.get("name"): {int(o.get("value"), 0): o.get("name") for o in e if o.tag == "option"}
                      for e in root if e.tag == "enum"}

    def is_a(self, t: str, base: str) -> bool:
        while t and t != base:
            t = self.kinds[t][1]
        return t == base

    def fields(self, t: str) -> list[dict]:
        k = self.kinds[t]
        return (self.fields(k[1]) if k[1] else []) + k[2]

    @lru_cache(None)
    def expr(self, s: str):
        """An expression of the description as a function of (fields read so far, the argument, the versions)."""
        for _ in range(3):
            for a, b in self.verexpr.items():
                s = s.replace(a, b)
        s = s.replace("#VER#", "V[0]").replace("#USER#", "V[1]").replace("#BSVER#", "V[2]").replace("#ARG#", "A")
        out, i = "", 0
        for a, b in OPS.items():
            s = s.replace(a, b)
        s = re.sub(r"!(?!=)", " not ", s)
        tok = re.compile(r"\s+|V\[\d\]|0x[0-9A-Fa-f]+|\d+\.\d+\.\d+\.\d+|\d+(?:\.\d+)?|and\b|or\b|not\b|A\b|[()<>=!&|+*/-]+|[A-Za-z][\w ]*\w|[A-Za-z]")
        while i < len(s):
            m = tok.match(s, i)
            if not m:
                raise ValueError(f"cannot read the expression {s!r} at {i}")
            t, i = m.group(), m.end()
            if t.count(".") == 3:
                t = str(_ver(t))
            elif t[0].isalpha() and t not in ("and", "or", "not", "A") and not t.startswith("V["):
                w = re.split(r"\s+(and|or|not)\b", t, maxsplit=1)      # a name runs up to the next word of logic
                if len(w) > 1:
                    i = m.start() + len(w[0])
                    t = w[0]
                t = "V[0]" if t.strip() == "Version" else f"F.get({t.strip()!r}, 0)"
            out += t
        return eval(f"lambda F, A, V: {out.strip()}")      # noqa: S307 - the published description, not a game file


@lru_cache(1)
def fmt() -> Format:
    if not XML.exists():
        XML.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL) as r:
            XML.write_bytes(r.read())
    return Format(XML)


class Block(dict):
    type = ""
    index = 0

    @property
    def name(self) -> str:
        return self.get("Name") or ""


class Nif:
    def __init__(self, data: bytes, verts: bool = True):
        self.d, self.f, self.verts = data, fmt(), verts
        self.o = data.index(b"\n") + 1
        ver, _end = self._u("IB")
        user, count, bs = self._u("III")
        self.V = (ver, user, bs)
        if ver != 0x14020007:
            raise ValueError(f"version {ver:08x}")
        for _ in range(3 if bs < 130 else 4):
            self.o += 1 + self.d[self.o]
        types = [self._str() for _ in range(self._u("H")[0])]
        idx = self._u(f"{count}H")
        size = self._u(f"{count}I")
        nstr, _ = self._u("II")
        self.strings = [self._str() for _ in range(nstr)]
        self.o += 4 + 4 * struct.unpack_from("<I", data, self.o)[0]
        self.blocks: list[Block] = []
        self.bad: list[str] = []
        for i in range(count):
            t, start = types[idx[i] & 0x7FFF], self.o
            b = Block()
            b.type, b.index = t, i
            try:
                self._fields(self.f.fields(t), b, 0, t)
                if self.o != start + size[i]:
                    self.bad.append(f"{i} {t}: {self.o - start} of {size[i]} bytes")
            except (KeyError, struct.error, ValueError, IndexError, OverflowError) as e:
                self.bad.append(f"{i} {t}: {type(e).__name__} {e}")
            self.o = start + size[i]
            self.blocks.append(b)
        self.up: dict[int, int] = {}
        for b in self.blocks:
            for c in b.get("Children", ()):
                if c >= 0:
                    self.up[int(c)] = b.index

    def _u(self, f: str):
        v = struct.unpack_from("<" + f, self.d, self.o)
        self.o += struct.calcsize("<" + f)
        return v

    def _str(self) -> str:
        n = self._u("I")[0]
        s = self.d[self.o:self.o + n]
        self.o += n
        return s.decode("cp1252", "replace")

    def _want(self, a: dict, F: dict, A, own: str) -> bool:
        if a.get("since") and self.V[0] < _ver(a["since"]) or a.get("until") and self.V[0] > _ver(a["until"]):
            return False
        if a.get("onlyT") and not self.f.is_a(own, a["onlyT"]) or a.get("excludeT") and self.f.is_a(own, a["excludeT"]):
            return False
        return all(self.f.expr(a[c])(F, A, self.V) for c in ("vercond", "cond") if a.get(c))

    def _fields(self, fields: list[dict], F: dict, A, own: str) -> None:
        for a in fields:
            if not self._want(a, F, A, own):
                continue
            t = a["type"] if a["type"] != "#T#" else F.get("#T#", a["type"])
            arg = self.f.expr(a["arg"])(F, A, self.V) if a.get("arg") and a["arg"] != "#T#" else 0
            tmpl = a.get("template")
            if tmpl == "#T#":
                tmpl = F.get("#T#")
            if not a.get("length"):
                F[a["name"]] = self._one(t, arg, tmpl)
                continue
            n = int(self.f.expr(a["length"])(F, A, self.V)) if a["length"] else 1
            if a.get("width"):
                w = F.get(a["width"])
                w = list(w) if isinstance(w, (list, tuple, np.ndarray)) else [int(self.f.expr(a["width"])(F, A, self.V))] * n
                F[a["name"]] = [self._many(t, int(k), arg, tmpl) for k in w]
            else:
                F[a["name"]] = self._many(t, n, arg, tmpl)

    def _many(self, t: str, n: int, arg, tmpl):
        if n > (len(self.d) - self.o) * 8 + 1:
            raise ValueError(f"{n} of {t}")
        k = self.f.kinds.get(t)
        if t in ("NiFixedString", "string", "SizedString", "FilePath"):
            return [self._one(t, arg, tmpl) for _ in range(n)]
        if k and k[0] == "basic":
            return self._array(k[1], n)
        if t in ("Vector3", "Color3"):
            return self._array("f", 3 * n).reshape(-1, 3)
        if t in ("Vector4", "Color4"):
            return self._array("f", 4 * n).reshape(-1, 4)
        if t == "TexCoord":
            return self._array("f", 2 * n).reshape(-1, 2)
        if t == "Triangle":
            return self._array("H", 3 * n).reshape(-1, 3)
        if t == "HalfVector3":
            return self._array("e", 3 * n).reshape(-1, 3)
        if t == "BSVertexDataSSE":
            return self._verts(n, int(arg))
        return [self._one(t, arg, tmpl) for _ in range(n)]

    def _array(self, c: str, n: int) -> np.ndarray:
        v = np.frombuffer(self.d, dtype="<" + {"b": "i1", "B": "u1", "h": "i2", "H": "u2", "i": "i4", "I": "u4", "q": "i8", "Q": "u8",
                                              "e": "f2", "f": "f4"}[c], count=n, offset=self.o)
        self.o += v.nbytes
        return v

    def _verts(self, n: int, arg: int) -> dict:
        f = []
        if arg & 1:
            f += [("P", "<f4", 3), ("bx", "<f4")]
        if arg & 2:
            f += [("UV", "<f2", 2)]
        if arg & 8:
            f += [("N", "u1", 3), ("by", "u1")]
        if arg & 0x18 == 0x18:
            f += [("T", "u1", 3), ("bz", "u1")]
        if arg & 0x20:
            f += [("C", "u1", 4)]
        if arg & 0x40:
            f += [("W", "<f2", 4), ("B", "u1", 4)]
        if arg & 0x100:
            f += [("E", "<f4")]
        v = np.frombuffer(self.d, dtype=f, count=n, offset=self.o)
        self.o += v.nbytes
        return {k: v[k] for k in v.dtype.names}

    def _one(self, t: str, arg=0, tmpl=None):
        k = self.f.kinds.get(t)
        if t in ("NiFixedString", "string"):
            i = self._u("i")[0]
            return self.strings[i] if 0 <= i < len(self.strings) else ""
        if t == "SizedString":
            return self._str()
        if t == "FilePath":
            return self._one("string")
        if k is None:
            raise KeyError(t)
        if k[0] == "basic":
            return self._u(k[1])[0]
        F: dict = {}
        if tmpl:
            F["#T#"] = tmpl
        self._fields(self.f.fields(t), F, arg, t)
        F.pop("#T#", None)
        return F

    # ---- the model
    def get(self, i) -> Block | None:
        return self.blocks[i] if i is not None and 0 <= i < len(self.blocks) else None

    @property
    def root(self) -> Block:
        return self.blocks[0]

    def world(self, i: int):
        """(R, t): a point p of block i stands at R @ p + t in the model."""
        R, T = np.eye(3), np.zeros(3)
        while i is not None:
            b = self.blocks[i]
            r = np.array([[b["Rotation"][f"m{c + 1}{q + 1}"] for c in range(3)] for q in range(3)]) * b["Scale"]
            s = b["Translation"]
            t = np.array([s["x"], s["y"], s["z"]])
            R, T = r @ R, r @ T + t
            i = self.up.get(i)
        return R, T


def read(data: bytes) -> Nif:
    return Nif(data)
