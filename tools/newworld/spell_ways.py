"""Every spell a player can cast has a way to the player, in Skyrim's shape (#128 item 53).

    python -m tools.newworld.spell_ways run      # writes newworld/sources/magic/distribution.json
    python -m tools.newworld.spell_ways check    # exits 1 listing each player spell with no way and each seller spell outside the set

The player spell set: every spell a spell tome teaches in the vanilla plugins; the mod spells `magic.json` `mods[].lines`
names; our authored spells and communion powers. School and tier are read from the spell's magic effects (the
effect's skill and minimum skill level: Novice 0-24, Apprentice 25-49, Adept 50-74, Expert 75-99, Master 100).
Ways: a Novice-to-Expert spell is sold by every seller whose sheet (`sellers.json`) covers its school at or above its
tier, and by every seller naming it; a Master spell, or one no seller covers, is found at a site class
(`magic.json` `tomes_found`); a spell the story teaches is `quest`. Skyrim sells no Master tome at any vendor.
Nothing is levelled to the player (decision 0035).
"""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MAGIC = REPO / "newworld" / "sources" / "magic"
SELLERS = MAGIC / "sellers.json"
DISTRIBUTION = MAGIC / "distribution.json"
MAGIC_JSON = MAGIC / "magic.json"
GIVES = REPO / "newworld" / "story" / "data" / "db" / "place_give.jsonl"

TIERS = ["Novice", "Apprentice", "Adept", "Expert", "Master"]
SCHOOLS = {18: "Alteration", 19: "Conjuration", 20: "Destruction", 21: "Illusion", 22: "Restoration"}
VANILLA = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "Dragonborn.esm"]
MODS = {"magic-expanded": "Magic.esp", "odin": "Odin - Skyrim Magic Overhaul.esp",
        "apocalypse": "Apocalypse - Magic of Skyrim.esp", "elemental-destruction-redux": "Elemental Destruction Magic Redux.esp",
        "triumvirate": "Triumvirate - Mage Archetypes.esp"}
EXTRA_PLUGINS = ["Magistrate Levitate.esp"]
QUEST_ID = {"Sludge": "mn01", "Lesser Swift Swim": "mn01", "Clairvoyance": "mn01", "Conjure Mudcrab": "mn01", "Healing": "mn01"}


