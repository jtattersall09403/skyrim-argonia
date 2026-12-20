"""What we hold for a room, read from the catalogue by cheap readers, and the facts of each base that trim it.

  python -m tools.places pieces read-briefs --kind K --culture C --wealth W --about @<file>
        the briefs a profile still needs (a profile is read once per trimmed catalogue and kept): launch one `tally`
        child a printed brief, all in one turn, each told "follow <brief path>"
  python -m tools.places pieces read-gather --kind K --culture C --wealth W [--use U,..] [--where W,..]
        the profile's held list filtered by a room's plan: one line a model, by where it goes
  python -m tools.places pieces thumb BASE        the base's thumbnails (three-quarter, front), to judge by eye
  python -m tools.places pieces find [--where wall-hung] [--culture imperial] [--use hang-food] [--noun bread]
        the facts filtered: a quick look-up of one kind of thing, never a room's held list (it misses most)
  python -m tools.places pieces rules             count the facts: rows, who settled them, by where and by culture
  python -m tools.places pieces todo DIR --batch N rows no judge has read yet, in batches, for `trawl` judges
  python -m tools.places pieces take FILE         take a judged batch (TSV) into JUDGED

Facts of a base (one row, keyed by the catalogue's `key`; only our classification beside editor ids and
plugin names). The rules' rows are derived from the catalogue at each call (about the time of reading it); only the
judges' rows, which no tool can remake, are committed:
  noun     what it is in plain words
  use      one of USES
  where    wall-hung | wall-standing | floor | surface | ceiling-hung | hearth
  culture  one of CULTURES; `common` only where nothing marks it; `why` says what settled it
  wealth   the bands it suits, a list of poor, modest, comfortable, rich
  size     [x, y, z] in game units from the base's bounds; `bounds_ok` false when the bounds are empty or absurd (the
           placing tools fit by real triangles in any case: this is for choosing, never for placing)
  set      true when things are baked onto it (a filled shelf, a laid table)
  by       rule | judge: who settled the row

The rules settle what editor ids, plugins and model paths say surely; the rest is read by `trawl` agents from
`todo` batches and taken by `take` into JUDGED (newworld/sources/pieces/judged.jsonl), which overrides the rules. A new base in the catalogue is a new key: `rules` classifies it and `todo` hands only it out.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAIN = Path(str(ROOT).split("/.claude/worktrees/")[0])   # a lane's worktree reads the main tree's derived out/
CATALOGUE = next((p for p in (ROOT / "out/places/catalogue/bases.jsonl", MAIN / "out/places/catalogue/bases.jsonl")
                  if p.exists()), ROOT / "out/places/catalogue/bases.jsonl")
DATA = ROOT / "newworld/sources/pieces"
JUDGED = DATA / "judged.jsonl"

WHERES = ("wall-hung", "wall-standing", "floor", "surface", "ceiling-hung", "hearth")
CULTURES = ("imperial", "nibenese", "colovian", "common", "nord", "dunmer", "argonian", "kothringi", "ayleid",
            "dwemer", "bosmer", "khajiit", "other")
WEALTHS = ("poor", "modest", "comfortable", "rich")
TYPES = {"STAT", "MSTT", "FURN", "MISC", "CONT", "LIGH", "ACTI", "FLOR", "ALCH", "INGR"}

# What a base is used for: the first pattern over its editor id and name that matches decides.
USES: list[tuple[str, str]] = [
    ("bake", r"oven|dough|flour|rollingpin|breadpeel|bakery|kneading"),
    ("hang-food", r"hanging(?:pheasant|rabbit|elves|frost|garlic|animals|meat|fish|beef|pig|ham|herb|deer|chicken|"
                  r"goat|salmon|sausage)|fishhanging|hangingbeef|pighanging|meathook|dryingrack|herbrack"),
    ("wall-art", r"painting|tapestry|banner|portrait|wallmounted|mounted|trophy|plaque|wallhang|shieldwall|"
                 r"skullwall|heads?mount"),
    ("wall-store", r"wallshelf|shelfwall|peg|hook|hangingrack|clothrack|rack(?!et)|ragline|linestanding|"
                   r"clothesline|line\d"),
    ("sleep", r"bed(?!rock)|hammock|cot\b|bedroll"),
    ("seat", r"chair|(?<!work)bench|stool|throne|pillow|cushion|sitmarker|crosslegged"),
    ("table", r"table|counter|desk"),
    ("cupboard", r"shelf|shelves|cupboard|wardrobe|dresser|endtable|cabinet|bookcase|sideboard"),
    ("store", r"chest|barrel|crate|sack|strongbox|basket|urn|safe|coffer|bin\b|bucket|pail|jar"),
    ("cook", r"cook|spit|kettle|castiron|cauldron|stove|pot\d|pan\d|fryingpan|ladle|grill"),
    ("hearth", r"fireplace|hearth|campfire|firepit|firewood|embers?|logpile|woodpile|ashpile"),
    ("light", r"candle|lantern|torch|sconce|chandelier|lamp|brazier|lightsource"),
    ("wash", r"washbasin|basin|washtub|tub\b|bath"),
    ("tableware", r"plate|bowl|cup|goblet|tankard|jug|pitcher|flagon|knife|fork|spoon|bottle|platter|mug"),
    ("food", r"food|bread|cheese|apple|potato|cabbage|leek|meat|fish|salmon|garlic|wine|mead|ale\b|tomato|carrot|"
             r"pie\b|sweetroll|stew|soup|egg|honey|butter|salt|grain|rice|wheat|corn|berr"),
    ("floor-cover", r"rug|carpet|pelt|hide|mat\b"),
    ("work", r"tool|broom|shovel|pickaxe|axe|saw|hammer|tongs|loom|churn|anvil|workbench|alchemy|enchant|grind|"
             r"tanning|rake|hoe|shears|needle|linen|cloth|spinning|alembic|mortar|fishingrod|net\b|tackle"),
    ("books", r"book|note|letter|scroll|quill|ink|journal|map\b"),
    ("keepsake", r"plant|flower|vase|pot|wreath|garland|antler|horn|skull|statue|figurine|idol|shrine|chime|toy|"
                 r"doll|dice|lute|drum|flute|instrument|clock|globe|gem|coin|jewel"),
]
OTHER_USE = "other"

# What is never room furnishing: shells, ground, effects, carried gear, load-screen art.
EXCLUDE_KIND = {"building", "rock", "tree", "groundcover"}
EXCLUDE_PATH = re.compile(r"^(dungeons|landscape|effects|loadscreenart|architecture|weapons|armor|actors|"
                          r"creatures|skeletons|lod|sky|water|magic|interface|cameras|fxs?)/|/1stperson|"
                          r"(^|/)(prvti|warsickle|johnskyrim|erbos|bsmorrowind|tribune|1animar|halfdan|74_w|bobmods|"
                          r"1ivorybow|1insectbow|redoranpaladin)/", re.I)
EXCLUDE_EDID = re.compile(r"^1stperson|1stperson|^loadscreen|^fx|ambfx|^sc_bone|road(chunk|straight|curve|3way)|"
                          r"wall\d|wallcorner|floor\d|roof|stair|ramp|pillar|column|hall\d|corner\d|doorway|"
                          r"\bdoor|archway|foundation|platform|bridge|dock|pier|walkway|cliff|mountain|cave|"
                          r"mine(ore|shaft)|waterfall|mist|fog|collision|marker$|trigger|xmarker|"
                          r"^dlc\d+ld_|ship\d|shipwreck|boat|tent", re.I)

# Culture by plugin: what the maker built for. None means the plugin is mixed and the base's own words decide.
PLUGIN_CULTURE = {
    "Dwarfsphere.esp": "dwemer", "Valenwood.esp": "bosmer", "BosmerArmorMATY743.esm": "bosmer",
    "BosmerArmorMATY743.esp": "bosmer", "ArgonianLakeHouse.esl": "argonian", "XanmeerResources.esp": "argonian",
    "CCAyliedRuinsResources.esp": "ayleid", "CampNewZainab.esp": "dunmer", "SolstheimExpand.esp": "dunmer",
    "dunmer settlements solstheim.esp": "dunmer", "Apex_Khajiit.esp": "khajiit", "Cathnoquey.esm": "other",
    "CTQ_WetCaves&QitariteAssets.esp": "other",
}
# Culture by the base's own words (editor id, name, model path), first match wins; each with the reason given.
WORD_CULTURE: list[tuple[str, str, str]] = [
    ("imperial", r"imperial|^imp(?=[A-Z_])|cyrod|legion|penitus|^smde|solitudeupper|thalmor(?!.)", "Imperial word"),
    ("colovian", r"colovi|kvatch|chorrol|skingrad", "Colovian word"),
    ("nibenese", r"niben|bravil|cheydinhal|leyawiin|bruma", "Nibenese word"),
    ("dwemer", r"dwe|dwarven|dwemer|centurion|animunculi", "Dwemer word"),
    ("ayleid", r"ayleid|^ayld|^ar[A-Z]|ccbgs_ar|welkynd|varla", "Ayleid word"),
    ("dunmer", r"dunmer|darkelf|dlc2|telvanni|redoran|hlaalu|indoril|velothi|ashland|morrowind|ravenrock|"
               r"netch|chitin|bonemold|emperorparasol|kwama", "Dunmer word"),
    ("argonian", r"argonia(?!own)|argonian|murkmire|xanmeer|hist|saxhleel|^xan|treasxan|stilt|marsh(?!all)|"
                 r"swamp|reed|mudhut|cypress", "Argonian word"),
    ("kothringi", r"kothring", "Kothringi word"),
    ("bosmer", r"bosmer|valenwood|graht", "Bosmer word"),
    ("khajiit", r"khajiit|elsweyr|caravan|moonsugar", "Khajiit word"),
    ("nord", r"nord|draugr|dragonpriest|skaal|whiterun|windhelm|markarth|riften|dawnstar|winterhold|falkreath|"
             r"morthal|ysgramor|companions|^wr[A-Z]|^wh[A-Z]|^mk[A-Z]|^rf[A-Z]|^ws[A-Z]|^ri[A-Z]", "Nord word"),
    ("other", r"falmer|daedr|oblivion|vampire|dlc1|forsworn|hagraven|giant|orc|orsimer|akavir|maormer|"
              r"qitarite|cathnoquey|^ctq", "another people's word"),
]
# Plugins whose own words rarely say a culture and whose looks are mixed: a judge decides the culture.
JUDGE_PLUGINS = {"Journey to Baan Malur.esp", "King of the Murkmire.esp", "Dawn of Skyrim.esp", "Wyrmstooth.esp",
                 "ArgoniaOwn.esp", "Black Marsh.esm", "Black Marsh North.esp", "Nyhus.esp",
                 "Here There Be Monsters - Curse of Cipactli.esp", "Here There Be Monsters.esp", "moonpath.esp",
                 "Grey_Quarter_Overhaul.esp", "ExploreSkyrim-ES.esp", "DepthsOfSkyrim.esp", "_ResourcePack.esl"}
VANILLA = {"Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm",
           "unofficial skyrim special edition patch.esp", "ccBGSSSE001-Fish.esm", "ccQDRSSE001-SurvivalMode.esl",
           "ccBGSSSE037-Curios.esl", "ccBGSSSE025-AdvDSGS.esm"}

RICH = re.compile(r"upper|noble|gold|silver|fine|ornate|royal|jarl|elven|jewel|gem|velvet|marble|throne|"
                  r"palace|emperor|dlc1castle", re.I)
POOR = re.compile(r"common|poor|rough|old|broken|worn|ruined|straw|bedroll|hay|rag|sack|shack|hovel|beggar|"
                  r"wood(?!elf)|clay|iron|basket|bucket|pail", re.I)
SET = re.compile(r"filled|full|clutter|pile|stack|set\b|set\d|group|display|with|laid|loaded|stocked|static\d*$",
                 re.I)

WALL_HUNG = re.compile(r"painting|tapestry|banner|portrait|wallmounted|mounted|trophy|plaque|wall(shelf|sconce|"
                       r"rack|hook|peg|candle|lantern|torch|light|hang)|sconce|hanging(?!lantern|moss|cage|pot\b)|"
                       r"fishhanging|hangingbeef|pighanging|^hook|peg\d*$|candlehornwall|shelfwall", re.I)
CEILING = re.compile(r"chandelier|ceiling|hanginglantern|hangingmoss|hangingcage|ropelantern|ragline|rope\d|"
                     r"cobweb|clothesline", re.I)
HEARTH = re.compile(r"spit|cookpot|cookingpot|kettle|cauldron|embers?|logs?burn|firewood|ashpile|fireplace", re.I)
WALL_STANDING = re.compile(r"shelf|shelves|cupboard|wardrobe|dresser|cabinet|bookcase|sideboard|counter|bed(?!roll)|"
                           r"workbench|alchemy|enchant|anvil|grindstone|tanningrack|oven|stove|washbasin|"
                           r"linestanding|clothrack|weaponrack|barrelrack", re.I)
FLOOR = re.compile(r"table|chair|bench|stool|throne|chest|barrel|crate|sack|strongbox|urn|rug|carpet|pelt|bedroll|"
                   r"loom|churn|tub|brazier|statue|coffin|cart|wheel|keg|basketlarge|largebasket", re.I)


def split_words(edid: str) -> str:
    """The editor id as plain words: camel case and digits split, set prefixes and numbers dropped."""
    s = re.sub(r"^(DLC\d+|cc[A-Za-z0-9]+_|CIPHTBM|HTBM|BYOH|BP2|0bp2|bp2|WT|DDR|EVG|AASDP|TBP|RP_|00GV_|01|"
               r"DwaSp|Argonia(Pack)?)", "", edid)
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", s)
    s = re.sub(r"[_\-]+|\d+", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower() or edid.lower()


def size_of(bounds) -> tuple[list[int], bool]:
    try:
        (x0, y0, z0), (x1, y1, z1) = bounds
    except (TypeError, ValueError):
        return [0, 0, 0], False
    size = [int(x1 - x0), int(y1 - y0), int(z1 - z0)]
    ok = all(v > 0 for v in size) and max(size) < 2000
    return size, ok


def words_of(r: dict) -> str:
    return " ".join(filter(None, (r.get("edid"), r.get("name"), r.get("model"))))


# Webs are dressing a room holds (a cellar's corner, a ruin's beam), though the game keeps them among its effects.
WEB_DRESSING = re.compile(r"cobweb|spiderweb", re.I)


def is_candidate(r: dict) -> bool:
    if not r.get("has_model") or r.get("type") not in TYPES or r.get("kind") in EXCLUDE_KIND:
        return False
    model = (r.get("model") or "").replace("\\", "/").lower()
    if r.get("type") in ("STAT", "MSTT") and WEB_DRESSING.search(f"{r.get('edid')} {model}"):
        return True
    return not (EXCLUDE_PATH.search(model) or EXCLUDE_EDID.search(r.get("edid") or ""))


def use_of(text: str) -> str:
    flat = text.replace(" ", "").lower()
    return next((use for use, pat in USES if re.search(pat, flat, re.I)), OTHER_USE)


def culture_of(r: dict) -> tuple[str | None, str]:
    """The culture a base reads as and why; None when only a judge (or a look) can tell."""
    plugin = r.get("plugin") or ""
    if plugin in PLUGIN_CULTURE:
        return PLUGIN_CULTURE[plugin], f"maker: {plugin}"
    edid = r.get("edid") or ""
    for culture, pat, why in WORD_CULTURE:
        hit = re.search(pat, edid) if pat.startswith("^") or "(?=[A-Z" in pat else None
        hit = hit or re.search(pat, words_of(r), re.I)
        if hit:
            return culture, f"{why} '{hit.group(0)}'"
    if r.get("nordic") and use_of(words_of(r)) not in ("food", "hang-food"):   # the mark also covers cold herbs
        return "nord", "catalogue's Nordic mark"
    if plugin in JUDGE_PLUGINS:
        return None, f"mixed maker {plugin}: judged"
    if plugin in VANILLA:
        return "common", "vanilla, nothing marks it"
    return None, f"maker {plugin}: judged"


def where_of(r: dict, use: str, size: list[int]) -> str | None:
    t = words_of(r)
    for where, pat in (("ceiling-hung", CEILING), ("wall-hung", WALL_HUNG), ("hearth", HEARTH),
                       ("wall-standing", WALL_STANDING), ("floor", FLOOR)):
        if pat.search(t):
            return where
    if r.get("type") in ("MISC", "ALCH", "INGR") or use in ("tableware", "food", "books"):
        return "surface"
    if r.get("type") == "FURN":
        return "floor"
    if max(size) and max(size) < 40:
        return "surface"
    return None


def wealth_of(text: str) -> list[str]:
    if RICH.search(text):
        return ["comfortable", "rich"]
    if POOR.search(text):
        return ["poor", "modest"]
    return ["poor", "modest", "comfortable"]


def rule_facts(r: dict) -> dict:
    size, ok = size_of(r.get("bounds"))
    text = words_of(r)
    use = use_of(f"{r.get('edid') or ''} {r.get('name') or ''}")
    if use == OTHER_USE:
        use = use_of(r.get("model") or "")
    culture, why = culture_of(r)
    where = where_of(r, use, size)
    noun = (r.get("name") or "").strip().lower() or split_words(r.get("edid") or "")
    row = {"key": r["key"], "edid": r.get("edid"), "plugin": r.get("plugin"), "type": r.get("type"),
           "model": (r.get("model") or "").lower(),
           "noun": noun, "use": use, "where": where, "culture": culture, "why": why,
           "wealth": wealth_of(text), "size": size, "bounds_ok": ok, "set": bool(SET.search(r.get("edid") or "")),
           "by": "rule"}
    # wall art of a mixed maker is told by its look, never by its path alone
    looked = use == "wall-art" and r.get("plugin") in JUDGE_PLUGINS and not why.startswith(("Imperial", "Nord"))
    row["sure"] = culture is not None and where is not None and use != OTHER_USE and not looked
    return row


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()] if p.exists() else []


def candidates(catalogue: Path = CATALOGUE) -> list[dict]:
    with catalogue.open() as f:
        return [r for r in map(json.loads, f) if is_candidate(r)]


def rule_rows(catalogue: Path = CATALOGUE) -> list[dict]:
    return sorted((rule_facts(r) for r in candidates(catalogue)), key=lambda r: r["key"])


def facts(catalogue: Path = CATALOGUE, judged: Path = JUDGED) -> list[dict]:
    """Every row of facts: the rules' rows, derived from the catalogue each time, with judged rows over them."""
    rows = {r["key"]: r for r in rule_rows(catalogue)}
    for j in read_jsonl(judged):
        r = rows.get(j["key"])
        if r and j.get("use") == "exclude" and r["type"] in ("INGR", "ALCH"):
            # an ingredient or a potion stands on an alchemist's or a cook's shelf: the rules' row stands
            r.update(where="surface", culture=r["culture"] or "common", by="rule", sure=True)
            continue
        if r:
            rows[j["key"]].update({k: v for k, v in j.items() if v not in (None, "")}, by="judge", sure=True)
    return list(rows.values())


