"""Our critter references against Skyrim's own: does each spawn as Skyrim's do?

    python3 -m tools.newworld.ecology.critter_audit [<plugin dir>]     print the audit; exit 1 on a fault

The ecology stage places each critter as a bare reference of its base (NewWorld.cs `Critters`: base and placement,
enabled, not persistent, no script of its own, no linked reference). For every base the critter shards name, the
audit reads the base's script (its VMAD's first script) and Skyrim.esm's references of the bases carrying that
script, field by field: the subrecords each carries beyond base and placement, its disabled and persistent flags.

A base that is a critter itself (its script one of the critters Skyrim's spawners list in CritterTypes: Black
Marsh's Flesh Flies are a `Firefly`) only flies when a spawner starts it; the world writer places it through a copy of
Skyrim's critterSpawnInsects_Bees listing it alone (NewWorld.cs `SpawnerOf`), and the audit judges that spawner.
A fault stops spawning:
- Skyrim.esm places no reference of any base with the script, and no spawner of Skyrim's starts it;
- every one of Skyrim's references of the script carries a field ours lack (a linked reference, an enable parent), or
  carries a flag ours lack;
- the base has no script at all.
A field only some of Skyrim's references carry (a property override on a few dragonfly spawners) is reported, not a
fault. The answer is cached in the plugin dir's `ecology/critter_audit.json` against the set of bases.
"""
from __future__ import annotations

import json
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PLUGIN = REPO / "out" / "newworld" / "plugin"
SPAWNER = "Skyrim.esm:critterSpawnInsects_Bees"   # NewWorld.cs SpawnerOf: the spawner a lone critter is placed through
OURS = {"NAME", "DATA"}       # the subrecords NewWorld.cs writes on a critter reference
VERSION = 1                   # of the audit's rule: a cache of another version is read again
OUR_FLAGS = 0                 # neither initially disabled (0x800) nor persistent (0x400)
FLAG_BITS = {0x800: "initially disabled", 0x400: "persistent"}


def script(vmad: bytes | None) -> str | None:
    """The first script's name of a VMAD (version, object format, script count, then the name as a wstring)."""
    if not vmad or len(vmad) < 8 or struct.unpack_from("<H", vmad, 4)[0] == 0:
        return None
    n = struct.unpack_from("<H", vmad, 6)[0]
    return vmad[8:8 + n].decode("cp1252")


def bases_of(plugin_dir: Path) -> list[str]:
    seen = set()
    for f in sorted((plugin_dir / "ecology" / "critters").glob("cy*.jsonl")):
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln:
                seen.add(json.loads(ln)["base"])
    return sorted(seen)


def object_props(vmad: bytes, name: str) -> list[int]:
    """The form ids of every object property `name` in a VMAD (its name, then type 1, status, a 4-byte form id)."""
    key, out, i = struct.pack("<H", len(name)) + name.encode(), [], 0
    while (i := vmad.find(key, i)) >= 0:
        j = i + len(key)
        if vmad[j:j + 1] == b"\x01" and len(vmad) >= j + 6:
            out.append(struct.unpack_from("<I", vmad, j + 2)[0])
        i = j
    return out


def skyrim_refs(read) -> tuple[dict[str, dict], set[str]]:
    """(script -> {refs: n, fields: Counter of extra subrecords, flags: Counter of flag bits} over Skyrim.esm's REFRs,
    the scripts of the critters its spawners start: the members of each critterSpawn activator's CritterTypes list)."""
    p = read("Skyrim.esm", {"ACTI", "FLST", "CELL", "WRLD"})   # references live in the cell groups
    by_base = {r.formid: (script(r.sub("VMAD")) or "").lower() for r in p.records("ACTI")}
    lists = {r.formid: [struct.unpack_from("<I", d)[0] for d in r.all("LNAM")] for r in p.records("FLST")}
    started = {by_base[m] for r in p.records("ACTI") if (script(r.sub("VMAD")) or "").lower().startswith("critterspawn")
               for fl in object_props(r.sub("VMAD"), "CritterTypes") for m in lists.get(fl, []) if by_base.get(m)}
    out: dict[str, dict] = defaultdict(lambda: {"refs": 0, "fields": Counter(), "flags": Counter()})
    for r in p.records("REFR"):
        name = r.sub("NAME")
        sc = by_base.get(struct.unpack_from("<I", name)[0]) if name else None
        if not sc:
            continue
        o = out[sc]
        o["refs"] += 1
        o["fields"].update({s for s, _ in r.subs} - OURS)
        o["flags"].update(b for b in FLAG_BITS if r.flags & b)
    return out, started


def audit(bases: list[str], read) -> tuple[list[dict], list[str]]:
    """(one row per base, faults)."""
    sky, started = skyrim_refs(read)
    plugins: dict[str, object] = {}
    rows, faults = [], []
    for b in bases:
        plugin, edid = b.split(":", 1)
        if plugin not in plugins:
            plugins[plugin] = read(plugin, {"ACTI"})
        rec = next((r for r in plugins[plugin].records("ACTI") if r.edid == edid), None)
        sc = script(rec.sub("VMAD")) if rec else None
        via = None
        if sc and sc.lower() in started:   # the world writer places it through a copy of critterSpawnInsects_Bees
            via, sc = SPAWNER, "critterspawn"
        s = sky.get((sc or "").lower(), {"refs": 0, "fields": Counter(), "flags": Counter()})
        n = s["refs"]
        always = sorted(f for f, k in s["fields"].items() if k == n) if n else []
        some = sorted(f for f, k in s["fields"].items() if 0 < k < n)
        flags = sorted(FLAG_BITS[f] for f, k in s["flags"].items() if k == n and not OUR_FLAGS & f) if n else []
        row = {"base": b, "via": via, "script": sc, "skyrim_refs": n, "fields_all_carry": always, "fields_some_carry": some,
               "flags_all_carry": flags}
        rows.append(row)
        if rec is None:
            faults.append(f"{b}: no such activator")
        elif not sc:
            faults.append(f"{b}: the base carries no script, so nothing spawns from it")
        elif not n:
            faults.append(f"{b}: script {sc}, which Skyrim.esm never places as a reference: a critter a spawner starts, "
                          f"placed alone it never moves")
        elif always or flags:
            faults.append(f"{b}: every one of Skyrim's {n} references of script {sc} carries {', '.join(always + flags)}, "
                          f"which ours lack")
    return rows, faults


def run(plugin_dir: Path = PLUGIN, read=None) -> tuple[list[dict], list[str]]:
    """The audit, from the cache when the critter shards name the same bases."""
    bases = bases_of(plugin_dir)
    cache = plugin_dir / "ecology" / "critter_audit.json"
    if cache.exists():
        c = json.loads(cache.read_text())
        if c.get("bases") == bases and c.get("version") == VERSION:
            return c["rows"], c["faults"]
    if read is None:
        from tools.argonia_world.esm import Plugin
        from tools.newworld.ecology.census import plugin_path
        read = lambda name, sigs: Plugin.read(plugin_path(name), sigs)
    rows, faults = audit(bases, read)
    cache.write_text(json.dumps({"version": VERSION, "bases": bases, "rows": rows, "faults": faults}, indent=1))
    return rows, faults


def main(argv: list[str]) -> int:
    rows, faults = run(Path(argv[0]) if argv else PLUGIN)
    for r in rows:
        print(f"{r['base']}: script {r['script']}, {r['skyrim_refs']} Skyrim refs; all carry {r['fields_all_carry'] or 'nothing more'}"
              f"; some carry {r['fields_some_carry'] or 'nothing more'}")
    for f in faults:
        print("FAULT: " + f)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
