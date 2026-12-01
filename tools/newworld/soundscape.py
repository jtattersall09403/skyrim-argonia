"""The new world's soundscape (docs/design/soundscape.md): each region's layered natural sound by its ecology, climate
and the time of day, and the alarm calls that warn of a predator near. Records only; the audio is the load order's own
descriptors (reused, never copied as files) and our pieces made with Fal (newworld/sources/soundscape/pieces.json).

    python3 -m tools.newworld.soundscape design   # newworld/sources/soundscape/regions.json from the ecology and the rules below
    python3 -m tools.newworld.soundscape spec [--plugin out/newworld/plugin]   # the layered region sound into atmosphere.json
    python3 -m tools.newworld.soundscape show <region>                        # a region's layers by period, as text

A layer is one bed of sound_beds.json (the load order's descriptors) or one of our pieces, played in some periods of
the day. A descriptor with its own GetCurrentTime window keeps it (Bethesda's morning, day and night birds); one
without gets our copy with the layer's window (one copy per contiguous window: a condition list cannot OR two spans).
A piece still to be made (`pending` in pieces.json) is left out of the spec and listed, so the world builds without it.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "newworld/sources/soundscape"
REGIONS_FILE = SRC / "regions.json"
PIECES_FILE = SRC / "pieces.json"
LEVELS_FILE = SRC / "levels.json"   # the load order's descriptors we set quieter, in dB of static attenuation added
ECO = REPO / "newworld/sources/ecology/regions"
ATMOS = REPO / "newworld/sources/atmosphere/regions.json"
BEDS_FILE = REPO / "newworld/sources/identity/sound_beds.json"
COPY_BASE, COPY_LIMIT = 0x80C00, 0x81000    # atmosphere.py's range for our descriptor copies (shared with sound.py)
PIECE_BASE, PIECE_LIMIT = 0x090200, 0x090280  # our pieces' descriptors (idspace row `soundscape`)
PIECE_FILE = "fx\\argonia\\amb\\{id}.wav"     # under Data\Sound\ (a SNDR names files under Sound\)

# the six periods of the owner's day (hours, start inclusive, end exclusive)
PERIODS = {"dawn": (5, 7), "morning": (7, 11), "day": (11, 16), "evening": (16, 19), "dusk": (19, 21), "night": (21, 5)}
ORDER = list(PERIODS)
LAND_NIGHT = ["dusk", "night"]
ALL_DAY = ORDER

# levels, relative to the music (every music slot is built to -21.7 LUFS integrated, Skyrim's exploration level): what a layer is built or set to
LEVELS = {
    "music_lufs": -21.7,
    "bed": "-30 LUFS for our beds (8 LU under the music), then each bed's static attenuation to the rule of music/gap.py",
    "one_shot": "-22 LUFS for our one-shots (at the music's level, before their static attenuation), at chances 0.005 to 0.05",
    "far": "-28 LUFS for far creature calls, with 6 to 11.5 dB of static attenuation on the descriptor (pieces.json), chance 0.005 to 0.01",
    "alarm": "-18 LUFS for alarm calls (4 LU over the music), so an observant player hears them over the bed",
}

DRY = "Pleasant, Cloudy"   # a layer quiet in rain (Skyrim's cicada beds; birds fall silent in heavy rain)
SWAMPY = {"blackwater-swamp", "green-marsh", "river-corridor"}
COAST = {"coast-east", "coast-south", "coast-west"}
SEA = {"padomaic-ocean", "benthic-yobesh", "sea-of-mists", "topal-bay"}   # open water: no land layers


def kinds(region: str) -> dict:
    return {c["kind"]: c for c in json.loads((ECO / f"{region}.json").read_text())["creatures"]}


def has(k: dict, *names) -> list[str]:
    return [n for n in names if n in k]


def design_region(region: str, cls: str) -> list[dict]:
    """The rules: each layer from the creatures and habitats the ecology puts in the region, and its class's ground."""
    k, L = kinds(region), []

    def add(layer, src, periods, why, **opt):
        L.append({"layer": layer, "source": src, "periods": periods, "why": why, **opt})

    sea = region in SEA
    # bed
    # the waves on a shore are never a region's sound: Skyrim plays them by markers on the waterline, heard within 57 m
    # (world/shore_sound.py); the region carries the wind of its coast, as Skyrim's WeatherCoast does
    if sea:
        add("bed", "bed:coast-wind", ALL_DAY, "open sea: the coast's wind (the waves are the shore's markers)")
    elif cls in COAST or cls == "island":
        add("bed", "bed:coast-wind", ALL_DAY, f"{'an' if cls == 'island' else 'a'} {cls} region: the coast's wind bed and gusts (the waves are the shore's markers)")
    elif cls == "highland":
        add("bed", "bed:upland-wind", ALL_DAY, "dry mesa and ridge: the upland wind")
    elif cls == "rainforest":
        add("bed", "bed:jungle-bed", ["morning", "day", "evening"], "rainforest canopy: the jungle bed by day")
        add("bed", "bed:reed-wind", ["dawn", "dusk", "night"], "the canopy's wind when the jungle quietens")
    else:
        add("bed", "bed:reed-wind", ALL_DAY, f"a {cls} region: wind in the reeds over water")
    # rain: the drizzle loop only under cloud and rain (its own weather flags)
    add("rain", "bed:rain-drip", ALL_DAY, "rain by weather: the drizzle loop plays only in cloudy and rainy weather")
    if sea:
        if has(k, "sea-gull", "shorebird"):
            add("birds", "bed:gull-cries", ["dawn", "morning", "day", "evening"], f"{', '.join(has(k, 'sea-gull', 'shorebird'))} over the water")
        if "great-whale" in k:
            add("far", "piece:whale-song", ALL_DAY, "the great whale (ecology) sounding far off")
        if has(k, "sea-drake", "megalodon"):
            add("far", "piece:sea-drake-call", ["dusk", "night"], f"{', '.join(has(k, 'sea-drake', 'megalodon'))}: something large surfacing far off")
        return L
    # insects: the cicadas open the dawn before the birds (civil twilight), hold the heat of the day and swell at evening;
    # crickets by night. Day insects fall quiet in rain; every insect layer is hushed near a predator.
    bugs = has(k, "cicada-chorus", "gnat-cloud", "fleshfly", "giant-mosquito", "salt-midge", "reed-borer", "meganeura")
    add("insects", "bed:cypress-cicadas" if cls in SWAMPY or cls == "rainforest" else "bed:cicadas", ["morning", "day"],
        f"day insects ({', '.join(bugs) or 'the region’s insects'})", weather=DRY, hush=True)
    add("insects", "bed:dusk-insects", ["dawn"], "the cicadas start at civil twilight, before the birds", retime=True, weather=DRY, hush=True)
    add("insects", "bed:dusk-insects", ["evening", "dusk"], "the evening cicada swell", retime=True, hush=True)
    add("insects", "bed:cypress-crickets" if cls in SWAMPY else "bed:night-crickets", ["night"], "night crickets", hush=True)
    if has(k, "fleshfly", "gnat-cloud", "giant-mosquito"):
        add("insects", "bed:fly-drone", ["day", "evening"], f"flies over the water ({', '.join(has(k, 'fleshfly', 'gnat-cloud', 'giant-mosquito'))})", hush=True)
    # frogs: from dusk to dawn, and by day in rain (rain sets a chorus off); hushed near a predator
    frogs = has(k, "hist-frog", "dragon-frog", "death-hopper")
    if frogs or cls in SWAMPY:
        add("frogs", "bed:frog-chorus", ["dusk", "night", "dawn"], f"frogs calling from dusk to dawn ({', '.join(frogs) or 'the marsh water'})", hush=True)
        add("frogs", "bed:frog-chorus", ["morning", "day", "evening"], "frogs set off by the rain by day", weather="Rainy", chance_scale=0.5, take=2, hush=True)
        add("frogs", "bed:night-frogs", ["night"], "the night frog bed", hush=True)
    # birds: the dawn chorus at its height at dawn, half in the morning, weaker again at dusk; the day birds full in the
    # morning and evening and at 0.4 in the midday lull; all quiet in rain
    if has(k, "marsh-bird", "kingfisher", "hummingbird", "crow", "mudskipper") or cls in SWAMPY or cls == "rainforest":
        add("birds", "bed:marsh-dawn-birds", ["dawn"], "the dawn chorus", retime=True, weather=DRY)
        add("birds", "bed:marsh-dawn-birds", ["morning"], "the dawn chorus thinning", retime=True, weather=DRY, chance_scale=0.5)
        add("birds", "bed:marsh-dawn-birds", ["dusk"], "the dusk chorus, weaker than the dawn's", retime=True, weather=DRY, chance_scale=0.4)
        day = ', '.join(has(k, 'marsh-bird', 'kingfisher', 'hummingbird', 'crow')) or 'the region’s birds'
        add("birds", "bed:marsh-day-birds", ["morning"], f"day birds ({day})", retime=True, weather=DRY)
        add("birds", "bed:marsh-day-birds", ["day"], "the midday lull: fewer birds in the heat", retime=True, weather=DRY, chance_scale=0.4, take=2)
        add("birds", "bed:marsh-day-birds", ["evening"], "day birds again as it cools", retime=True, weather=DRY)
        add("birds", "bed:bird-flush", ["morning", "day"], "a flock lifting from the trees now and then", weather=DRY)
    if has(k, "crow", "marsh-bird") or cls in SWAMPY:
        add("birds", "bed:marsh-night-birds", ["night"], "night birds calling over the marsh")
    if has(k, "sea-gull", "shorebird") or cls in COAST or cls == "island":
        add("birds", "bed:gull-cries", ["dawn", "morning", "day", "evening"], f"{', '.join(has(k, 'sea-gull', 'shorebird')) or 'gulls'} on the shore")
    if "mudskipper" in k:
        add("shore", "piece:mudflat-crackle", ["morning", "day", "evening"], "snapping shrimp and mudskippers on the flats (ecology: mudskipper)")
    # far large creatures
    if "crocodile" in k:
        add("far", "piece:croc-bellow", ["dawn", "morning", "evening"], "crocodiles bellow at dawn and evening (ecology: crocodile)")
    if has(k, "wamasu", "storm-wamasu"):
        add("far", "piece:wamasu-rumble", ["dusk", "night"], f"{', '.join(has(k, 'wamasu', 'storm-wamasu'))}, the storm lizard, far off")
    if "hackwing" in k:
        add("far", "piece:hackwing-cry", ["morning", "day"], "the hackwing hunting high up")
    if "megalania" in k:
        add("far", "bed:megalania-far", ["morning", "day", "evening"], "the megalania's call far off")
    # no far alit: King of the Murkmire's grunt descriptor names five of its six files from Skinwalker21's creature
    # pack, which no mod we hold ships (docs/research/world/assets-audit-2026-11-30.md)
    if has(k, "kagouti", "spike-ox"):
        add("far", "piece:kagouti-bellow", ["morning", "day"], f"{', '.join(has(k, 'kagouti', 'spike-ox'))} bellowing far off")
    if has(k, "bog-dog", "red-wolf"):
        add("far", "piece:bog-dog-howl", ["dusk", "night"], f"{', '.join(has(k, 'bog-dog', 'red-wolf'))} howling at night")
    return L


