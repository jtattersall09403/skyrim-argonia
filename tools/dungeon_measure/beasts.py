"""The creatures the installed mods bring: race, size, health and attacks, from their records and meshes."""
from __future__ import annotations

import json
import struct
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

from tools.dungeon_measure import index

SKINSIZE = index.HOME / ".argonia" / "bin" / "skinsize"          # built by tools/dungeon_measure/skinsize/build.sh
SIZE = {0: "small", 1: "medium", 2: "large", 3: "extra large"}
# not creatures to fight: boats that are built as creatures, the small birds and the pack that only changes the world's weather and beasts of the game
LEAVE = ("sail", "scriptfreeshipsailing", "tropical skyrim -- birds")
WHOSE = {"BirbWalker21_Leeches.esp": "Giant Leeches", "BirbWalker21_Megalania.esp": "Megalania", "FA06Anglerfish.esp": "Anglerfish", "GoliathGrouper.esp": "Goliath Groupers", "mihaildreughbundle.esp": "Mihail's dreughs", "mihailkagouti.esp": "Mihail's kagouti",
         "Nyhus.esp": "Nyhus", "Wyrmstooth.esp": "Wyrmstooth", "Journey to Baan Malur.esp": "Journey to Baan Malur", "mihailnixcreatures.esp": "Mihail's nix hounds", "mihailhummingbird.esp": "Mihail's hummingbirds", "Medusas ENG.esp": "Gorgons (Medusa)", "LamiaEnemies.esp": "Lamia Enemies", "Dwarfsphere.esp": "Project AHO", "moonpath.esp": "Moonpath to Elsweyr", "Tuna.esp": "Tuna",
         "CavesofMorrowind.esp": "Caves of Morrowind", "VendesMorrowindSolstheimDungeons.esp": "Bloodmoon dungeons", "Here There Be Monsters - Curse of Cipactli.esp": "Curse of Cipactli", "Black Marsh.esm": "Black Marsh and Valenwood", "Black Marsh North.esp": "Black Marsh and Valenwood", "Valenwood.esp": "Black Marsh and Valenwood"}


def folder(path: str) -> str:
    """The creature a behaviour file belongs to: the folder under Actors, DLC folders too."""
    p = path.lower().replace("/", "\\").removeprefix("meshes\\").split("\\")
    cut = p.index("behaviors") if "behaviors" in p else len(p) - 1
    return "\\".join(p[:cut])


def plain(a: list[dict]) -> list:
    """An attack list without its spells, to compare two."""
    return sorted(tuple(sorted((k, v) for k, v in x.items() if k != "spell")) for x in a)


def carried(res, bones: str, worn: tuple) -> tuple[list[float], float] | None:
    """((width, length, height) in metres, scale of the largest bone) of worn models on a skeleton; a machine's body may stand in the skeleton's own file; None where no file holds a shape."""
    from tools.places.assets import resolve
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, m in enumerate([bones, *worn]):
            b = res.read(resolve.norm(m, "meshes")) if m else None
            if b:
                (Path(d) / f"{i}.nif").write_bytes(b)
            paths.append(str(Path(d) / f"{i}.nif") if b else "-" if i == 0 else None)
        if not any(paths[1:]) and paths[0] == "-":
            return None
        if not any(paths[1:]):
            paths.append(paths[0])
        r = subprocess.run([str(SKINSIZE), *(p for p in paths if p)], capture_output=True, text=True, timeout=120)
    if r.returncode:
        return None
    j = json.loads(r.stdout)
    return [(b - a) / 70 for a, b in zip(j["lo"], j["hi"])], round(j["scale"], 2)


def full(rec) -> str:
    """The name as the game shows it; a name in other letters keeps what can be read of it."""
    try:
        return rec.name or ""
    except UnicodeDecodeError:
        d = rec.sub("FULL").split(b"\0", 1)[0]
        try:
            return d.decode("utf-8")
        except UnicodeDecodeError:
            return d.decode("cp1252", "replace")


def attacks(rec, gid=lambda f: f) -> list[dict]:
    """The race's attack list: each ATKD with the ATKE event that follows it."""
    out = []
    for s, d in rec.subs:
        if s == "ATKD" and len(d) >= 44:
            mult, chance, spell, flags, angle, strike, stagger, _, knock, rest, _ = struct.unpack_from("<ffIIfffIfff", d)
            out.append({"mult": round(mult, 2), "chance": round(chance, 2), "power": bool(flags & 4), "bash": bool(flags & 2), "left": bool(flags & 8), "turning": bool(flags & 16), "at_deg": round(angle), "arc_deg": round(strike),
                        "stagger": round(stagger, 2), "knockdown": round(knock, 2), "rest_s": round(rest, 2), **({"spell": gid(spell)} if spell else {})})
        elif s == "ATKE" and out:
            out[-1]["event"] = index.zs(d)
    return out