def summary(rows: list[dict]) -> dict:
    out = {"rows": len(rows), "by": {}, "where": {}, "culture": {}}
    for r in rows:
        for f in ("by", "where", "culture"):
            out[f][str(r.get(f))] = out[f].get(str(r.get(f)), 0) + 1
    return out


# --- judging --------------------------------------------------------------------------------------------------
JUDGE_COLUMNS = ("key", "noun", "use", "where", "culture", "why", "wealth", "set")


def todo(out_dir: Path, batch: int, catalogue: Path = CATALOGUE) -> list[Path]:
    """Batches (TSV) of the rows no judge has read, each with the rules' guesses for the judge to keep or correct."""
    done = {j["key"] for j in read_jsonl(JUDGED)}
    cat = {r["key"]: r for r in candidates(catalogue)}
    rows = [r for r in rule_rows(catalogue) if not r["sure"] and r["key"] not in done]
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for i in range(0, len(rows), batch):
        p = out_dir / f"batch{i // batch:03d}.tsv"
        lines = ["key\tedid\tname\tmodel\tplugin\ttype\tsize\tguess_noun\tguess_use\tguess_where\tguess_culture"]
        for r in rows[i:i + batch]:
            c = cat.get(r["key"], {})
            lines.append("\t".join(str(v) for v in (r["key"], r["edid"], c.get("name") or "", c.get("model") or "",
                                                     r["plugin"], r["type"], "x".join(map(str, r["size"])),
                                                     r["noun"], r["use"], r["where"] or "?", r["culture"] or "?")))
        p.write_text("\n".join(lines) + "\n")
        paths.append(p)
    return paths


