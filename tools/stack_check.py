"""Read-only check of the staged MO2 profile (no game run): SKSE DLL verdicts for a runtime,
plugin master order, and cross-mod file overrides.  Run: python3 -I tools/stack_check.py > report.md
"""
import argparse
import re
import pathlib
import struct
import sys
from collections import defaultdict

BASE_MASTERS = ["skyrim.esm", "update.esm", "dawnguard.esm", "hearthfires.esm", "dragonborn.esm",
                "ccbgssse001-fish.esm", "ccqdrsse001-survivalmode.esl", "ccbgssse037-curios.esl",
                "ccbgssse025-advdsgs.esm", "_resourcepack.esl"]
RUNTIME = (1, 7, 104)
F_SIG, F_ADDRLIB, F_STRUCT = 1, 2, 4   # versionIndependence bits
FX_NOSTRUCT = 1                        # versionIndependenceEx bit
VERSION_DATA_SIZE = 848
# The first 1.7 runtime (1.7.99) and its Address Library appeared on 2026-08-20. A DLL built before that which reads
# the Address Library through CommonLibSSE cannot know the 1.7 family: CommonLibSSE-NG of that era decides SE/AE by
# the minor version alone (6 = AE, anything else = SE), so on 1.7.104 it opens version-1-7-104-0.bin, which no
# Address Library has, and stops the game at load with "failed to open address library file" (EM03SpellCrafting.dll,
# 2026-12-01, #117). Such a DLL loads only if it lists the runtime in compatibleVersions.
RUNTIME_FAMILY_FROM = {(1, 7): 1787184000}   # 2026-08-20 00:00 UTC
ADDRLIB_MARK = b"versionlib-{}.bin"


def pack_runtime(major, minor, build):
    return (major << 24) | (minor << 16) | (build << 4)


def unpack_runtime(v):
    return f"{v >> 24}.{(v >> 16) & 255}.{(v >> 4) & 4095}"


def pe_exports(data):
    """Return {name: file_offset} for the export table (RVA mapped through the sections)."""
    if data[:2] != b"MZ":
        raise ValueError("not a PE file")
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe:pe + 4] != b"PE\0\0":
        raise ValueError("no PE signature")
    nsec, = struct.unpack_from("<H", data, pe + 6)
    optsize, = struct.unpack_from("<H", data, pe + 20)
    opt = pe + 24
    magic, = struct.unpack_from("<H", data, opt)
    dd = opt + (112 if magic == 0x20B else 96)
    exp_rva, exp_size = struct.unpack_from("<II", data, dd)
    secs = []
    for i in range(nsec):
        o = opt + optsize + 40 * i
        vsize, va, rsize, raw = struct.unpack_from("<IIII", data, o + 8)
        secs.append((va, max(vsize, rsize), raw))

    def off(rva):
        for va, size, raw in secs:
            if va <= rva < va + size:
                return rva - va + raw
        raise ValueError(f"rva {rva:#x} outside sections")
    if not exp_rva:
        return {}
    e = off(exp_rva)
    nfunc, nnames, afn, anm, aord = struct.unpack_from("<IIIII", data, e + 20)
    names_off, ord_off, fn_off = off(anm), off(aord), off(afn)
    out = {}
    for i in range(nnames):
        nrva, = struct.unpack_from("<I", data, names_off + 4 * i)
        o = off(nrva)
        name = data[o:data.index(b"\0", o)].decode("latin1")
        idx, = struct.unpack_from("<H", data, ord_off + 2 * i)
        frva, = struct.unpack_from("<I", data, fn_off + 4 * idx)
        out[name] = off(frva)
    return out


def cstr(b):
    return b.split(b"\0", 1)[0].decode("latin1")


def parse_version_data(data, o):
    dv, pv = struct.unpack_from("<II", data, o)
    name = cstr(data[o + 8:o + 264])
    author = cstr(data[o + 264:o + 520])
    ex, ind = struct.unpack_from("<II", data, o + 772)
    compat = [c for c in struct.unpack_from("<16I", data, o + 780) if c]
    req, = struct.unpack_from("<I", data, o + 844)
    return dict(dataVersion=dv, pluginVersion=pv, name=name, author=author, ex=ex, ind=ind,
                compatible=compat, seRequired=req)


def pe_timestamp(data):
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    return struct.unpack_from("<I", data, pe + 8)[0]