def body(rec) -> dict:
    d = rec.sub("DATA")
    return {"height": round(struct.unpack_from("<f", d, 16)[0], 2), "health": struct.unpack_from("<f", d, 36)[0], "size": SIZE.get(struct.unpack_from("<I", d, 64)[0], "?"), "unarmed": round(struct.unpack_from("<f", d, 96)[0], 1),
            "reach_m": round(struct.unpack_from("<f", d, 100)[0] / 70, 1), "flags": struct.unpack_from("<I", d, 32)[0]}


def gather() -> tuple[list[dict], dict[str, dict]]:
    """(the mods' races, the game's own attack lists: behaviour folder -> {race: attacks})."""
    from tools.argonia_world import esm
    from tools.places.assets import resolve
    have, res, sizes = index.found(), resolve.Resolver(), {}
    names, arma, armo, spells, idles = {}, {}, {}, {}, defaultdict(set)
    todo = {n: p for n, p in have.items() if p.name in index.VANILLA or not n.startswith(("argonia", "cc", *LEAVE))}

    def key(P, f):
        m = [*P.masters, P.name]
        return (m[min(f >> 24, len(P.masters))].lower(), f & 0xFFFFFF)
    races, people, first = [], defaultdict(list), defaultdict(dict)
    for n, path in sorted(todo.items(), key=lambda x: (x[1].name not in index.VANILLA, x[0])):
        P = esm.Plugin.stream(path, {"RACE", "NPC_", "ARMO", "ARMA", "SPEL", "SHOU", "IDLE"})
        me = len(P.masters)
        for r in P.records():
            k = key(P, r.formid)
            if r.sig == "ARMA" and r.sub("MOD2"):
                arma[k] = (index.zs(r.sub("MOD2")), {key(P, struct.unpack("<I", d)[0]) for s, d in r.subs if s in ("RNAM", "MODL") and len(d) == 4})
            elif r.sig == "ARMO":
                armo[k] = [key(P, struct.unpack("<I", d)[0]) for s, d in r.subs if s == "MODL" and len(d) == 4]
            elif r.sig in ("SPEL", "SHOU"):
                spells[k] = full(r) or index.zs(r.sub("EDID"))
            elif r.sig == "IDLE" and r.sub("DNAM") and r.sub("ENAM"):
                idles[folder(index.zs(r.sub("DNAM")))].add(index.zs(r.sub("ENAM")))
            elif r.sig == "RACE":
                names[k] = index.zs(r.sub("EDID"))
                if path.name in index.VANILLA:
                    g = next((x for s, d in r.subs if s == "MODL" for x in [index.zs(d)] if x and x.lower().endswith(".hkx")), "")
                    first[folder(g)][names[k]] = attacks(r, lambda f, P=P: key(P, f))
                if r.formid >> 24 >= me and path.name not in index.VANILLA and len(r.sub("DATA") or b"") >= 104:
                    b = [index.zs(d) for s, d in r.subs if s == "MODL"]
                    skin = r.sub("WNAM")
                    races.append({"key": k, "plugin": path.name, "mod": path.parent.name if path.parent != index.DATA else path.stem, "race": names[k], "name": full(r) or "", **body(r), "graph": next((x.split("\\")[-1] for x in b if x and x.lower().endswith(".hkx")), ""),
                                  "graph_path": next((x for x in b if x and x.lower().endswith(".hkx")), ""), "skin": key(P, struct.unpack("<I", skin)[0]) if skin else None,
                                  "wears_as": key(P, struct.unpack("<I", r.sub("RNAM"))[0]) if r.sub("RNAM") and len(r.sub("RNAM")) == 4 else None,
                                  "skeleton": next((index.zs(d) for s, d in r.subs if s == "ANAM"), ""),
                                  "attacks": attacks(r, lambda f, P=P: key(P, f)), "spells": [key(P, struct.unpack("<I", d)[0]) for s, d in r.subs if s == "SPLO"]})
            elif r.sig == "NPC_" and r.sub("RNAM") and r.sub("ACBS"):
                a, d = r.sub("ACBS"), r.sub("DNAM") or b""
                flags = struct.unpack_from("<I", a)[0]
                lvl = struct.unpack_from("<h", a, 8)[0]
                nam6 = r.sub("NAM6")
                people[key(P, struct.unpack("<I", r.sub("RNAM"))[0])].append({"edid": index.zs(r.sub("EDID")), "name": full(r) or "", "level": f"{lvl / 1000:g} x the player's" if flags & 0x80 else lvl, "health": struct.unpack_from("<H", d, 36)[0] if len(d) >= 38 else 0,
                                                                              "scale": struct.unpack("<f", nam6)[0] if nam6 else 1.0, "skin": key(P, struct.unpack("<I", r.sub("WNAM"))[0]) if r.sub("WNAM") else None, "borrows": bool(r.sub("TPLT")) and bool(struct.unpack_from("<H", a, 18)[0] & 2), "spells": [key(P, struct.unpack("<I", x)[0]) for s, x in r.subs if s == "SPLO"]})

    def size(k, races, own, bones):
        """The size in metres of a skin's meshes as this race's skeleton carries them at rest, and the scale of its largest bone;
        a skin of the actor's `own` is worn whole where no part of it is marked for the race."""
        mine = [arma[a] for a in armo.get(k, []) if a in arma]
        worn = tuple(dict.fromkeys(m for m, _ in [x for x in mine if races & x[1]] or [x for x in mine if own]))
        if (worn, bones) not in sizes:
            sizes[worn, bones] = carried(res, bones, worn)
        return sizes[worn, bones]
    for r in races:
        k = r.pop("key")
        r["id"] = f"{k[1]:06X}"
        who = people.get(k, [])
        top = max((w for w in who), key=lambda w: (not w["borrows"], w["health"], w["scale"]), default=None)
        skin = r.pop("skin")
        bones = r.pop("skeleton")
        mine = {k, r.pop("wears_as")} - {None}
        z = next((z for w in sorted(who, key=lambda w: w is not top) if w["skin"] for z in [size(w["skin"], mine, True, bones)] if z), None) or size(skin, mine, False, bones)
        r["mesh_m"] = [round(x * r["height"] * (top["scale"] if top else 1), 1) for x in z[0]] if z else None
        r["skeleton_scale"] = z[1] if z else None
        r["actors"] = len(who)
        r["strongest"] = {**{a: top[a] for a in ("edid", "name", "level", "health", "borrows")}, "scale": round(top["scale"], 2)} if top else None
        sp = [spells.get(x) for x in [*r["spells"], *(s for w in who for s in w["spells"])]]
        r["spells"] = sorted({x for x in sp if x})
        for a in r["attacks"]:
            if "spell" in a:
                a["spell"] = spells.get(a["spell"], "not readable")
        r["attacks"].sort(key=lambda a: a["event"].lower())
        r["idle_attacks"] = sorted({x for x in idles.get(folder(r["graph_path"]), ()) if x.lower().startswith("attack")}, key=str.lower)
        r["moves"] = sorted(x for x in idles.get(folder(r["graph_path"]), ()) if not x.lower().startswith("attack"))
        r["mod"] = WHOSE.get(r["plugin"], r["mod"])
        r["same_as"] = next((n for n, a in first[folder(r["graph_path"])].items() if a and plain(a) == plain(r["attacks"])), None)
        r["creature"] = folder(r["graph_path"]).split("\\")[-1]
    lists = {k: {n: [{**a, **({"spell": spells.get(a["spell"], "not readable")} if "spell" in a else {})} for a in v] for n, v in d.items()} for k, d in first.items()}
    return races, lists