def parse_judged(text: str) -> list[dict]:
    """Rows of a judge's TSV (JUDGE_COLUMNS), each checked against the fixed vocabularies; bad rows are dropped."""
    out = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.split("\t")]
        if len(cells) != len(JUDGE_COLUMNS) or cells[0] == "key":
            continue
        row = dict(zip(JUDGE_COLUMNS, cells))
        row["wealth"] = [w for w in re.split(r"[,\s]+", row["wealth"]) if w in WEALTHS]
        row["set"] = row["set"].lower() in ("1", "true", "yes", "y")
        if row["use"] not in {u for u, _ in USES} | {OTHER_USE, "exclude"} or row["culture"] not in CULTURES + (
                "exclude",) or row["where"] not in WHERES + ("exclude",):
            continue
        out.append(row)
    return out


def compact(j: dict) -> dict:
    """A row not placed in a room is kept as its key and the word exclude, so the committed table stays small."""
    return {"key": j["key"], "use": "exclude"} if "exclude" in (j.get("use"), j.get("where"), j.get("culture")) else j


def take(path: Path) -> int:
    rows = parse_judged(path.read_text())
    have = {j["key"]: j for j in read_jsonl(JUDGED)}
    for r in rows:
        have[r["key"]] = r
    JUDGED.parent.mkdir(parents=True, exist_ok=True)
    JUDGED.write_text("".join(json.dumps(compact(have[k]), separators=(",", ":")) + "\n" for k in sorted(have)))
    return len(rows)