def judge(info, runtime=RUNTIME, data=None):
    """(verdict, reason) under SKSE 2.3.1 loader rules for a post-1.6.629 runtime; with the DLL's bytes, also whether
    its CommonLibSSE was built before the runtime's family existed (it then reads the wrong Address Library file)."""
    rv = pack_runtime(*runtime)
    rs = ".".join(map(str, runtime))
    if info and not info.get("legacy") and data is not None and rv not in info.get("compatible", []):
        since = RUNTIME_FAMILY_FROM.get(tuple(runtime[:2]))
        if since and ADDRLIB_MARK in data and pe_timestamp(data) < since:
            import datetime
            built = datetime.datetime.fromtimestamp(pe_timestamp(data), datetime.timezone.utc).date()
            return "refused", (f"built {built}, before the {runtime[0]}.{runtime[1]} runtimes existed: its CommonLibSSE "
                               f"reads the Address Library of the wrong family and stops the game at load")
    if info is None:
        return "unknown", "not an SKSE plugin (no SKSEPlugin_Version or _Query export)"
    if info.get("legacy"):
        return "refused", "SKSEPlugin_Query only: Query plugins are refused on AE runtimes"
    if info["dataVersion"] != 1:
        return "unknown", f"dataVersion {info['dataVersion']} not understood"
    if rv in info["compatible"]:
        return "loads", f"lists {rs} in compatibleVersions"
    ind = info["ind"]
    if not ind & (F_SIG | F_ADDRLIB):
        return "refused", f"no address-library/signature flag and {rs} not in compatibleVersions " \
                          f"({', '.join(unpack_runtime(c) for c in info['compatible']) or 'none'})"
    how = "address library" if ind & F_ADDRLIB else "signatures"
    if info["ex"] & FX_NOSTRUCT or ind & F_STRUCT:
        return "loads", f"{how}; struct-safe flag set"
    return "refused", f"{how} but no struct-layout flag and {rs} not in compatibleVersions"


def analyse_dll(path):
    data = pathlib.Path(path).read_bytes()
    try:
        exp = pe_exports(data)
    except (ValueError, struct.error) as e:
        return None, f"bad PE: {e}"
    if "SKSEPlugin_Version" in exp:
        info = parse_version_data(data, exp["SKSEPlugin_Version"])
        return info, ""
    if "SKSEPlugin_Query" in exp:
        return {"legacy": True, "name": "", "author": ""}, ""
    return None, ""


def tes4_masters(path):
    with open(path, "rb") as f:
        head = f.read(24)
        if head[:4] != b"TES4":
            raise ValueError(f"{path}: no TES4 record")
        size, flags = struct.unpack_from("<II", head, 4)
        body = f.read(size)
    if flags & 0x40000:
        import zlib
        body = zlib.decompress(body[4:])
    out, o = [], 0
    while o + 6 <= len(body):
        t = body[o:o + 4]
        n, = struct.unpack_from("<H", body, o + 4)
        if t == b"MAST":
            out.append(cstr(body[o + 6:o + 6 + n]))
        o += 6 + n
    return out


def read_modlist(profile):
    """Mods highest priority first, as MO2 writes them (so the first row wins)."""
    rows = [ln.strip() for ln in (profile / "modlist.txt").read_text().splitlines()]
    return [r[1:] for r in rows if r.startswith("+")]


def read_plugins(profile):
    return [ln.strip().lstrip("*") for ln in (profile / "plugins.txt").read_text().splitlines()
            if ln.strip() and not ln.startswith("#")]


def find_plugin(mods, order, name):
    for m in order:
        for f in (mods / m).iterdir() if (mods / m).is_dir() else []:
            if f.name.lower() == name.lower():
                return f
    return None


def master_check(mods, order, plugins, extra=()):
    """List of (plugin, [issues]); extra = absolute paths loaded after plugins.txt."""
    seen = set(BASE_MASTERS)
    rows = []
    items = [(p, find_plugin(mods, order, p)) for p in plugins] + [(pathlib.Path(p).name, pathlib.Path(p)) for p in extra]
    names = [n.lower() for n, _ in items]
    for n, path in items:
        if path is None or not path.exists():
            rows.append((n, [], ["file not found in any mod"]))
        else:
            masters = tes4_masters(path)
            issues = []
            for m in masters:
                if m.lower() in seen:
                    continue
                issues.append(f"{m} " + ("is later in the load order" if m.lower() in names else "is missing"))
            rows.append((n, masters, issues))
        seen.add(n.lower())
    return rows