SUMMONS = {"apocalypse", "odin", "triumvirate", "elemental-destruction-redux", "dawn-of-skyrim"}
HYDRA = "hydra-skinwalker/meshes/Skinwalker21 Creatures/Hydra/"


def boss(r: dict) -> bool:
    """Whether a race is big or tough enough to be a boss: 400 health on its strongest actor's record, the extra large class, or 8 m long."""
    if r["mod"].lower() in SUMMONS or not r["strongest"]:
        return False
    return r["strongest"]["health"] >= 400 or r["size"].startswith("extra") or bool(r["mesh_m"] and max(r["mesh_m"]) >= 8)


def blow(a: dict, unarmed: float) -> str:
    """One attack in words: its event, its damage, where it is aimed, what else it does."""
    e = a["event"].replace("attackStart_", "").replace("AttackStart_", "").replace("attackPowerStart_", "power ").replace("attackStart", "plain")
    out = f"{e} {round(a['mult'] * unarmed):g}" if a["mult"] else f"{e} no blow"
    more = [w for w, on in (("power", a["power"]), ("knocks down", a["knockdown"] > 0), ("staggers", a["stagger"] > 0), (f"at {a['at_deg']}°", abs(a["at_deg"]) >= 45), (str(a.get("spell")), "spell" in a)) if on]
    return out + (f" ({', '.join(more)})" if more else "")


def hydra() -> list[tuple[str, list[float]]]:
    """The hydra's meshes at rest, from its files alone: its plugin is not on the machine."""
    root = index.HOME / ".argonia" / "stack" / "MO2" / "mods" / HYDRA
    out = []
    for what, d, n in (("first phase", "Frostbite Spider", "Hydra"), ("second phase", "Frostbite Spider", "HydraPhase2"), ("third phase", "Frostbite Spider", "HydraPhase3"), ("fourth phase", "Frostbite Spider", "HydraPhase4"), ("severed head", "Chaurus", "SeveredHydraHead")):
        r = subprocess.run([str(SKINSIZE), str(root / d / "skeleton.nif"), str(root / d / f"{n}.nif")], capture_output=True, text=True, timeout=120)
        j = json.loads(r.stdout)
        out.append((what, [round((b - a) / 70, 1) for a, b in zip(j["lo"], j["hi"])]))
    return out