# --- queries ----------------------------------------------------------------------------------------------------
def culture_family(cultures: list[str]) -> set[str]:
    """An Imperial room takes Imperial, its two halves and common town ware."""
    out = set(cultures)
    if "imperial" in out:
        out |= {"colovian", "nibenese", "common"}
    return out


def select(rows: list[dict], where=None, culture=None, wealth=None, use=None, noun=None) -> tuple[list, list]:
    """The rows that pass every filter, and the ones a culture or wealth filter turned away with why."""
    keep, away = [], []
    cults = culture_family(culture) if culture else None
    for r in rows:
        if r.get("use") == "exclude" or r.get("where") == "exclude" or r.get("culture") == "exclude":
            continue
        if where and r.get("where") not in where:
            continue
        if use and r.get("use") not in use:
            continue
        if noun and not re.search(noun, f"{r.get('noun')} {r.get('edid')}", re.I):
            continue
        if cults and r.get("culture") not in cults:
            away.append((r, f"culture {r.get('culture')} ({r.get('why')})"))
            continue
        if wealth and r.get("use") != "food" and not set(wealth) & set(r.get("wealth") or []):   # food: any band
            away.append((r, f"wealth {','.join(r.get('wealth') or [])}"))
            continue
        keep.append(r)
    return keep, away