def file_conflicts(mods, order):
    """{(winner, loser): [paths]}; order highest priority first, so the first row wins."""
    owner = {}
    pairs = defaultdict(list)
    for m in order:
        root = mods / m
        if not root.is_dir():
            continue
        for f in sorted(root.rglob("*")):
            if not f.is_file() or f.name.lower() == "meta.ini":
                continue
            rel = f.relative_to(root).as_posix()
            key = rel.lower()
            if key in owner:
                pairs[(owner[key], m)].append(rel)
            else:
                owner[key] = m
    return pairs


# ---- scripts: every script a laid plugin's records attach is laid as a compiled script (#117) ----
# Ultimate Dodge Mod.esp was laid without its UD* scripts and Harvest Overhaul Redone's scripts were laid outside
# Scripts\, so their quests failed to bind at start ("Cannot open store", "base types do not match"). A missing
# script is a fault unless SCRIPT_ALLOW names the (plugin, script) pair with its reason.
VANILLA_BSAS = ("Skyrim - Misc.bsa", "Update.bsa", "Dawnguard.bsa", "HearthFires.bsa", "Dragonborn.bsa")
SCRIPT_ALLOW = {
    # (plugin lower case, script lower case): reason
    **{("bosmerarmormaty743.esm", f"tif__0200baa{c}"): "laid nowhere, on the play machine too (read 2026-12-01): "
       "six end fragments of the pack's follower lines (hire and dismiss) that its author never shipped; the lines "
       "play, but the follower does not join or leave; an open fault, held for a decision (a fix of ours or the "
       "row's), not accepted"
       for c in "9abcde"},
    ("unofficial skyrim special edition patch.esp", "qf_caravans_0003acdb"): "laid nowhere in the owner's own "
       "install (every archive of the play machine read, 2026-12-01): Bethesda's caravans quest names a fragment "
       "file the game never shipped, and USSEP carries the record as it is",
    ("unofficial skyrim special edition patch.esp", "ccbgssse001_speedenchscript"): "the fishing Creation Club "
       "master's script on a Skyrim.esm effect, in that master's own archive, which the build machine does not hold",
}


def _wstr(b, o):
    n, = struct.unpack_from("<H", b, o)
    return b[o + 2:o + 2 + n].decode("cp1252", "replace"), o + 2 + n


def _vmad_scripts(b, o, n, ver, fmt, out):
    """Read n script entries at o (names into out); returns the offset after them."""
    for _ in range(n):
        name, o = _wstr(b, o)
        out.append(name)
        if ver >= 4:
            o += 1
        props, = struct.unpack_from("<H", b, o)
        o += 2
        for _ in range(props):
            _, o = _wstr(b, o)
            t = b[o]
            o += 2 if ver >= 4 else 1
            if t == 1:
                o += 8
            elif t == 2:
                _, o = _wstr(b, o)
            elif t in (3, 4):
                o += 4
            elif t == 5:
                o += 1
            elif t in (11, 13, 14, 15):
                k, = struct.unpack_from("<I", b, o)
                o += 4 + k * {11: 8, 13: 4, 14: 4, 15: 1}[t]
            elif t == 12:
                k, = struct.unpack_from("<I", b, o)
                o += 4
                for _ in range(k):
                    _, o = _wstr(b, o)
            elif t != 0:
                raise ValueError(f"property type {t}")
    return o


def vmad_scripts(sig, b):
    """Script names a VMAD attaches: the record's scripts, its fragment script file and, for a quest, its aliases'
    scripts (UESP Skyrim Mod:Mod File Format/VMAD Field)."""
    out = []
    ver, fmt, n = struct.unpack_from("<hhH", b, 0)
    o = _vmad_scripts(b, 6, n, ver, fmt, out)
    if o >= len(b):
        return out
    if sig in (b"INFO", b"PACK", b"SCEN"):
        name, _ = _wstr(b, o + 2)
        out.append(name)
    elif sig == b"PERK":
        name, _ = _wstr(b, o + 1)
        out.append(name)
    elif sig == b"QUST":
        nfrag, = struct.unpack_from("<H", b, o + 1)
        name, o = _wstr(b, o + 3)
        out.append(name)
        for _ in range(nfrag):
            o += 9
            _, o = _wstr(b, o)
            _, o = _wstr(b, o)
        nal, = struct.unpack_from("<H", b, o)
        o += 2
        for _ in range(nal):
            o += 8
            aver, afmt, an = struct.unpack_from("<hhH", b, o)
            o = _vmad_scripts(b, o + 6, an, aver, afmt, out)
    return [x for x in out if x]