def tier_of(level: int) -> str:
    return TIERS[min(max(level, 0) // 25, 4)]


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


# --- the game's records -------------------------------------------------------------------------------------------

def load_game() -> dict:
    """{tomes: [{key, tome, name, aliases, school, tier, plugin, mod}], by_mod_plugin: ...} read from the load order's
    winning records (a later plugin's override wins; Odin's names win over Skyrim.esm's)."""
    from tools.argonia_world import esm
    from tools.places import extract
    dirs = extract.search_dirs()
    order = VANILLA + list(MODS.values()) + EXTRA_PLUGINS
    book, spel, mgef, names = {}, {}, {}, {}
    for pl in order:
        try:
            path = extract.find_plugin(pl, dirs)
        except FileNotFoundError:
            continue
        p = esm.Plugin.read(path, {"BOOK", "SPEL", "MGEF"})
        for r in p.records("BOOK"):
            book[r.key] = (r, pl)
        for r in p.records("MGEF"):
            mgef[r.key] = r
        for r in p.records("SPEL"):
            spel[r.key] = (r, pl)
            if r.name:
                names.setdefault(r.key, []).append(r.name)
    tomes = []
    for key, (r, pl) in book.items():
        d = r.sub("DATA")
        if not d or len(d) < 8 or not d[0] & 0x04:
            continue
        sk = r.plugin.form_key(struct.unpack_from("<I", d, 4)[0])
        if sk not in spel:
            continue
        s, spl = spel[sk]
        school, level = None, 0
        for efid in s.all("EFID"):
            m = mgef.get(s.plugin.form_key(struct.unpack_from("<I", efid)[0]))
            md = m.sub("DATA") if m else None
            if not md or len(md) < 44:
                continue
            av = struct.unpack_from("<i", md, 12)[0]
            if av in SCHOOLS:
                lv = struct.unpack_from("<I", md, 40)[0]
                if school is None or lv > level:
                    school, level = SCHOOLS[av], lv
        if school is None:
            continue
        origin = sk.split(":", 1)[1]
        mod = next((m for m, f in MODS.items() if f == origin), None) or ("levitate" if origin in EXTRA_PLUGINS else None)
        tomes.append({"spell": f"{origin}:{s.edid}", "tome": f"{r.key}", "tome_edid": r.edid,
                      "name": s.name or s.edid, "aliases": sorted(set(names.get(sk, []) + [s.name or s.edid])),
                      "tome_name": re.sub(r"^(Spell Tome|Spelltome): ?", "", r.name or "", flags=re.I),
                      "school": school, "tier": tier_of(level), "plugin": origin, "mod": mod})
    return {"tomes": tomes}


def load_authored() -> list[dict]:
    """Our spells with a tome (plugin/Argonia Books + Spells) and our communion powers."""
    import yaml
    out = []
    spells = {}
    for f in (REPO / "plugin" / "Argonia" / "Spells").glob("*.yaml"):
        y = yaml.safe_load(f.read_text(encoding="utf-8"))
        spells[y["FormKey"]] = y
    meta = {a["spell"]: a for a in read_json(MAGIC_JSON)["authored"]}
    for f in (REPO / "plugin" / "Argonia" / "Books").glob("*.yaml"):
        y = yaml.safe_load(f.read_text(encoding="utf-8"))
        t = y.get("Teaches") or {}
        s = spells.get(t.get("Spell"))
        if not s:
            continue
        name = s["Name"]["Value"]
        m = meta.get(name)
        if not m:
            continue
        out.append({"spell": f"Argonia.esp:{s['EditorID']}", "tome": y["FormKey"], "tome_edid": y["EditorID"], "name": name,
                    "aliases": [name], "tome_name": name, "school": m["school"], "tier": m["tier"],
                    "plugin": "Argonia.esp", "mod": "argonia"})
    for key, y in spells.items():
        if y["EditorID"].startswith("ARG_Power"):
            out.append({"spell": f"Argonia.esp:{y['EditorID']}", "tome": None, "tome_edid": None, "name": y["Name"]["Value"],
                        "aliases": [y["Name"]["Value"]], "tome_name": "", "school": "Power", "tier": "Novice",
                        "plugin": "Argonia.esp", "mod": "argonia", "power": True})
    return out


# --- the player set ------------------------------------------------------------------------------------------------

def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("'", "")).strip()


def line_names(line: str) -> list[str]:
    """The spell names a magic.json mods line holds: a leading 'topic:' is dropped, commas and 'and' split."""
    line = re.sub(r"\([^)]*\)", "", line)
    line = line.split(":", 1)[1] if ":" in line else line
    out = []
    for part in re.split(r",| and ", line):
        part = re.sub(r"^(the|its) ", "", part.strip())
        if part:
            out.append(part)
    return out


def resolve(name: str, tomes: list[dict], mod: str | None = None) -> list[dict]:
    """Tomes a name takes: an exact spell or tome name; else, for 'X line' or any name, every tome whose spell name
    starts with or contains the words (inside `mod`'s plugin when given)."""
    pool = [t for t in tomes if mod is None or t["mod"] == mod]
    n = _norm(re.sub(r" line$", "", name.strip()))
    if not n:
        return []
    exact = [t for t in pool if n in {_norm(a) for a in t["aliases"]} | {_norm(t["tome_name"])}]
    if exact:
        return exact
    hit = [t for t in pool if any(n in _norm(a) for a in t["aliases"])]
    if not hit and n.endswith("s"):
        hit = [t for t in pool if any(n[:-1] in _norm(a) for a in t["aliases"])]
    return hit


def retier(game: dict, magic: dict) -> dict:
    """The tiers in game: magic.json `recost` (Mark and Recall, `retiered`) moves a mod spell to the tier our patch plugin gives it."""
    rc = magic.get("recost", {})
    to = {n: rc["mark_and_recall"]["tier"] for n in rc.get("mark_and_recall", {}).get("spells", [])}
    to.update({r["spell"]: r["to"] for r in rc.get("retiered", [])})
    mod = rc.get("mark_and_recall", {}).get("mod")
    return {"tomes": [dict(t, tier=to[t["name"]]) if t["name"] in to and t["mod"] == mod else t for t in game["tomes"]]}


def player_set(game: dict, authored: list[dict], magic: dict) -> tuple[list[dict], list[str]]:
    game = retier(game, magic)
    rows, unresolved, seen = {}, [], set()
    for t in game["tomes"]:
        if t["mod"] is None and t["plugin"] in VANILLA:
            rows[t["spell"]] = dict(t, source="vanilla")
    for m in (x for x in magic["mods"] if x["id"] in MODS):
        for line in m.get("lines", []):
            for nm in line_names(line):
                hit = resolve(nm, game["tomes"], m["id"])
                if hit:
                    for t in hit:
                        rows.setdefault(t["spell"], dict(t, source=m["id"]))
                elif nm not in seen:
                    seen.add(nm)
                    unresolved.append(f"{m['id']}: {nm}")
    for t in authored:
        rows[t["spell"]] = dict(t, source="argonia")
    return list(rows.values()), unresolved


# --- sellers and ways ---------------------------------------------------------------------------------------------------

def trader_gives() -> list[tuple[str, int]]:
    out = []
    for line in GIVES.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("give_kind_id") == "trader-spells":
                out.append((r["place_id"], r["seq"]))
    return out


def covers(seller: dict, t: dict) -> bool:
    cap = seller["schools"].get(t["school"])
    return bool(cap) and t["tier"] != "Master" and TIERS.index(t["tier"]) <= TIERS.index(cap)


def seller_names(seller: dict, spells: list[dict]) -> list[dict]:
    out = []
    for nm in seller.get("spells", []):
        out += [s for s in spells if _norm(nm) in {_norm(a) for a in s["aliases"]}]
    return out


def found_site(t: dict, magic: dict) -> str:
    tf = magic["tomes_found"]
    n = _norm(t["name"])
    for site, what in tf.items():
        if site != "rule" and re.search(r"\b" + re.escape(n) + r"\b", _norm(what)):
            return site.split(" ")[0]
    if t["tier"] == "Master":
        return "ayleid-ruin"
    if re.search(r"conjure|summon|call ", n) and t["mod"] in ("argonia", None, "triumvirate"):
        return "naga-camp" if t["mod"] == "argonia" else "wreck"
    if t["school"] == "Destruction" and re.search(r"viper|poison|toxic|sludge", n):
        return "naga-camp"
    if t["mod"] is None or t["plugin"] in VANILLA:
        return "wreck" if t["tier"] in ("Novice", "Apprentice") or t["school"] in ("Destruction", "Conjuration") else "velothi-ruin"
    return "velothi-ruin"


def build(game: dict, authored: list[dict], magic: dict, sellers: list[dict]) -> dict:
    spells, unresolved = player_set(game, authored, magic)
    byseller = {(s["place"], s["seq"]): seller_names(s, spells) for s in sellers}
    mr = magic.get("recost", {}).get("mark_and_recall", {})
    only = {n: mr.get("sold_by", []) for n in mr.get("spells", [])}   # Mark and Recall only where the patch says
    rows = []
    for t in sorted(spells, key=lambda x: (x["school"], TIERS.index(x["tier"]), x["name"], x["spell"])):
        ways = []
        for s in sellers:
            if covers(s, t) or t in byseller[(s["place"], s["seq"])]:
                if t["tier"] != "Master" and s["place"] in only.get(t["name"], [s["place"]]):
                    ways.append({"kind": "seller", "place": s["place"], "seq": s["seq"]})
        quest = QUEST_ID.get(t["name"]) or ("communion" if t.get("power") else None)
        if quest:
            ways.append({"kind": "quest", "id": quest})
        if not any(w["kind"] == "seller" for w in ways) and not quest and not t.get("power"):
            ways.append({"kind": "found", "site": found_site(t, magic)})
        rows.append({"spell": t["spell"], "name": t["name"], "school": t["school"], "tier": t["tier"],
                     "tome": t["tome"], "source": t["source"], "ways": ways})
    return {"about": "Generated by python -m tools.newworld.spell_ways run from magic.json and sellers.json; never edited by hand.",
            "unresolved": unresolved, "spells": rows}


def tomes_for(place: str, seq: int, dist: dict | None = None) -> list[dict]:
    """The tomes distribution.json gives to a seller: [{tome, spell, name, school, tier}]."""
    dist = dist or read_json(DISTRIBUTION)
    return [r for r in dist["spells"] if r["tome"] and any(w["kind"] == "seller" and w["place"] == place and w["seq"] == seq
                                                          for w in r["ways"])]


def faults(dist: dict, sellers: list[dict], game: dict | None = None, magic: dict | None = None) -> list[str]:
    out = [f"{r['name']} ({r['spell']}, {r['school']} {r['tier']}): no way" for r in dist["spells"] if not r["ways"]]
    names = {_norm(a) for r in dist["spells"] for a in [r["name"]]}
    if game:
        names |= {_norm(a) for t in game["tomes"] for a in t["aliases"]}
    present = {_norm(r["name"]) for r in dist["spells"]}
    for s in sellers:
        for nm in s.get("spells", []):
            if _norm(nm) not in present:
                out.append(f"seller {s['place']} {s['seq']}: '{nm}' is not in the player spell set")
    gives = {(p, q) for p, q in trader_gives()} if GIVES.exists() else set()
    have = {(s["place"], s["seq"]) for s in sellers}
    out += [f"trader-spells give {p} {q} has no row in sellers.json" for p, q in sorted(gives - have)]
    for s in sellers:
        for sc, cap in s["schools"].items():
            if cap not in TIERS[:4]:
                out.append(f"seller {s['place']} {s['seq']}: {sc} to {cap} (Master is never sold)")
    return out


def run() -> dict:
    magic = read_json(MAGIC_JSON)
    sellers = read_json(SELLERS)
    dist = build(load_game(), load_authored(), magic, sellers)
    DISTRIBUTION.write_text(json.dumps(dist, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return dist


def counts(dist: dict) -> str:
    kinds = {"seller": 0, "found": 0, "quest": 0}
    for r in dist["spells"]:
        for k in {w["kind"] for w in r["ways"]}:
            kinds[k] += 1
    return (f"{len(dist['spells'])} player spells: {kinds['seller']} sold, {kinds['found']} found, "
            f"{kinds['quest']} quest; {len(dist['unresolved'])} unresolved names")


def check() -> int:
    dist = read_json(DISTRIBUTION)
    bad = faults(dist, read_json(SELLERS))
    print(counts(dist))
    for b in bad:
        print("  " + b)
    print(f"{len(bad)} with no way" if bad else "0 with no way")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "check"
    if cmd == "run":
        dist = run()
        print(counts(dist))
        for u in dist["unresolved"]:
            print("  unresolved: " + u)
        return 0
    if cmd == "check":
        return check()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