# --- reading the catalogue for a room ----------------------------------------------------------------------------
# Measured 2026-12-20 over three unlike rooms (a poor Imperial town bakery, a tribal Argonian lodge, a Dunmer
# shop) against a whole read of the catalogue by Sonnet readers: these facts filtered by room kept 13-62% of the
# truth with 31-62% of their picks wrong; Haiku readers given the room's paragraph and the trimmed catalogue kept
# 64-79% with 11-32% wrong. So a room's held list is read, never filtered: `read-briefs` trims the catalogue to what
# can stand in a room (the judges' excludes out: 38% of the rows, 3.7% of the truth) and writes one brief a chunk
# for a `tally` child; `read-gather` makes the table.
READ_CHUNK = 1300   # rows a reader: one Read of the whole chunk (about 120 KB, 1.6 characters a token); a profile
# of five chunks measured 640k to 750k tokens (2026-12-20)
READ_BRIEF = """You read a list of game pieces once and keep what suits a profile. Steps, nothing else:
1. Read {chunk} in ONE Read call with allow_large set to true (it is one list; never read it in parts).
2. Judge each row yourself by reading it; never write a script or rule that chooses for you.
   In ONE Write call, write {out}: one line for every row that {what}. When unsure, keep it and mark it unsure: a wrong pick costs a glance at a
   picture later, a miss loses the piece for good. Plain common ware (chests, barrels, crates, sacks, baskets, satchels, buckets, jugs, bowls, plates, bread and food, hung game and
   herbs, shelves, pegs) suits every profile that would use it. Leave out only what plainly does not suit: another
   people's marked style, the wrong wealth by far, and what is not a placeable thing (architecture, terrain,
   effects such as fire and mist, creatures, weapons and armour, quest-only items). These are placeable and kept:
   Hearth Fires `HouseInteriorPart` pieces (furniture, racks, mounted heads and fish), hung herb bunches and hung
   game, ropes and rope coils, cobwebs and spider webs for any place left to damp or neglect, and a painting,
   banner or tapestry whose words do not say a culture (unsure, never left out on a guess).
   Line: the row's number (first column)<TAB>keep or unsure<TAB>where (wall, floor, surface, ceiling, hearth)<TAB>why in at most six words
3. Return only the output path and its line count.

The profile:
{about}
"""