def plugin_scripts(path):
    """{script lower case: (signature, FormID, own)} of the first record that attaches it; `own` is True when any record
    attaching it is not an override of a form of a base master whose archive the build machine lacks (every base
    master but Skyrim.esm, whose scripts Skyrim - Misc.bsa holds). Unreadable VMADs are skipped."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from navmesh import esm
    found = {}
    mast = [m.lower() for m in tes4_masters(path)]
    for rec in esm.records(pathlib.Path(path), None):
        idx = rec.fid >> 24
        own = idx >= len(mast) or mast[idx] not in BASE_MASTERS or mast[idx] == "skyrim.esm"
        for sig, payload in esm.subrecords(rec.data):
            if sig == b"VMAD":
                try:
                    names = vmad_scripts(rec.sig, payload)
                except (struct.error, ValueError, IndexError):
                    names = []
                for nm in names:
                    sig0, fid0, own0 = found.get(nm.lower(), (rec.sig.decode(), rec.fid, False))
                    found[nm.lower()] = (sig0, fid0, own0 or own)
                break
    return found


def pex_parent(data):
    """The parent script of a compiled Skyrim script (.pex, big-endian), lower case, or '' for none."""
    if data[:4] != bytes.fromhex("FA57C0DE"):
        raise ValueError("not a pex")
    o = 16
    for _ in range(3):
        n, = struct.unpack_from(">H", data, o)
        o += 2 + n
    count, = struct.unpack_from(">H", data, o)
    o += 2
    strings = []
    for _ in range(count):
        n, = struct.unpack_from(">H", data, o)
        strings.append(data[o + 2:o + 2 + n].decode("cp1252", "replace"))
        o += 2 + n
    if data[o]:
        o += 9
        nf, = struct.unpack_from(">H", data, o)
        o += 2
        for _ in range(nf):
            o += 7
            ni, = struct.unpack_from(">H", data, o)
            o += 2 + 2 * ni
    else:
        o += 1
    nflags, = struct.unpack_from(">H", data, o)
    o += 2 + 3 * nflags
    nobj, = struct.unpack_from(">H", data, o)
    if not nobj:
        return ""
    parent, = struct.unpack_from(">H", data, o + 2 + 2 + 4)
    return strings[parent].lower() if parent < len(strings) else ""


def laid_scripts(mods, order, plugins, game_data=None):
    """{script lower case: reader() -> bytes} for every compiled script laid: loose in a mod's Scripts folder (first
    row wins), inside a BSA a mod lays whose name starts with an active plugin's, and inside the vanilla BSAs."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from navmesh import bsa
    have = {}
    stems = {pathlib.Path(p).stem.lower() for p in plugins}
    archives = []
    for m in order:
        root = mods / m
        if not root.is_dir():
            continue
        for d in root.iterdir():
            if d.is_dir() and d.name.lower() == "scripts":
                for f in d.iterdir():
                    if f.suffix.lower() == ".pex":
                        have.setdefault(f.stem.lower(), f.read_bytes)
            elif d.suffix.lower() == ".bsa" and any(d.stem.lower() == s or d.stem.lower().startswith(s + " - ")
                                                    for s in stems):
                archives.append(d)
    if game_data:
        archives += [pathlib.Path(game_data) / n for n in VANILLA_BSAS if (pathlib.Path(game_data) / n).is_file()]
    for arc in archives:
        try:
            a = bsa.Archive(bsa.local(arc))
        except (ValueError, struct.error):
            continue
        for key in a.files:
            if key.startswith("scripts/") and key.endswith(".pex") and key.count("/") == 1:
                have.setdefault(key[8:-4], lambda a=a, key=key: a.get(key))
    return have