# alarm voices: who raises the alarm, by the region's class (real wetland, forest and shore alarm behaviour,
# docs/design/soundscape.md "Alarm calls")
VOICE_OF_CLASS = {"blackwater-swamp": "wetland", "green-marsh": "wetland", "river-corridor": "wetland",
                  "rainforest": "canopy", "highland": "highland", "coast-east": "coast", "coast-south": "coast",
                  "coast-west": "coast", "island": "coast"}
VOICE_HOURS = {"day": (5, 21), "night": (21, 5)}
# what raises the alarm: hostile predators and giants of the ecology (kinds); mudcrabs and small biters do not
ALARM_SIZES = {"predator", "giant"}
FLYING = {"hackwing", "cliff-racer", "harpy", "netch"}   # kinds that hunt from the air
HUSH_S = 45   # how long the frogs and insects stay quiet after an alarm (song resumes minutes later in the wild; 45 s in play)


def predators() -> list[str]:
    out = set()
    for f in ECO.glob("*.json"):
        for c in json.loads(f.read_text())["creatures"]:
            if c["hostility"] == "hostile" and c["size_class"] in ALARM_SIZES:
                out.add(c["kind"])
    return sorted(out)


def air_predators() -> list[str]:
    """The predators that hunt from the air (a flying kind of the ecology): the hackwing."""
    return [p for p in predators() if p in FLYING]