def catalogue_hash(catalogue: Path = CATALOGUE) -> str:
    import hashlib
    h = hashlib.sha1(catalogue.read_bytes() + (JUDGED.read_bytes() if JUDGED.exists() else b"")).hexdigest()[:12]
    return f"{h}-{READ_CHUNK}"


def read_dir() -> Path:
    """Outside every tree, so readers working from any worktree can write their keys files."""
    return Path.home() / ".argonia/pieces-read"


SETS = {
    "rooms": "a {profile} could plausibly own, use, stand, hang or keep, in any room it has",
    "buildings": "a {profile} could plausibly build with or stand among: whole buildings, walls, roofs, stilts, "
                 "walks, docks, doors, towers, gates, stalls, shrines and the pieces of such a place's kit",
}


def building_rows(catalogue: Path = CATALOGUE) -> list[dict]:
    with catalogue.open() as f:
        return [r for r in map(json.loads, f)
                if r.get("has_model") and (r.get("kind") == "building" or r.get("type") == "DOOR")]


def compact_row(n: int, r: dict) -> str:
    """One row as a reader sees it, cut to what tells a piece apart: its number, editor id, name where it says
    more, the model's folder and file, the plugin's short name and the size."""
    edid, name = r.get("edid") or "", (r.get("name") or "").strip()
    model = re.sub(r"\.nif$", "", (r.get("model") or "").lower().replace("\\", "/"))
    model = "/".join(model.split("/")[-2:])
    plugin = re.sub(r"\.(esm|esp|esl)$", "", r.get("plugin") or "", flags=re.I)
    keep_name = name if name and name.replace(" ", "").lower() != edid.lower() else ""
    return "\t".join((str(n), edid, keep_name, model, plugin, "x".join(map(str, size_of(r.get("bounds"))[0]))))