def script_check(mods, order, plugins, game_data=None, allow=None):
    """[(plugin, script, why)] for each script a laid plugin attaches that is not laid, or whose parent is not. A script
    attached only to overrides of forms of Update.esm, the DLCs or the Creation Club masters is theirs and is trusted
    when missing: the build machine has Skyrim - Misc.bsa, not Update.bsa or the Creation Club archives."""
    allow = SCRIPT_ALLOW if allow is None else allow
    have = laid_scripts(mods, order, plugins, game_data)
    out, parents = [], {}

    def parent_missing(name):
        chain, cur = [], name
        while cur in have and cur not in chain:
            chain.append(cur)
            if cur not in parents:
                try:
                    parents[cur] = pex_parent(have[cur]())
                except (ValueError, struct.error, IndexError, KeyError):
                    parents[cur] = ""
            cur = parents[cur]
            if not cur:
                return None
        return cur if cur not in have else None

    for p in plugins:
        path = find_plugin(mods, order, p)
        if path is None:
            continue
        for name, (sig, fid, own) in sorted(plugin_scripts(path).items()):
            if (p.lower(), name) in allow or (not own and name not in have):
                continue
            if name not in have:
                out.append((p, name, f"not laid (attached by {sig} {fid:08X})"))
            else:
                miss = parent_missing(name)
                if miss and (p.lower(), miss) not in allow:
                    out.append((p, name, f"its parent script {miss} is not laid"))
    return out


PAPYRUS_NAME = re.compile(r'class "?([\w:]+)"?|bind script ([\w:]+)|script ([\w:]+) (?:to|cannot)|([\w:]+) cannot be bound',
                          re.I)


PAPYRUS_PROPERTY = re.compile(r"Property \w+ on script ([\w:]+)", re.I)
# Scripts whose property-binding lines the start proof accepts, each with its reason (first read 2026-12-01).
PAPYRUS_ALLOW = {
    **{s: "a vanilla Helgen opening scene of MQ101; a coc start never runs MQ101, so its aliases are empty at load"
       for s in ("sf_mq101keepintrosceneanew_00020167","sf_mq101scene4_000cd68e",
                 "helgenhallcollapsescript", "sf_mq101keepintrosceneb_0004e1e2")},
    "odn_populatelist_script": "Odin's own property for its Dawnguard spell list points at a form of another type in "
                               "Odin's plugin; that one list stays empty, so Odin adds no Dawnguard spells to it",
}


def papyrus_faults(lines, allow=None):
    """The Papyrus log's lines of a missing or unbound script (stack.ps1 menu prints them) whose script is not in the
    allow-list; one line per script, the first line that names it."""
    allow = SCRIPT_ALLOW if allow is None else allow
    ok = {s for _, s in allow} | set(PAPYRUS_ALLOW)
    out, seen = [], set()
    for line in lines:
        m = PAPYRUS_PROPERTY.search(line) or PAPYRUS_NAME.search(line)
        name = next((g for g in m.groups() if g), "").lower() if m else ""
        if name in ok or (name and name in seen):
            continue
        seen.add(name)
        out.append(line.strip())
    return out


