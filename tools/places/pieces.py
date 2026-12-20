"""What we hold for a room, read from the catalogue by cheap readers, and the facts of each base that trim it.

  python -m tools.places pieces read-briefs --room @<file with the room's paragraph> --out DIR
        the trimmed catalogue (made once per catalogue, keyed) and one brief a chunk in DIR: launch one `tally`
        child a brief, all in one turn, each told "follow DIR/briefNN.md"
  python -m tools.places pieces read-gather DIR   the held list they chose: one line a model, by where it goes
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


def is_candidate(r: dict) -> bool:
    if not r.get("has_model") or r.get("type") not in TYPES or r.get("kind") in EXCLUDE_KIND:
        return False
    model = (r.get("model") or "").replace("\\", "/").lower()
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
READ_CHUNK = 1500   # rows a reader: measured 160-200 k tokens and 2-4 minutes a reader at this size
READ_BRIEF = """Read the room below. Then read the TSV chunk {chunk} whole, every row, in parts with offset/limit; never sample,
never script the choice. Write to {out} the key of every row that suits the room, one key a line, nothing else.
A row suits the room if a careful set dresser would consider placing it there: a placeable thing (not architecture,
terrain, effects, creatures, weapons or quest-only items) of a fitting culture, use and wealth. Plain common ware
(a plain bucket, a clay jug, bread) suits every room it is used in. Return only the output path and its line count.

The room:
{room}
"""


def read_dir() -> Path:
    return MAIN / "out/places/pieces/read"


def read_prep(catalogue: Path = CATALOGUE) -> list[Path]:
    """The trimmed catalogue in chunks, made once per catalogue and judged table (keyed by their hash)."""
    import hashlib
    h = hashlib.sha1(catalogue.read_bytes() + (JUDGED.read_bytes() if JUDGED.exists() else b"")).hexdigest()[:12]
    d = read_dir() / h
    if not (d / "done").exists():
        excluded = {j["key"] for j in read_jsonl(JUDGED) if j.get("use") == "exclude"}
        rows = [r for r in sorted(candidates(catalogue), key=lambda r: r["key"]) if r["key"] not in excluded]
        d.mkdir(parents=True, exist_ok=True)
        head = "key\tedid\tname\tmodel\tplugin\tsize"
        for i in range(0, len(rows), READ_CHUNK):
            body = ["\t".join((r["key"], r.get("edid") or "", r.get("name") or "", (r.get("model") or "").lower(),
                               r.get("plugin") or "", "x".join(map(str, size_of(r.get("bounds"))[0]))))
                    for r in rows[i:i + READ_CHUNK]]
            (d / f"chunk{i // READ_CHUNK:02d}.tsv").write_text("\n".join([head, *body]) + "\n")
        (d / "done").write_text(str(len(rows)))
    return sorted(d.glob("chunk*.tsv"))


def read_briefs(room: str, out: Path) -> list[str]:
    out.mkdir(parents=True, exist_ok=True)
    return [READ_BRIEF.format(chunk=c, out=out / f"keys{i:02d}.txt", room=room.strip())
            for i, c in enumerate(read_prep())]


def read_gather(out: Path) -> list[dict]:
    keys = {k.strip() for f in sorted(out.glob("keys*.txt")) for k in f.read_text().splitlines() if k.strip()}
    rows = [r for r in facts() if r["key"] in keys]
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
    rb = sub.add_parser("read-briefs", help="one brief a chunk for tally children reading the catalogue for a room")
    rb.add_argument("--room", required=True, help="the room's paragraph, or @file holding it")
    rb.add_argument("--out", type=Path, required=True)
    rg = sub.add_parser("read-gather", help="the held list the readers chose, one line a model, by where it goes")
    rg.add_argument("out", type=Path)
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
        room_text = Path(a.room[1:]).read_text() if a.room.startswith("@") else a.room
        for i, brief in enumerate(read_briefs(room_text, a.out)):
            (a.out / f"brief{i:02d}.md").write_text(brief)
            print(a.out / f"brief{i:02d}.md")
        return 0
    if a.cmd == "read-gather":
        models: dict[str, list] = {}
        for r in read_gather(a.out):
            models.setdefault(r.get("model") or r["key"], []).append(r)
        for same in models.values():
            print(line(same[0]) + (f" (+{len(same) - 1} on this model)" if len(same) > 1 else ""))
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