def read_prep(catalogue: Path = CATALOGUE, set_: str = "rooms") -> list[Path]:
    """The trimmed catalogue of a set in chunks, kept per catalogue and judged table (keyed by their hash):
    `rooms`, what can stand in a room; `buildings`, whole buildings, their parts and
    doors. Rows are numbered; `rows.tsv` maps a number to its key."""
    d = read_dir() / catalogue_hash(catalogue) / set_
    if set_ == "buildings":
        rows = sorted(building_rows(catalogue), key=lambda r: r["key"])
    else:
        # every candidate, the judges' excludes among them: an exclude carries no why, and some were held room
        # things (rope coils, plates, baskets); the reader, who reads for the room, turns away what is not
        rows = sorted(candidates(catalogue), key=lambda r: r["key"])
    have = [ln.split("\t")[1] for ln in (d / "rows.tsv").read_text().splitlines()] if (d / "rows.tsv").exists() else []
    known = set(have)
    new = [r for r in rows if r["key"] not in known]
    if new:
        # rows the trimming now admits go on after the numbered ones, in chunks of their own: a profile already read
        # reads only those chunks (read_briefs skips a chunk whose keys file is there)
        d.mkdir(parents=True, exist_ok=True)
        first = len(sorted(d.glob("chunk*.tsv")))
        with (d / "rows.tsv").open("a") as f:
            f.write("".join(f"{len(have) + n}\t{r['key']}\n" for n, r in enumerate(new)))
        head = "n\tedid\tname\tmodel\tplugin\tsize"
        for i in range(0, len(new), READ_CHUNK):
            body = [compact_row(len(have) + i + j, r) for j, r in enumerate(new[i:i + READ_CHUNK])]
            (d / f"chunk{first + i // READ_CHUNK:02d}.tsv").write_text("\n".join([head, *body]) + "\n")
        (d / "done").write_text(str(len(have) + len(new)))
    return sorted(d.glob("chunk*.tsv"))