def design() -> dict:
    atm = json.loads(ATMOS.read_text())["regions"]
    regions = {r: {"class": v[0], "layers": design_region(r, v[0])} for r, v in sorted(atm.items())}
    voices = {}
    for r, v in sorted(atm.items()):
        voices.setdefault(VOICE_OF_CLASS[v[0]], []).append(r)
    # a predator in the air gets the thin high "seet" and the hush, not the mobbing, over every land region by day
    voices["aerial"] = sorted(r for r, v in atm.items() if VOICE_OF_CLASS[v[0]] != "coast" and r not in SEA)
    doc = {"about": "Each region's soundscape layers by period (tools/newworld/soundscape.py design; docs/design/soundscape.md). "
                    "`source` is bed:<sound_beds.json bed> (the load order's descriptors) or piece:<pieces.json id> (ours, made with Fal); "
                    "`why` names the ecology's creatures and habitats the layer stands for. Generated: change the rules, not this file.",
           "periods": PERIODS, "levels": LEVELS, "regions": regions,
           "alarm": {"voices": voices, "hours": VOICE_HOURS, "predators": predators(), "air_predators": air_predators(),
                     "radius_ft": 150, "cooldown_s": 40, "hush_s": HUSH_S, "chance_percent": 35}}
    return doc


def windows(periods: list[str]) -> list[tuple[int, int]]:
    """Contiguous hour spans of a set of periods, joined round midnight."""
    idx = sorted(ORDER.index(p) for p in periods)
    runs, cur = [], [idx[0]]
    for i in idx[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            runs.append(cur); cur = [i]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == len(ORDER) - 1:
        runs[0] = runs.pop() + runs[0]
    return [(PERIODS[ORDER[r[0]]][0], PERIODS[ORDER[r[-1]]][1]) for r in runs]


def levels() -> dict:
    """plugin:edid -> dB of static attenuation our copy adds to the load order's (music/gap.py's rule sets them)."""
    return {k: v["add_db"] for k, v in json.loads(LEVELS_FILE.read_text())["sounds"].items()} if LEVELS_FILE.exists() else {}


def pieces() -> dict:
    return {p["id"]: p for p in json.loads(PIECES_FILE.read_text())["pieces"]}


def copy_edid(sound: str, span: tuple[int, int] | None, hush: bool = False) -> str:
    base = f"ANW_Snd_{re.sub(r'[^A-Za-z0-9]', '', sound.split(':', 1)[1])}"
    return base + (f"_h{span[0]}_{span[1]}" if span else "_own") + ("_hush" if hush else "")


def own_hours(window: str) -> tuple[float, float] | None:
    """A descriptor's own GetCurrentTime window from the study's text (`LessThan19 GreaterThanOrEqualTo11`), else None."""
    lo = re.search(r"GreaterThan(?:OrEqualTo)?([\d.]+)", window or "")
    hi = re.search(r"LessThan(?:OrEqualTo)?([\d.]+)", window or "")
    return (float(lo.group(1)), float(hi.group(1))) if lo and hi else None


def in_span(h: float, a: float, b: float) -> bool:
    return a <= h < b if a < b else (h >= a or h < b)


def own_overlaps(window: str, period: str) -> bool:
    """The descriptor's own window (Skyrim's `>= a AND <= b`, across midnight when a > b) meets the period."""
    own = own_hours(window)
    if not own:
        return True
    pa, pb = PERIODS[period]
    return any(in_span((pa + i * 0.25) % 24, *own) for i in range(int(((pb - pa) % 24 or 24) * 4)))


def weather(flags: str, only: str | None) -> str:
    """A bed entry's weather flags narrowed to the layer's (`weather`), in the bed's order; empty when none is left."""
    if not only:
        return flags
    keep = {w.strip() for w in only.split(",")}
    return ", ".join(w.strip() for w in flags.split(",") if w.strip() in keep)


def bed_copies(lay: dict, e: dict) -> list[tuple[str | None, tuple[int, int] | None]]:
    """(copy key, window) per form a bed descriptor takes in a layer; key None is the load order's descriptor as it is.
    A descriptor with its own hours keeps them unless the layer is `retime` (our window in place of its own); one without
    gets our copy per window; a `hush` layer's descriptors are always our copies, gated on the alarm's hush."""
    hush = "|hush" if lay.get("hush") else ""
    if e["hours"] and not lay.get("retime"):
        if not any(own_overlaps(e["hours"], p) for p in lay["periods"]):
            return []    # its own hours never meet the layer's periods: it would never play here
        # a descriptor we set quieter (LEVELS_FILE) is our copy, so its level is ours to set
        return [(f"{e['sound']}|own{hush}", None)] if hush or e["sound"] in levels() else [(None, None)]
    return [(f"{e['sound']}|h{s[0]}-{s[1]}{hush}", s) for s in windows(lay["periods"])]


def spec(doc: dict | None = None) -> tuple[dict, list, list, list]:
    """(region -> entries, copies, our piece descriptors, pending): the layered region sound for atmosphere.json."""
    doc = doc or json.loads(REGIONS_FILE.read_text())
    beds_doc = json.loads(BEDS_FILE.read_text())
    beds, ids = beds_doc["beds"], beds_doc["copy_ids"]
    P = pieces()
    copies, ours, pending, out = {}, {}, set(), {}
    for rid, reg in doc["regions"].items():
        ents, seen = [], set()

        def put(sound, flags, chance):
            if (sound, flags) not in seen:
                seen.add((sound, flags)); ents.append({"sound": sound, "flags": flags, "chance": chance})
        for lay in reg["layers"]:
            kind, name = lay["source"].split(":", 1)
            spans = windows(lay["periods"])
            if kind == "piece":
                p = P[name]
                if p.get("pending"):
                    pending.add(name); continue
                for s in spans:
                    key = f"piece:{name}|h{s[0]}-{s[1]}"
                    if key not in ids:
                        raise SystemExit(f"no id for {key}: run `soundscape.py ids`")
                    ours[key] = {"formid": ids[key], "edid": f"ANW_Snd_{name.replace('-', '_')}_h{s[0]}_{s[1]}", "piece": name,
                                 "file": PIECE_FILE.format(id=name), "hours": list(s), "loop": p["loop"],
                                 "attenuation_db": p.get("attenuation_db", 0), "output": p.get("output"),
                                 "freq_variance_pct": p.get("freq_variance_pct", 0), "db_variance": p.get("db_variance", 0)}
                    put("ANW:" + ours[key]["edid"], "Pleasant, Cloudy, Rainy, Snowy", p["chance"])
                continue
            for e in beds[name][: lay.get("take")]:
                flags = weather(e["flags"], lay.get("weather"))
                if not flags:
                    continue
                chance = round(e["chance"] * lay.get("chance_scale", 1), 5)
                for key, span in bed_copies(lay, e):
                    if key is None:
                        put(e["sound"], flags, chance)
                        continue
                    if key not in ids:
                        raise SystemExit(f"no id for {key}: run `soundscape.py ids`")
                    copies[key] = {"formid": ids[key], "edid": copy_edid(e["sound"], span, lay.get("hush", False)), "copy": e["sound"],
                                   "hours": list(span) if span else None, "hush": bool(lay.get("hush")),
                                   **({"attenuation_add_db": levels()[e["sound"]]} if e["sound"] in levels() else {})}
                    put("ANW:" + copies[key]["edid"], flags, chance)
        out[rid] = ents
    return out, sorted(copies.values(), key=lambda c: c["formid"]), sorted(ours.values(), key=lambda c: c["formid"]), sorted(pending)


def allocate(doc: dict) -> int:
    """Give every copy and piece span its form id once (sound_beds.json copy_ids), never renumbered."""
    bd = json.loads(BEDS_FILE.read_text())
    ids, new = bd["copy_ids"], 0
    P = pieces()
    for reg in doc["regions"].values():
        for lay in reg["layers"]:
            kind, name = lay["source"].split(":", 1)
            for s in windows(lay["periods"]):
                if kind == "piece":
                    key = f"piece:{name}|h{s[0]}-{s[1]}"
                    if key not in ids:
                        ids[key] = PIECE_BASE + sum(1 for k in ids if k.startswith("piece:")); new += 1
                    continue
            if kind == "bed":
                for e in bd["beds"][name][: lay.get("take")]:
                    for key, _ in bed_copies(lay, e):
                        if key is not None and key not in ids:
                            ids[key] = COPY_BASE + sum(1 for k in ids if not k.startswith("piece:")); new += 1
    if any(v >= COPY_LIMIT for k, v in ids.items() if not k.startswith("piece:")) or any(v >= PIECE_LIMIT for k, v in ids.items() if k.startswith("piece:")):
        raise SystemExit("sound copies run out of their id range")
    del P
    BEDS_FILE.write_text(json.dumps(bd, indent=1) + "\n")
    return new


def show(region: str) -> str:
    reg = json.loads(REGIONS_FILE.read_text())["regions"][region]
    lines = [f"{region} ({reg['class']})"]
    for p in ORDER:
        here = [f"{l['layer']}: {l['source']}" for l in reg["layers"] if p in l["periods"]]
        lines.append(f"  {p:8} " + "; ".join(here))
    return "\n".join(lines)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "design":
        doc = design()
        SRC.mkdir(parents=True, exist_ok=True)
        REGIONS_FILE.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
        print(f"{len(doc['regions'])} regions, {sum(len(r['layers']) for r in doc['regions'].values())} layers; "
              f"{allocate(doc)} new ids -> {REGIONS_FILE}", file=sys.stderr)
    elif cmd == "ids":
        print(f"{allocate(json.loads(REGIONS_FILE.read_text()))} new ids", file=sys.stderr)
    elif cmd == "spec":
        plugin = Path(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--plugin" else REPO / "out/newworld/plugin"
        sp = json.loads((plugin / "atmosphere.json").read_text())
        sp["sounds"], sp["sound_copies"], sp["sound_pieces"], pend = spec()
        sp["alarm"] = json.loads(REGIONS_FILE.read_text())["alarm"]
        sp["alarm"]["pieces"] = {k: v for k, v in pieces().items() if v.get("layer") == "alarm"}
        (plugin / "atmosphere.json").write_text(json.dumps(sp, indent=0))
        print(f"soundscape: {sum(map(len, sp['sounds'].values()))} region entries, {len(sp['sound_copies'])} copies, "
              f"{len(sp['sound_pieces'])} of ours; pending (Fal): {pend}", file=sys.stderr)
    elif cmd == "show":
        print(show(sys.argv[2]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