def report(stack, argonia, runtime=RUNTIME, profile_name="Argonia", faults=None, game_data=None):
    """The report as markdown; `faults` (a list) collects one line per refused DLL and per plugin master problem."""
    faults = [] if faults is None else faults
    mods, profile = stack / "mods", stack / "profiles" / profile_name
    order = read_modlist(profile)
    L = [f"## 1. SKSE DLLs for runtime {'.'.join(map(str, runtime))} (SKSE 2.3.1 loader rules)", ""]
    by_name = defaultdict(list)
    for m in order:
        for d in sorted((mods / m).glob("SKSE/Plugins/*.dll")) if (mods / m).is_dir() else []:
            by_name[d.name.lower()].append((m, d))
    L += ["| DLL | mod (wins) | plugin name / version | verdict | reason |", "|---|---|---|---|---|"]
    refused = []
    for name, lst in sorted(by_name.items()):
        win_mod, win = lst[0]
        info, err = analyse_dll(win)
        v, why = judge(info, runtime, win.read_bytes()) if not err else ("unknown", err)
        if v == "refused":
            refused.append(name)
        nm = (info or {}).get("name") or "-"
        pv = unpack_runtime((info or {}).get("pluginVersion", 0)) if info and not info.get("legacy") else ""
        extra = ""
        if len(lst) > 1:
            losers = []
            for m2, d2 in lst[1:]:
                i2, e2 = analyse_dll(d2)
                v2 = judge(i2, runtime, d2.read_bytes())[0] if not e2 else "unknown"
                losers.append(f"{m2} ({v2})")
            extra = f" Shadows: {', '.join(losers)}."
        L.append(f"| {win.name} | {win_mod} | {nm} {pv} | {v} | {why}.{extra} |")
    faults += [f"SKSE DLL refused on {'.'.join(map(str, runtime))}: {n}" for n in refused]
    L += ["", f"Refused: {', '.join(refused) or 'none'}.", "",
          "## 2. Masters (load order = plugins.txt, then Argonia.esp)", ""]
    rows = master_check(mods, order, read_plugins(profile), [argonia] if argonia and pathlib.Path(argonia).exists() else [])
    bad = [(n, i) for n, _, i in rows if i]
    L.append(f"{len(rows)} plugins checked; {len(bad)} with a problem.")
    faults += [f"plugin {n}: {'; '.join(i)}" for n, i in bad]
    for n, i in bad:
        L.append(f"- {n}: {'; '.join(i)}")
    L += ["", "## 3. Runtime files", ""]
    rs = "-".join(map(str, runtime))
    lib = [m for m in order if (mods / m / "SKSE" / "Plugins" / f"versionlib-{rs}-0.bin").is_file()]
    loader = stack / "root" / f"skse64_{'_'.join(map(str, runtime))}.dll"
    plist = [p.lower() for p in read_plugins(profile)]
    twice = sorted({p for p in plist if plist.count(p) > 1})
    for ok, line in ((bool(lib), f"Address Library versionlib-{rs}-0.bin laid by {', '.join(lib) or 'no mod'}"),
                     (loader.is_file(), f"SKSE runtime {loader.name} {'in' if loader.is_file() else 'missing from'} root"),
                     (not twice, f"plugins listed twice: {', '.join(twice) or 'none'}")):
        L.append(f"- {'ok' if ok else 'FAULT'}: {line}")
        if not ok:
            faults.append(line)
    L += ["", "## 4. Scripts the laid plugins attach", ""]
    gd = game_data if game_data is not None else pathlib.Path.home() / "games/skyrimse/Data"
    miss = script_check(mods, order, read_plugins(profile), gd if pathlib.Path(gd).is_dir() else None)
    L.append(f"{len(miss)} scripts attached but not laid (allow-listed: {len(SCRIPT_ALLOW)}).")
    for p, name, why in miss:
        L.append(f"- {p}: {name}: {why}")
        faults.append(f"script {name} of {p}: {why}")
    L += ["", "## 5. Files laid by two mods (winner over loser = higher priority over lower)", ""]
    pairs = file_conflicts(mods, order)
    L += ["| winner | loser | files |", "|---|---|---|"]
    for (w, l), paths in sorted(pairs.items()):
        L.append(f"| {w} | {l} | {len(paths)} |")
    L.append("")
    for (w, l), paths in sorted(pairs.items()):
        key = [p for p in paths if p.lower().endswith((".dll", ".esp", ".esm", ".esl", ".hkx"))]
        if key:
            L.append(f"- {w} over {l}: " + ", ".join(key[:12]) + (f" (+{len(key) - 12} more)" if len(key) > 12 else ""))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stack", default=str(pathlib.Path.home() / ".argonia/stack/MO2"))
    ap.add_argument("--argonia", default=str(pathlib.Path(__file__).resolve().parent.parent / "out/Argonia.esp"))
    ap.add_argument("--profile", default="Argonia", help="the MO2 profile to read (Argonia or NewWorld)")
    ap.add_argument("--game-data", default=str(pathlib.Path.home() / "games/skyrimse/Data"),
                    help="the game's Data folder, whose vanilla archives hold the base game's scripts")
    ap.add_argument("--gate", action="store_true", help="print only the faults; exit 1 if there is any")
    a = ap.parse_args(argv)
    faults = []
    text = report(pathlib.Path(a.stack), a.argonia, profile_name=a.profile, faults=faults, game_data=a.game_data)
    if not a.gate:
        sys.stdout.write(text)
        return 0
    for f in faults:
        print(f"STACK FAULT: {f}")
    print(f"stack_check {a.profile}: {len(faults)} faults")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