def profile_dir(kind: str, culture: str, wealth: str, set_: str = "rooms") -> Path:
    """A read is kept per set, profile (kind of place, culture layer, wealth band) and trimmed catalogue."""
    slug = "~".join(re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-") for x in (kind, culture, wealth))
    return read_dir() / catalogue_hash() / set_ / "profiles" / slug


def read_briefs(kind: str, culture: str, wealth: str, about: str, set_: str = "rooms") -> tuple[Path, list[Path]]:
    """The profile's briefs, one a chunk, for `tally` children; none when the profile is already read."""
    d = profile_dir(kind, culture, wealth, set_)
    d.mkdir(parents=True, exist_ok=True)
    (d / "about.md").write_text(about.strip() + "\n")
    what = SETS[set_].format(profile=f"{kind} of the {culture} culture layer, {wealth}")
    briefs = []
    for i, c in enumerate(read_prep(set_=set_)):
        if (d / f"keys{i:02d}.txt").exists():
            continue
        b = d / f"brief{i:02d}.md"
        b.write_text(READ_BRIEF.format(chunk=c, out=d / f"keys{i:02d}.txt", what=what, about=about.strip()))
        briefs.append(b)
    return d, briefs


def read_picks(d: Path, set_: str = "rooms") -> dict[str, tuple[str, str]]:
    """The readers' picks of a profile: key to (keep or unsure, why)."""
    numbers = dict(ln.split("\t") for ln in (read_dir() / catalogue_hash() / set_ / "rows.tsv").read_text().splitlines())
    picked: dict[str, tuple[str, str]] = {}
    for f in sorted(d.glob("keys*.txt")):
        for ln in f.read_text().splitlines():
            cells = [c.strip() for c in ln.split("\t")]
            if cells and cells[0] in numbers:
                picked[numbers[cells[0]]] = (cells[1] if len(cells) > 1 else "keep", cells[3] if len(cells) > 3 else "")
    return picked


def read_gather(d: Path, use=None, where=None, set_: str = "rooms", not_culture=None) -> list[dict]:
    """A where matches its family (`wall` is wall-hung and wall-standing); `not_culture` turns away the cultures a
    profile must not hold, since readers keep a doubtful piece as unsure."""
    bad = [u for u in (use or []) if u not in [x[0] for x in USES] + ["other"]]
    if bad:
        raise SystemExit(f"no use {bad}; uses: {', '.join(x[0] for x in USES)}")
    picked = read_picks(d, set_)
    rule_use = {}
    if set_ == "buildings":
        return [{**rule_facts(r), "pick": picked[r["key"]][0], "pick_why": picked[r["key"]][1]}
                for r in building_rows() if r["key"] in picked]
    rows = []
    for r in facts():
        if r["key"] in picked and r.get("use") == "exclude":   # a reader kept what a judge had excluded: the rules say its use
            rule_use = rule_use or {x["key"]: x["use"] for x in rule_rows()}
            r = {**r, "use": rule_use.get(r["key"], OTHER_USE)}
        if r["key"] in picked and (not use or r["use"] in use) and (not where or any((r.get("where") or "").startswith(w) for w in where)) \
                and not (not_culture and r.get("culture") in not_culture):
            rows.append({**r, "pick": picked[r["key"]][0], "pick_why": picked[r["key"]][1]})
    return sorted(rows, key=lambda r: (WHERES.index(r["where"]) if r.get("where") in WHERES else 9, r["use"],
                                       r.get("model") or "", r["edid"]))


def line(r: dict) -> str:
    s = "x".join(map(str, r.get("size") or [])) + ("" if r.get("bounds_ok") else "?")
    return (f"{r['edid']:<40} {r['noun'][:34]:<34} {r['use']:<11} {r.get('where') or '?':<13} "
            f"{r.get('culture') or '?':<9} {s:<14} {r['plugin']}{' set' if r.get('set') else ''}")


def _list(s: str | None) -> list[str] | None:
    return [x.strip() for x in s.split(",") if x.strip()] if s else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pieces", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find")
    for opt in ("where", "culture", "wealth", "use"):
        f.add_argument(f"--{opt}")
    f.add_argument("--noun")
    f.add_argument("--why", action="store_true", help="also list what culture or wealth turned away")
    for verb, text in (("read-briefs", "the briefs a profile still needs: one tally child a brief, all in one turn"),
                       ("read-gather", "the profile's held list, one line a model, by where it goes")):
        rp = sub.add_parser(verb, help=text)
        rp.add_argument("--kind", required=True, help="kind of place, as the census names it (home, smithy, shop, ...)")
        rp.add_argument("--culture", required=True, help="the culture layer (imperial-town, tribal-argonian, ...)")
        rp.add_argument("--wealth", required=True, choices=WEALTHS)
        rp.add_argument("--set", dest="set_", default="rooms", choices=sorted(SETS),
                        help="rooms: what stands in a room; buildings: whole buildings, their parts and doors")
        if verb == "read-briefs":
            rp.add_argument("--about", required=True, help="@file: the profile's paragraph from the lore")
        else:
            rp.add_argument("--use")
            rp.add_argument("--where", help="wall, floor, surface, ceiling, hearth (a family: wall is hung and standing)")
            rp.add_argument("--not-culture", help="cultures the profile must not hold, e.g. nord,argonian,bosmer")
    sub.add_parser("rules")
    t = sub.add_parser("todo")
    t.add_argument("dir", type=Path)
    t.add_argument("--batch", type=int, required=True, help="rows a batch, from the judge's measured context")
    tk = sub.add_parser("take")
    tk.add_argument("files", type=Path, nargs="+")
    th = sub.add_parser("thumb", help="the looked-at thumbnail of a base (its key or editor id), to judge by eye")
    th.add_argument("base")
    a = ap.parse_args(argv)
    if a.cmd == "thumb":
        from tools.places.search.look import model_key
        hit = next((r for r in candidates() if a.base in (r["key"], r.get("edid"))), None)
        if not hit:
            print("no such base", file=sys.stderr)
            return 1
        k = model_key(hit["model"])
        thumbs = MAIN / "out/places/search/look/thumbs" / k[:2]
        print(thumbs / f"{k}.webp", thumbs / f"{k}.f.webp")
        return 0
    if a.cmd == "rules":
        print(json.dumps(summary(facts())))
        return 0
    if a.cmd == "todo":
        for p in todo(a.dir, a.batch):
            print(p)
        return 0
    if a.cmd == "take":
        print(sum(take(p) for p in a.files))
        return 0
    if a.cmd == "read-briefs":
        about = Path(a.about[1:]).read_text() if a.about.startswith("@") else a.about
        d, briefs = read_briefs(a.kind, a.culture, a.wealth, about, a.set_)
        for b in briefs:
            print(b)
        print(f"{len(briefs)} briefs owed for {d}" if briefs else f"profile already read: {d}")
        return 0
    if a.cmd == "read-gather":
        models: dict[str, list] = {}
        for r in read_gather(profile_dir(a.kind, a.culture, a.wealth, a.set_), _list(a.use), _list(a.where), a.set_,
                             _list(a.not_culture)):
            models.setdefault(r.get("model") or r["key"], []).append(r)
        for same in models.values():
            r = same[0]
            print(line(r) + (" unsure" if r["pick"] == "unsure" else "") +
                  (f" (+{len(same) - 1} on this model)" if len(same) > 1 else ""))
        print(f"{sum(map(len, models.values()))} bases, {len(models)} models")
        return 0
    rows = facts()
    if a.cmd == "find":
        keep, away = select(rows, _list(a.where), _list(a.culture), _list(a.wealth), _list(a.use), a.noun)
        for r in keep:
            print(line(r))
        if a.why:
            for r, why in away:
                print(f"  turned away: {r['edid']} - {why}")
        print(f"{len(keep)} pieces")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
