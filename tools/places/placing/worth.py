"""What every held loose thing weighs and costs, for a kit's builder who makes a new one and must price it like its kin:
`kits/core/furnish/worth.jsonl` of the city kit, read there by `python tools/loose.py like <words>`.

    python -m tools.places.placing.worth <kit repository>

One line a thing: its id, name, kind, weight and value as its own plugin gives them, and for a weapon its class (`anim`), damage,
speed, reach and the keyword of its type. Names and numbers only: no shape, picture, path or script of a game file."""
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path

from tools.argonia_world.esm import Plugin

KINDS = {"weapon", "loose", "ingredient", "food or potion", "book"}
SIGS = {"WEAP", "MISC", "INGR", "ALCH", "BOOK", "AMMO", "SLGM", "KEYM", "SCRL"}
ANIM = ("fist", "sword", "dagger", "war axe", "mace", "greatsword", "battleaxe or warhammer", "bow", "staff", "crossbow")


def worth(sig: str, sub) -> dict:
    """Weight and value, and a weapon's numbers, from the record's own fields. `sub` gives a field's bytes by its name."""
    d = sub("DATA") or b""
    if sig == "WEAP" and len(d) >= 10:
        n, (v, w, dmg) = sub("DNAM") or b"", struct.unpack_from("<IfH", d)
        out = dict(value=v, weight=w, damage=dmg)
        if len(n) >= 12 and n[0] < len(ANIM):
            out.update(anim=ANIM[n[0]], speed=round(struct.unpack_from("<f", n, 4)[0], 3), reach=round(struct.unpack_from("<f", n, 8)[0], 3))
        return out
    if sig == "ALCH" and len(d) >= 4:
        return dict(value=struct.unpack_from("<I", sub("ENIT") or bytes(4))[0], weight=struct.unpack_from("<f", d)[0])
    if sig == "BOOK" and len(d) >= 16:
        return dict(zip(("value", "weight"), struct.unpack_from("<If", d, 8)))
    if sig == "AMMO" and len(d) >= 16:
        dmg, v = struct.unpack_from("<fI", d, 8)
        return dict(value=v, weight=struct.unpack_from("<f", d, 16)[0] if len(d) >= 20 else 0., damage=dmg)
    if sig in ("MISC", "INGR", "SLGM", "KEYM", "SCRL") and len(d) >= 8:
        # an ingredient's DATA gives value then weight, like the rest
        return dict(zip(("value", "weight"), struct.unpack_from("<If", d)))
    return {}


def main(argv: list) -> int:
    from tools.newworld.place.place import plugin_path
    d = Path(argv[0]) / "kits/core/furnish"
    want = {r["id"]: (r["name"], r["kind"]) for r in map(json.loads, (d / "measures.jsonl").read_text().splitlines()) if r["kind"] in KINDS}
    want |= {k: (r["name"], r["kind"]) for k, r in json.loads((d / "held.json").read_text())["things"].items() if k not in want}
    by, out, lost = defaultdict(set), [], []
    for k in want:
        by[k.split(":")[0]].add(k.split(":")[1].upper())
    for plugin, ids in sorted(by.items()):
        try:
            p = Plugin.stream(plugin_path(plugin), SIGS)
        except (Exception, SystemExit) as e:  # noqa: BLE001 - said below
            lost.append(f"{plugin}: {e}")
            continue
        for r in p.records():
            if r.own and f"{r.formid & 0xFFFFFF:06X}" in ids and (w := worth(r.sig, r.sub)):
                k = next(k for k in (f"{plugin}:{r.formid & 0xFFFFFF:06X}", f"{plugin}:{r.formid & 0xFFFFFF:06x}") if k in want)
                kw = [p.form_key(x) for x in struct.unpack(f"<{len(r.sub('KWDA') or b'') // 4}I", r.sub("KWDA") or b"")] if r.sig == "WEAP" else None
                out.append(dict(id=k, name=want[k][0], kind=want[k][1], **{a: round(b, 3) for a, b in w.items() if not isinstance(b, str)}, **{a: b for a, b in w.items() if isinstance(b, str)},
                                **({"keywords": kw} if kw else {})))
    out.sort(key=lambda r: (r["kind"], r["name"], r["id"]))
    (d / "worth.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in out))
    print(len(out), "of", len(want), "held loose things weighed and priced", *lost, sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
