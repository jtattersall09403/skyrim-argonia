#!/usr/bin/env python3
"""The Argonia profile: every row of mods/dependencies.json fetched, verified, staged and laid over a clean Data on
the game machine, with exact undo.

  stack.py fetch [--record] [--only ID ...]   download each row to ~/.argonia/mods (local, then the private cache in S3,
                                              then the Nexus API or GitHub); check sha256; --record writes new hashes
  stack.py stage [--dev] [--into DIR] [--reserve-gb N]
                                              unpack and place each row into ~/.argonia/stack/MO2/mods/<id>/, apply
                                              the recorded FOMOD choices and ini settings, write the profile
                                              (modlist, plugins.txt, loadorder.txt) and installed.json (every file's hash)
  stack.py plan [--dev]                       what stage would unpack and the room it needs (JSON)
  stack.py push                               send changed mod folders and the profile to C:\\argonia\\MO2 on the machine
  stack.py install [--dev] [--skip-fetch]     fetch, stage, push, then on the machine: stack.ps1 off (bare Data), Pandora,
                                              the animation-data patch (no game launch: agents never run it)
  stack.py includes [--with DIR]              every file a staged shader includes is staged too (DIR: a scratch stage)
  stack.py animdata                           after Pandora: the root motion its animation data lacks (animdata.py)
  stack.py menu                               launch through SKSE, wait for the main menu, list each DLL's load; fails on
                                              a shader that does not compile
  stack.py verify [--full]                    archives against the manifest; every laid file in Data against installed.json
  stack.py prune | evict                      cut a verified big row to its plugins | delete local archives once cached

Machine: `stack.py --machine NAME <cmd>` (or ARGONIA_PLAY) drives that game machine; the default is argonia-play.
`stack.ps1 on` always starts from bare Data, which is the exact undo. Nothing staged here is committed (decision 0003).
"""
import argparse
import base64
import fnmatch
import hashlib
import io
import json
import ntpath
import os
import pathlib
import re
import shutil
import struct
import time
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
MANIFEST = REPO / "mods" / "dependencies.json"
HOME = pathlib.Path.home()
MODS = HOME / ".argonia" / "mods"
STACK = HOME / ".argonia" / "stack"
MO2 = STACK / "MO2"
PROFILE = "Argonia"  # the BM&V world: every play row
NEWWORLD = "NewWorld"  # the new world (phase nw-02): every play row, then the newworld rows


def installed_name(profile):
    return "installed.json" if profile == PROFILE else f"installed-{profile}.json"
RUN = str(HERE / "run.sh")


def per_machine(path: pathlib.Path) -> pathlib.Path:
    """argonia-play keeps the old path; another machine (ARGONIA_PLAY) gets <name>-<machine> beside it."""
    m = os.environ.get("ARGONIA_PLAY", "argonia-play")
    return path if m == "argonia-play" else path.with_name(f"{path.name}-{m}")
API = "https://api.nexusmods.com/v1"
CACHE_BUCKET = "argonia-private-050977237313"
GAME_DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data" + "\\"
MAX_PATH = 259  # Skyrim's loose-file scan overruns a MAX_PATH buffer on any path of 260+ characters (0.0)
DATA_DIRS = {"meshes", "textures", "scripts", "skse", "interface", "sound", "music", "seq", "nemesis_engine",
             "pandora_engine", "mcm", "source", "strings", "video", "lodsettings", "grass", "shadersfx", "calientetools",
             "netscriptframework", "dyndolod", "materials", "platform"}
PLUGIN_EXT = (".esp", ".esm", ".esl")
RESERVE = 10 << 30  # the build VM's disk is shared by every lane: no write over 2 GB may leave less than this free
FLOOR = 3 << 30  # the least `stage --reserve-gb` may lower it to, for one run the lead makes with no other writer


def room(need, what):
    """Refuse a write of `need` bytes that would leave under RESERVE free on the build VM (planner, 2026-10-29)."""
    free = shutil.disk_usage(HOME).free
    if need > (2 << 30) and free - need < RESERVE:
        raise SystemExit(f"{what}: needs {need >> 30} GB, {free >> 30} GB free; would leave under {RESERVE >> 30} GB")


# ---- manifest -----------------------------------------------------------------------------------------------------

def manifest():
    return json.loads(MANIFEST.read_text())


def save_manifest(doc):
    MANIFEST.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")


def chosen(doc, dev):
    """The rows stage places, in load order: play and newworld rows (dev rows with --dev). The Argonia profile lays
    all but the newworld rows; the NewWorld profile lays them all (profile_rows)."""
    return [m for m in doc["mods"] if m["profile"] in ("play", NEWWORLD.lower()) or (m["profile"] == "dev" and dev)]


def profile_rows(rows, profile):
    return [m for m in rows if profile == NEWWORLD or m["profile"] != NEWWORLD.lower()]


# ---- fetch --------------------------------------------------------------------------------------------------------

def secret(name):
    for line in (HOME / ".argonia" / "secrets.env").read_text().splitlines():
        m = re.match(rf"\s*(?:export\s+)?{name}=(.+)", line)
        if m:
            return m.group(1).strip().strip('"')
    raise SystemExit(f"{name} missing from ~/.argonia/secrets.env")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while c := f.read(1 << 22):
            h.update(c)
    return h.hexdigest()


def archive_path(m):
    s = m["source"]
    if "nexus" in s:
        have = [f for f in MODS.glob(f"{s['mod']}-{s['file']}-*") if f.stat().st_size > 0 and not f.name.endswith(".part")]
        return have[0] if have else MODS / f"{s['mod']}-{s['file']}-{m['archive']}"
    if "github" in s:
        return MODS / f"gh-{s['github'].replace('/', '_')}-{s['asset']}"
    if "built" in s:  # our own build (skse_build.sh pack): a tar of the plugins and inis, named by its own content hash,
        # so a lane's new pack lies beside main's and main fetches only what its record names
        return MODS / (f"built-{s['built']}-{m['sha256'][:12]}.tar" if m.get("sha256") else f"built-{s['built']}.tar")
    return MODS / f"vault-{s['vault']}.tar"


def download(url, dest, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "argonia-stack/0.2", **(headers or {})})
    tmp = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(req, timeout=600) as r, open(tmp, "wb") as f:
        while c := r.read(1 << 20):
            f.write(c)
    tmp.rename(dest)


def s3(*args):
    return subprocess.run(["aws", "s3", *args, "--region", "eu-west-2", "--only-show-errors"], capture_output=True, text=True)


def fetch_one(m, key):
    dest = archive_path(m)
    if dest.exists() and dest.stat().st_size > 0:
        return dest, "have"
    if "built" in m["source"] and m.get("sha256"):
        # a pack stored before packs were named by their content hash: taken up under its keyed name when it is the
        # one the row records (locally, else from the private cache), never otherwise
        old = MODS / f"built-{m['source']['built']}.tar"
        if not (old.exists() and old.stat().st_size > 0) and cached_sha(old.name) == m["sha256"]:
            s3("cp", f"s3://{CACHE_BUCKET}/mods/{old.name}", str(old))
        if old.exists() and old.stat().st_size > 0 and sha256(old) == m["sha256"]:
            os.replace(old, dest)   # taken up, never copied: a pack of 1.2 GB stood on the disk twice
            return dest, "have"
    s = m["source"]
    room(m.get("size_kb", 0) * 1024, f"fetch {m['id']}")
    if s3("cp", f"s3://{CACHE_BUCKET}/mods/{dest.name}", str(dest)).returncode == 0:
        return dest, "cache"  # the private cache holds every archive once fetched (evict deletes local copies)
    if "nexus" in s:
        link = json.load(urllib.request.urlopen(urllib.request.Request(
            f"{API}/games/{s['nexus']}/mods/{s['mod']}/files/{s['file']}/download_link.json",
            headers={"apikey": key, "User-Agent": "argonia-stack/0.2"}), timeout=60))[0]["URI"]
        download(urllib.parse.quote(link, safe=":/?&=%~+"), dest)
    elif "github" in s:
        download(f"https://github.com/{s['github']}/releases/download/{urllib.parse.quote(s['tag'], safe='')}/"
                 f"{urllib.parse.quote(s['asset'])}", dest)
    elif "built" in s:  # our own SKSE plugin: made by `skse_build.sh build` then `pack`, never downloaded
        raise OSError(f"{dest.name} is not built here or cached: run infra/gpu-box/skse_build.sh build, then pack")
    else:  # a manual download (ModDB): only the private cache holds it
        raise OSError(f"{dest.name} is not in s3://{CACHE_BUCKET}/mods/ (a manual download: upload it there)")
    return dest, "got"


def cached_sha(name):
    """The sha256 the private cache recorded for an archive (object metadata), or None if it is not cached."""
    r = subprocess.run(["aws", "s3api", "head-object", "--bucket", CACHE_BUCKET, "--key", f"mods/{name}", "--region",
                        "eu-west-2", "--query", "Metadata.sha256", "--output", "text"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() not in ("", "None") else None


def cache(path, h):
    """The archive into s3://<cache>/mods/ with its sha256, unless it is already there with that hash."""
    if cached_sha(path.name) != h:
        r = s3("cp", str(path), f"s3://{CACHE_BUCKET}/mods/{path.name}", "--metadata", f"sha256={h}")
        if r.returncode != 0:
            raise SystemExit(f"cache {path.name}: {r.stderr[-300:]}")


def built_missing(doc):
    """Our own packs (built rows: made by a tool, never downloadable) the update would fetch and could not: neither its
    content-hash name, nor the legacy name hashing to the row's record, locally, nor the private cache holding either
    with that hash."""
    missing = []
    for m in doc["mods"]:
        if "built" not in m["source"] or not m.get("sha256"):
            continue
        keyed, old = archive_path(m), MODS / f"built-{m['source']['built']}.tar"
        if keyed.exists() and keyed.stat().st_size > 0:
            continue
        if old.exists() and old.stat().st_size > 0 and sha256(old) == m["sha256"]:
            continue
        if m["sha256"] in (cached_sha(keyed.name), cached_sha(old.name)):
            continue
        missing.append(f"{m['id']}: {keyed.name}")
    return missing


def cmd_packs_present(a):
    """The shared test's row: every pack of ours the update will copy is here or cached by its recorded hash."""
    missing = built_missing(manifest())
    for x in missing:
        print(f"MISSING {x}: build it by its tool's own step (skse_build.sh build, pack; record-built)")
    if missing:
        raise SystemExit(f"{len(missing)} pack(s) of ours missing")
    print("packs present: every built pack the update copies is here or cached by its hash")


def cmd_record_built(a):
    """A lane's own pack recorded in its tree's manifest: the keyed archive skse_build.sh pack made (the sha256 it
    printed), checked, cached and its row's sha256 moved. Main's row moves only when the lane lands."""
    doc = manifest()
    m = next((x for x in doc["mods"] if x["id"] == a.id and "built" in x["source"]), None)
    if m is None:
        raise SystemExit(f"record-built: {a.id} is not a built row")
    path = MODS / f"built-{m['source']['built']}-{a.sha[:12]}.tar"
    if not path.exists() or sha256(path) != a.sha:
        raise SystemExit(f"record-built: {path.name} is missing or does not hash to {a.sha[:12]}: pack again")
    cache(path, a.sha)
    m["sha256"] = a.sha
    save_manifest(doc)
    print(f"recorded {a.id}: {a.sha[:12]} ({path.name})")


def cmd_evict(a):
    """Delete each local archive once the private cache holds it with the manifest's sha256 (stage refetches)."""
    freed = 0
    for m in manifest()["mods"]:
        p = archive_path(m)
        if p.exists() and m.get("sha256"):     # a row with no recorded sha256 cannot be verified: its archive stays
            cache(p, m["sha256"])
            freed += p.stat().st_size
            p.unlink()
    print(f"evicted {freed >> 20} MB of archives; s3://{CACHE_BUCKET}/mods/ holds them")


def fetch_owed(doc, stack=None):
    """The rows whose archive a stage would read: those not staged under their present key, a row with no recorded
    hash among them. An update downloaded every archive the build VM had dropped, 9.7 GB of one that was staged and
    unchanged, and filled the disk (2026-12-23)."""
    stack = stack or STACK
    mo2 = stack / "MO2"
    laid = {m["id"] for m in chosen(doc, True)
            if m.get("sha256") and staged_ok(m, stage_key(m), stack / "staged", mo2 / "mods", mo2 / "tools")}
    return {m["id"] for m in chosen(doc, False)} - laid


def cmd_fetch(a):
    doc = manifest()
    MODS.mkdir(parents=True, exist_ok=True)
    key, bad, changed = secret("NEXUS_API_KEY"), [], False
    owed = fetch_owed(doc) if getattr(a, "owed", False) else None
    if owed is not None:
        print(f"fetch: {len(owed)} of {len(doc['mods'])} rows owed (the rest are staged as the list records them): "
              f"{' '.join(sorted(owed)) or 'none'}")
    for m in doc["mods"]:
        if (a.only and m["id"] not in a.only) or (owed is not None and m["id"] not in owed):
            continue
        try:
            path, how = fetch_one(m, key)
        except (urllib.error.URLError, OSError) as e:
            print(f"FAIL  {m['id']}: {e}")
            bad.append(m["id"])
            continue
        h = sha256(path)
        if m.get("sha256") in (None, "") or (a.record and m["sha256"] != h):
            m["sha256"], changed = h, True
            print(f"{how:5} {m['id']}: recorded {h[:12]}")
        elif m["sha256"] != h:
            print(f"BAD   {m['id']}: sha256 {h[:12]} != manifest {m['sha256'][:12]}")
            bad.append(m["id"])
        else:
            print(f"{how:5} {m['id']}: ok")
        if m["sha256"] == h:
            cache(path, h)
    if changed:
        save_manifest(doc)
    if bad:
        raise SystemExit(f"{len(bad)} failed: {', '.join(bad)}")


# ---- stage --------------------------------------------------------------------------------------------------------

def unpack(archive, dest):
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    head = open(archive, "rb").read(8)
    if head.startswith(b"Rar!"):  # RAR5: p7zip cannot decode it
        subprocess.run(["unrar", "x", "-o+", "-inul", str(archive), str(dest) + "/"], check=True, capture_output=True)
    elif archive.suffix == ".tar":
        subprocess.run(["tar", "-xf", str(archive), "-C", str(dest)], check=True)
    else:
        subprocess.run(["7z", "x", "-y", f"-o{dest}", str(archive)], check=True, capture_output=True)
    # Some zips store Windows paths ("Interface\\x.txt") as flat names; turn them into folders.
    for f in sorted(dest.rglob("*"), key=lambda x: -len(x.parts)):
        if "\\" in f.name:
            target = f.parent.joinpath(*[s for s in f.name.split("\\") if s])
            target.parent.mkdir(parents=True, exist_ok=True)
            if f.is_dir():
                shutil.copytree(f, target, dirs_exist_ok=True)
                shutil.rmtree(f)
            else:
                f.rename(target)


class Resume:
    """A row's stage progress on disk (decision 0037): steps done under one stage key, so a build VM killed
    mid-unpack (spot reclaim) resumes at the step it was on. A different key, or no file, is a fresh start."""

    def __init__(self, path, key):
        self.path, self.key, self.steps = pathlib.Path(path), key, []
        try:
            doc = json.loads(self.path.read_text())
            if doc["key"] == key:
                self.steps = list(doc["steps"])
        except (OSError, ValueError, KeyError):
            pass
        self.fresh = not self.steps

    def done(self, step):
        return step in self.steps

    def mark(self, step):
        self.steps.append(step)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"key": self.key, "steps": self.steps}))
        tmp.replace(self.path)  # atomic: a kill leaves the old or the new list, never half

    def listing(self, name):
        """Where an inner archive's member listing is kept until the row is staged (stage_nested, complete_nested)."""
        return self.path.with_name(f"{self.path.stem}.{name}.json")

    def clear(self):
        self.path.unlink(missing_ok=True)
        for f in self.path.parent.glob(f"{self.path.stem}.*.json"):
            f.unlink()


def unrar_into(inner, data):
    """Lay a rar into Data (unrar -o+ overwrites what a cut run left)."""
    subprocess.run(["unrar", "x", "-o+", "-inul", str(inner), str(data) + "/"], check=True)


def rar_listing(inner):
    """{member (as stored, '/'): unpacked size} of every file a rar holds (`unrar lt`: a Name, Type, Size block each)."""
    out = subprocess.run(["unrar", "lt", str(inner)], check=True, capture_output=True, text=True).stdout
    files, cur = {}, {}

    def flush():
        if cur.get("Type") == "File" and "Name" in cur:
            files[cur["Name"].replace("\\", "/")] = int(cur.get("Size", "0").split()[0])

    for line in out.splitlines():
        k, sep, v = line.strip().partition(": ")
        if not sep:
            continue
        if k == "Name":
            flush()
            cur = {}
        cur[k] = v
    flush()
    return files


class CachedArchive(io.RawIOBase):
    """A file in the private cache read by byte range (seekable), so a tar's member headers are read without
    fetching the tar."""

    def __init__(self, name):
        self.key, self.pos = f"mods/{name}", 0
        r = subprocess.run(["aws", "s3api", "head-object", "--bucket", CACHE_BUCKET, "--key", self.key, "--region",
                            "eu-west-2", "--query", "ContentLength", "--output", "text"],
                           capture_output=True, text=True, check=True)
        self.size = int(r.stdout.strip())

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def readinto(self, b):
        n = min(len(b), self.size - self.pos)
        if n <= 0:
            return 0
        with tempfile.NamedTemporaryFile() as t:
            self.get(self.pos, n, t.name)
            data = pathlib.Path(t.name).read_bytes()
        b[:len(data)] = data
        self.pos += len(data)
        return len(data)

    def get(self, start, n, dest):
        subprocess.run(["aws", "s3api", "get-object", "--bucket", CACHE_BUCKET, "--key", self.key, "--region",
                        "eu-west-2", "--range", f"bytes={start}-{start + n - 1}", str(dest)],
                       check=True, capture_output=True)


def inner_archive(m, archive, name, dest):
    """One inner archive of a nested row (BM&V's Data2.rar) out of the row's tar into `dest`: from the local tar when
    it is here, else by byte range from the private cache, so the outer tar never needs to be on disk beside it."""
    local = archive.exists()
    fo = open(archive, "rb") if local else io.BufferedReader(CachedArchive(archive.name), 1 << 16)
    with fo, tarfile.open(fileobj=fo, mode="r:") as tf:
        for ti in tf:
            if ti.isfile() and pathlib.PurePosixPath(ti.name).name.lower() == name.lower():
                room(ti.size, f"{m['id']}: fetch {name}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                if local:
                    with tf.extractfile(ti) as src, open(dest, "wb") as out:
                        shutil.copyfileobj(src, out, 1 << 22)
                else:
                    fo.raw.get(ti.offset_data, ti.size, dest)
                if dest.stat().st_size != ti.size:
                    raise SystemExit(f"{m['id']}: {name} came out {dest.stat().st_size} bytes, the tar holds {ti.size}")
                return dest
    raise SystemExit(f"{m['id']}: {name} not in {archive.name}")


def lay_need(listing, data):
    """Bytes laying a rar adds to Data: each member not already there at its size (a resumed lay overwrites in place)."""
    need = 0
    for rel, size in listing.items():
        f = data / rel
        if not (f.exists() and f.stat().st_size == size):
            need += size - (f.stat().st_size if f.exists() else 0)
    return need


def nested_listing(m, archive, name, work, r):
    """An inner rar's member listing, kept beside the row's progress marks; a missing one is read from the rar again
    (fetched alone, listed, deleted)."""
    f = r.listing(name)
    if f.exists():
        return json.loads(f.read_text())
    inner = inner_archive(m, archive, name, work / name)
    try:
        listing = rar_listing(inner)
    finally:
        inner.unlink(missing_ok=True)
    f.write_text(json.dumps(listing))
    return listing


def stage_nested(m, key, archive, work, data, progress, get_fn=inner_archive, unrar_fn=unrar_into, list_fn=rar_listing):
    """A row whose archive holds archives (BM&V: a 9 GB tar of Data1.rar and Data2.rar, 26 GB laid). One inner rar at a
    time is taken out of the tar (or read by range from the cache), listed, laid and deleted, so the disk never holds
    more than the laid copy plus one inner rar; `room` is asked before the rar is fetched and again before it is laid.
    Each rar is marked on disk when laid; a rerun after a kill skips the laid rars and redoes a cut one over its
    partial files. A changed stage key (or no mark) clears the partial copy first."""
    r = Resume(progress, key)
    if r.fresh:
        shutil.rmtree(data, ignore_errors=True)
        r.clear()
    data.mkdir(parents=True, exist_ok=True)
    r.path.parent.mkdir(parents=True, exist_ok=True)
    for name in m["nested"]:
        if r.done(f"rar:{name}"):
            kept = r.listing(name)
            gone = [p for p in (json.loads(kept.read_text()) if kept.exists() else {})
                    if not (data / p).is_file() and not left_out_on_purpose(p.lower(), m)]
            if not gone:
                print(f"  {m['id']}: {name} already laid (resumed)", flush=True)
                continue
            print(f"  {m['id']}: {name} was laid but {len(gone)} of its files are gone (e.g. {gone[0]}): laid again",
                  flush=True)
        inner = get_fn(m, archive, name, work / name)
        try:
            listing = list_fn(inner)
            r.listing(name).write_text(json.dumps(listing))
            room(lay_need(listing, data), f"{m['id']}: lay {name}")
            unrar_fn(inner, data)
        finally:
            inner.unlink(missing_ok=True)
        r.mark(f"rar:{name}")
        print(f"  {m['id']}: laid {name}", flush=True)
    return r

def stage_need(m, size):
    """Bytes a plain row's stage needs free: the archive unpacked plus the staged copy (x3 for a compressed archive; a
    pack of ours is a plain tar, so exactly two of it). A nested row asks `room` itself, one inner rar at a time
    (stage_nested)."""
    return size * (2 if "built" in m["source"] else 3)


def staged_held(data):
    """Bytes a staged row's own old copy gives back: it is deleted before the new one is unpacked."""
    return sum(f.stat().st_size for f in data.rglob("*") if f.is_file() and f.stat().st_nlink == 1) if data.is_dir() else 0


def update_need(m):
    """Bytes an update needs free for a row it stages: its archive unless it is here, and what its stage writes beyond
    the old copy it deletes first."""
    size = m.get("size_kb", 0) * 1024
    here = archive_path(m).exists() or ("built" in m["source"] and (MODS / f"built-{m['source']['built']}.tar").exists())
    return (0 if here else size) + max(0, stage_need(m, size) - staged_held(MO2 / "mods" / m["id"]))


def ci(base, rel):
    """Resolve an archive-relative path case-insensitively (FOMODs are written on Windows)."""
    cur = base
    for part in re.split(r"[\\/]+", rel.strip("\\/")):
        if not part:
            continue
        hit = [c for c in cur.iterdir() if c.name.lower() == part.lower()] if cur.is_dir() else []
        if not hit:
            return None
        cur = hit[0]
    return cur


def copy_into(src, dst):
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def data_root(src):
    """Descend through single wrapper folders to the data root."""
    root = src
    while True:
        items = [f for f in root.iterdir() if not f.name.startswith(".")]
        dirs = [f for f in items if f.is_dir()]
        loose = [f for f in items if f.is_file() and f.suffix.lower() in DOC_EXT]  # an example config, a readme
        if len(dirs) == 1 and len(items) - len(loose) == 1 and dirs[0].name.lower() == "data":
            return dirs[0]  # SkyLink AI: Data/ beside claude_desktop_config_example.json
        if len(items) == 1 and dirs and dirs[0].name.lower() not in DATA_DIRS:
            root = dirs[0]
        else:
            return root


DOC_EXT = (".txt", ".md", ".pdf", ".jpg", ".png", ".url", ".json", ".docx")
SKIP_TOP = ("docs", "fomod", "meta.ini", "readme", "license", "licence", "copying", "changes", "exceptions", "credits",
            "changelog")


def place_plain(src, data):
    root = data_root(src)
    for f in root.iterdir():
        if not f.name.lower().startswith(SKIP_TOP) and not (f.is_file() and f.suffix.lower() in (".txt", ".md", ".pdf",
                                                                                                   ".jpg", ".png", ".url")):
            copy_into(f, data / f.name)


def fomod(src, data, choices):
    """A FOMOD installer: required files, then per group the options named in the row's "fomod" (group name ->
    option names), else the group's Required and Recommended options (the first option for a select-exactly-one
    group with none), condition flags and the conditional installs. Returns the options taken, for the record."""
    cfg = next((p for p in src.rglob("*") if p.name.lower() == "moduleconfig.xml"), None)
    base = cfg.parent.parent
    raw = cfg.read_bytes()
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig", errors="replace")
    root = ET.fromstring(re.sub(r"^<\?xml[^>]*\?>", "", text.strip()))
    files, flags, taken = [], {}, []

    def add(node):
        for el in node:
            if el.tag in ("file", "folder"):
                files.append((int(el.get("priority", 0)), el.tag, el.get("source", ""), el.get("destination")))

    def holds(dep):
        op = dep.get("operator", "And")
        res = []
        for d in dep:
            if d.tag == "flagDependency":
                res.append(flags.get(d.get("flag")) == d.get("value"))
            elif d.tag == "dependencies":
                res.append(holds(d))
            else:  # file or game dependencies: assume met (we install the files the profile names)
                res.append(True)
        return all(res) if op == "And" else any(res)

    req = root.find("requiredInstallFiles")
    if req is not None:
        add(req)
    for step in root.iter("installStep"):
        vis = step.find("visible")
        if vis is not None and not holds(vis):
            continue
        for group in step.iter("group"):
            gname, gtype = group.get("name", ""), group.get("type", "")
            plugins = list(group.iter("plugin"))

            def ptype(p):
                t = p.find("typeDescriptor/type")
                if t is not None:
                    return t.get("name")
                d = p.find("typeDescriptor/dependencyType/defaultType")
                return d.get("name") if d is not None else "Optional"
            if gname in choices:
                pick = [p for p in plugins if p.get("name") in choices[gname]]
                missing = set(choices[gname]) - {p.get("name") for p in pick}
                if missing:
                    raise SystemExit(f"FOMOD group {gname!r} has no option {sorted(missing)}")
            else:
                pick = [p for p in plugins if ptype(p) in ("Required", "Recommended")]
                if gtype in ("SelectExactlyOne", "SelectAtLeastOne") and not pick:
                    pick = [p for p in plugins if ptype(p) != "NotUsable"][:1]
                if gtype == "SelectExactlyOne":
                    pick = pick[:1]
            for p in pick:
                taken.append(f"{gname}: {p.get('name')}")
                fl = p.find("files")
                if fl is not None:
                    add(fl)
                for f in p.iter("flag"):
                    flags[f.get("name")] = (f.text or "").strip()
    cond = root.find("conditionalFileInstalls")
    if cond is not None:
        for pat in cond.iter("pattern"):
            dep = pat.find("dependencies")
            if dep is None or holds(dep):
                add(pat.find("files"))
    for _, kind, source, dest in sorted(files, key=lambda x: x[0]):
        s = ci(base, source)
        if s is None:
            raise SystemExit(f"FOMOD source missing: {source}")
        d = data / dest.replace("\\", "/").strip("/") if dest else (data if kind == "folder" else data / s.name)
        copy_into(s, d)
    return taken


def place(m, src, data, tools, root):
    how = m.get("install")
    if how == "root":  # SKSE: loader and DLLs beside the game, its scripts into Data
        (base,) = [d for d in src.iterdir() if d.is_dir()]
        for f in base.iterdir():
            if f.suffix.lower() in (".exe", ".dll"):
                copy_into(f, root / f.name)
        copy_into(base / "Data", data)
        return []
    if how == "tool":
        copy_into(src, tools / m["id"])
        return []
    if m.get("pick"):  # archive-relative paths, "x/*" copies x's contents; fixed choices from 0.0
        for part in m["pick"]:
            p = ci(src, part[:-2] if part.endswith("/*") else part)
            if p is None:
                raise SystemExit(f"{m['id']}: {part} not in the archive")
            if part.endswith("/*"):
                for f in p.iterdir():
                    copy_into(f, data / f.name)
            else:
                copy_into(p, data / (m.get("pick_to", {}).get(part) or p.name))
        return []
    if any(p.name.lower() == "moduleconfig.xml" for p in src.rglob("*")):
        return fomod(src, data, m.get("fomod", {}))
    place_plain(src, data)
    return []


def left_out_on_purpose(p, m):
    """An archive path (lower case, '/') that prune removes on purpose: tool leftovers, or the row's own `drop` list
    (BM&V's ELFX-edited meshes, 2026-11-08: the completeness check failed the stage on all 62)."""
    if p.endswith((".bat", ".pdb")) or (pathlib.PurePath(p).name.startswith("put your ") and p.endswith(".txt")):
        return True
    return any(fnmatch.fnmatch(p, d.lower()) or p.startswith(d.lower().rstrip("/") + "/") for d in m.get("drop", []))


def complete_nested(m, archive, data, work, r):
    """Every file of a nested row's inner archives is laid (owner, 2026-11-05: 100% of BM&V, nothing missing): each
    inner rar's listing (kept when it was laid, else read again one rar at a time) against the staged copy, bar what
    prune removes on purpose."""
    want = set()
    for name in m["nested"]:
        want.update(n.lower() for n in nested_listing(m, archive, name, work, r))
    have = {str(f.relative_to(data)).lower() for f in data.rglob("*") if f.is_file()}
    missing = sorted(p for p in want - have if not left_out_on_purpose(p, m))
    if missing:
        raise SystemExit(f"{m['id']}: {len(missing)} archive files not laid, e.g. {missing[:3]}")
    print(f"  {m['id']}: complete: {len(want)} archive files, all laid")


def assets_only(data):
    """An asset-only row (owner, 2026-11-08): its plugins are never active, and a BSA loads only beside an active
    plugin of its name, so each BSA is extracted loose (a loose file the mod already ships wins, as in game) and
    the BSAs and plugins leave the staged folder."""
    import sys
    sys.path.insert(0, str(REPO / "tools"))
    from navmesh import bsa
    n = 0
    for arc in sorted(data.glob("*.bsa")):
        a = bsa.Archive(bsa.local(arc))
        room(sum(v[1] for v in a.files.values()) * 2, f"extract {arc.name}")
        for key in a.files:
            dst = data / key
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(a.get(key))
                n += 1
        arc.unlink()
    for f in data.iterdir():
        if f.suffix.lower() in PLUGIN_EXT:
            f.unlink()
    print(f"  asset-only: {n} files extracted from BSAs; plugins and BSAs removed")


NIFCONV = pathlib.Path.home() / ".argonia" / "bin" / "nifconv"  # infra/gpu-box/nifconv/build.sh


def convert_le(data):
    """A 2011 (Skyrim LE, stream 83) pack's meshes to Skyrim SE (stream 100) in place, by nifconv (nifly's
    OptimizeFor: NiTriShape to BSTriShape, vertex layout, skin partitions). An SE mesh is left as it is."""
    nifs = [f for f in data.rglob("*") if f.is_file() and f.suffix.lower() == ".nif"]
    if not NIFCONV.exists():
        raise SystemExit(f"{NIFCONV} not built: run infra/gpu-box/nifconv/build.sh")
    tmp = data.with_name(data.name + ".conv")
    req = "".join(f"conv\t{f}\t{tmp / f.relative_to(data)}\n" for f in nifs)
    out = subprocess.run([str(NIFCONV), "--batch"], input=req, text=True, capture_output=True, check=True).stdout.split("\n")
    bad = [f"{f.relative_to(data)}: {a}" for f, a in zip(nifs, out) if not a.startswith("ok")]
    if bad:
        shutil.rmtree(tmp, ignore_errors=True)
        raise SystemExit(f"nifconv: {len(bad)} of {len(nifs)} meshes failed, e.g. {bad[:3]}")
    le = sum(1 for a in out if a == "ok 83")
    for f in nifs:
        os.replace(tmp / f.relative_to(data), f)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"  convert_le: {le} of {len(nifs)} meshes LE to SE (the rest already SE)")


def prune(data, m):
    for f in list(data.rglob("*")):
        if f.is_file() and (f.name.lower().startswith("put your ") and f.suffix.lower() == ".txt"
                            or f.suffix.lower() in (".bat", ".pdb")):
            f.unlink()
    # Only a row that asks drops its non-ASCII folders (Rim Parry's sound backups did): a blanket rule deleted BM&V's
    # meshes/clutter/Oaristys/Forge/Linen° and its 42 meshes (2026-11-05).
    for d in sorted((x for x in data.rglob("*") if x.is_dir() and (x.name in ("BEIFEN",) or
                     (m.get("drop_nonascii") and not x.name.isascii()))), key=lambda x: -len(x.parts)):
        shutil.rmtree(d, ignore_errors=True)
    for pat in m.get("drop", []):
        gone = 0
        for f in list(data.rglob("*")):
            if f.exists() and fnmatch.fnmatch(str(f.relative_to(data)).lower(), pat.lower()):
                gone += sum(1 for x in f.rglob("*") if x.is_file()) if f.is_dir() else 1
                shutil.rmtree(f) if f.is_dir() else f.unlink()
        print(f"  {m['id']}: drop {pat}: {gone} files" + ("" if gone else " (matched nothing: a stale drop list?)"))
    for d in sorted((x for x in data.rglob("*") if x.is_dir()), key=lambda x: -len(x.parts)):
        if not any(d.iterdir()):
            d.rmdir()
    too_long = [f for f in data.rglob("*") if f.is_file() and len(GAME_DATA) + len(str(f.relative_to(data))) > MAX_PATH]
    if too_long:
        raise SystemExit(f"paths too long for Skyrim in {m['id']}: {too_long[0].relative_to(data)}")


DDS = re.compile(rb"[\x20-\x7e]{3,200}?\.dds", re.I)


def nif_textures(raw):
    """Texture paths (lower case, under textures/) a nif's strings name."""
    out = set()
    for t in DDS.findall(raw):
        t = t.decode().lower().replace("\\", "/")
        t = t[t.find("textures/"):] if "textures/" in t else t.lstrip("/")  # a length byte may precede it
        out.add(t if t.startswith("textures/") else "textures/" + t)
    return out


def set_ini(text, section, key, value):
    """Set key=value inside [section] (any section when None), adding it when absent; keeps the file's spacing."""
    lines, sec, done, insert_at = text.splitlines(), None, False, None
    for i, line in enumerate(lines):
        s = re.match(r"\s*\[([^\]]+)\]", line)
        if s:
            if sec is not None and section and sec.lower() == section.lower() and insert_at is None:
                insert_at = i
            sec = s.group(1)
            continue
        k = re.match(rf"(\s*{re.escape(key)}\s*=\s*)([^;#\r\n]*?)(\s*([;#].*)?)$", line)
        if k and (section is None or (sec or "").lower() == section.lower()):
            lines[i], done = f"{k.group(1)}{value}{k.group(3)}", True
            break
    if not done:
        if section and insert_at is None and not any(re.match(rf"\s*\[{re.escape(section)}\]", x, re.I) for x in lines):
            lines += [f"[{section}]", f"{key} = {value}"]
        else:
            lines.insert(insert_at if insert_at is not None else len(lines), f"{key} = {value}")
    return "\n".join(lines) + "\n"


def apply_ini(m, data):
    """The row's settings: {"file": glob under the mod, "section": name or null, "set": {key: value}}, the manifest's
    """
    for edit in m.get("ini", []):
        hits = [f for f in data.rglob("*") if f.is_file()
                and fnmatch.fnmatch(str(f.relative_to(data)).replace("\\", "/").lower(), edit["file"].lower())]
        if not hits:
            raise SystemExit(f"{m['id']}: no {edit['file']} to set")
        for f in hits:
            text = f.read_text(errors="ignore")
            for k, v in edit["set"].items():
                text = set_ini(text, edit.get("section"), k, v)
            f.write_text(text)
        print(f"  {m['id']}: set {', '.join(edit['set'])} in {edit['file']}")


def apply_files(m, data):
    """The row's own setting files: {"path": under the mod, "text": contents}, written beside the mod's files (1.12:
    Wind UI's settings.json and vanilla.txt; its licence allows installers to lay "your own setting files")."""
    for f in m.get("files", []):
        out = data / f["path"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f["text"])
        print(f"  {m['id']}: wrote {f['path']}")


def game_data():
    """The player's own game Data on the build VM (the owner's licensed copy; plugin.sh reads the same)."""
    return pathlib.Path(os.environ.get("ARGONIA_GAME_ROOT", HOME / "games" / "skyrimse")) / "Data"


def apply_vanilla(m, data):
    """The row's `vanilla_files`: {path under the mod: [archive, path inside]}, each a file of the player's own game
    copied out of its archive (bsa.py) and laid there, e.g. Skyrim's own DodgeBack.hkx as the standing backstep
    (owner walk 4, 2026-11-08). Derived at stage time from the player's copy (decision 0003); never committed."""
    import bsa
    for rel, (archive, inner) in m.get("vanilla_files", {}).items():
        out = data / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(bsa.read_file(str(game_data() / archive), inner))
        print(f"  {m['id']}: {rel} <- {archive}:{inner} ({sha256(out)[:16]})")


def masters_of(plugin):
    """The MAST entries of a plugin's TES4 header."""
    with open(plugin, "rb") as f:
        head = f.read(24)
        if head[:4] != b"TES4":
            return []
        body = f.read(struct.unpack("<I", head[4:8])[0])
    out, i = [], 0
    while i + 6 <= len(body):
        typ, size = body[i:i + 4], struct.unpack("<H", body[i + 4:i + 6])[0]
        if typ == b"MAST":
            out.append(body[i + 6:i + 6 + size].rstrip(b"\0").decode("latin-1"))
        i += 6 + size
    return out


def vanilla_plugins():
    return [n for n in (HERE / "vanilla-data-files.txt").read_text().split() if n.endswith(PLUGIN_EXT)]


# manifest fields that describe a row without changing what is laid; every other field is in LAID_FIELDS, and a
# field in neither fails the manifest test (a new documentary field left out re-keyed and re-laid every row,
# 2026-11-29's permissions_evidence and ai_clause_evidence: the whole stack laid again, its cut undone)
DOC_FIELDS = {"licence", "permission_summary", "ai_clause", "permission_ask", "permission_evidence", "runtime",
              "conflicts", "linked_or_forked_by", "plugins",
              "name", "why", "note", "drop_note", "keep_note", "vanilla_note",
              "permissions_evidence", "ai_clause_evidence", "author", "settings_why", "settings_note", "camera_note", "install_note",
              "drop_why", "contents", "required", "pick_note", "held_why"}
LAID_FIELDS = {"id", "group", "source", "profile", "sha256", "version", "archive", "size_kb", "asset_only", "from",
               "pick", "pick_to", "masters", "ini", "convert_le", "install", "drop", "drop_nonascii", "check", "files",
               "fomod", "vanilla_files", "nested", "inner_rars"}
# earlier documentary sets: a row staged under one of their keys is staged (its laid fields are the same), and its
# stamp is rewritten under the current key; the second is the first plus the two fields 2026-11-29 added
_PRE = {"licence", "permission_summary", "ai_clause", "permission_ask", "permission_evidence", "runtime",
        "conflicts", "linked_or_forked_by", "plugins", "name", "why", "note", "drop_note", "keep_note", "vanilla_note"}
_PRE2 = _PRE | {"permissions_evidence", "ai_clause_evidence"}
# the third is the current set before pick_note (a note on a row's pick, added 2026-11-30)
EARLIER_DOC = (_PRE, _PRE2, DOC_FIELDS - {"pick_note"})


def stage_key(m, doc=DOC_FIELDS) -> str:
    """A row's stage stamp: its manifest entry (not the permission or note fields): a row is re-staged (unpacked
    again) only when this changes."""
    laid = {k: v for k, v in m.items() if k not in doc}  # a permission or note edit does not re-stage
    return hashlib.sha256(json.dumps(laid, sort_keys=True).encode()).hexdigest()


def list_key(doc) -> str:
    """The mod list's key for what reaches the play machine: every top-level field but the list's own prose (_about)
    and each row's stage key in id order, so a row's note, reason or permission text moves nothing (#131: six of 56
    list commits from 19 Nov to 19 Dec changed prose alone and each would have started the play machine)."""
    top = {k: v for k, v in doc.items() if k not in ("mods", "_about")}
    rows = sorted((m["id"], stage_key(m)) for m in doc["mods"])
    return hashlib.sha256(json.dumps([top, rows], sort_keys=True).encode()).hexdigest()[:16]


def cmd_list_key(a):
    src = sys.stdin if a.file == "-" else open(a.file)
    print(list_key(json.load(src)))


def staged_ok(m, key, keys, mods, tools) -> bool:
    """The row is staged under `key` and its files are there: the stage leaves it alone."""
    kf = keys / f"{m['id']}.json"
    laid_ok = (tools / m["id"]).exists() if m.get("install") == "tool" else ((mods / m["id"]).exists() or m.get("install"))
    try:
        doc = json.loads(kf.read_text())
    except (OSError, ValueError):
        return False
    if not laid_ok or "key" not in doc:
        return False
    if doc["key"] != key and key == stage_key(m) and any(doc["key"] == stage_key(m, d) for d in EARLIER_DOC):
        doc["key"] = key  # staged under the old documentary set: the same laid fields, the stamp brought forward
        kf.write_text(json.dumps(doc))
    return doc["key"] == key


def cmd_plan(a):
    """What `stage` would unpack (rows whose stage key changed) and the room it needs. Prints JSON."""
    rows = chosen(manifest(), a.dev)
    STACK, MO2 = stack_dirs(a)  # noqa: N806
    todo = [m for m in rows if not staged_ok(m, stage_key(m), STACK / "staged", MO2 / "mods", MO2 / "tools")]
    need = sum(stage_need(m, archive_path(m).stat().st_size) if archive_path(m).exists() else 0 for m in todo)
    print(json.dumps({"restage": [m["id"] for m in todo], "need_bytes": need,
                      "read": [m["id"] for m in todo if holds_what_is_read(m, MO2 / "mods")]}))   # what readers here wait for
    return todo, need


STAGE_INPUTS = ("mods/dependencies.json", "infra/gpu-box")


def behind_main(repo=REPO):
    """Paths of STAGE_INPUTS that origin/main changed in commits this tree lacks. The real stack is shared by every
    lane: a stage from a tree behind main lays an older manifest over main's and pushes it to the machine."""
    g = ["git", "-C", str(repo)]
    subprocess.run(g + ["fetch", "-q", "origin", "main"], check=False, capture_output=True)
    out = subprocess.run(g + ["log", "--format=", "--name-only", "HEAD..origin/main", "--", *STAGE_INPUTS],
                         capture_output=True, text=True)
    return sorted({x for x in out.stdout.split() if x}) if out.returncode == 0 else []


def ready_tree(a):
    """--ready: this tree stands at the commit the update copies (state/copyable.json, else ready.json), its own truth,
    so its manifest is laid even when main has moved on since."""
    if not getattr(a, "ready", False):
        return False
    import json as _j
    st = pathlib.Path(os.environ.get("ARGONIA_STATE", pathlib.Path.home() / ".argonia/state"))
    # the one mark the update copies from (update_play_machine.sh mark_read): copyable.json, else ready.json
    # the update names the commit it copies where no mark holds it (the blackout trial builds main's newest unmarked)
    want = os.environ.get("ARGONIA_COPY_COMMIT") or _j.load(
        open(st / "copyable.json" if (st / "copyable.json").exists() else st / "ready.json"))["commit"]
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != want:
        raise SystemExit(f"stage --ready: this tree is at {head[:9]}, not the ready commit {want[:9]}")
    return True


def cmd_stage(a):
    """A stage of the build VM's own stack that has a row to lay whose files are read here (lays) holds the world for writing (tools/places/heavy_lock.py;
    it never touches the world file: the lock keeps readers off a half-laid row); one with none asks for no part of it
    and waits on nobody (2026-12-23: the owner's update waited four minutes on a lane's reader for a three-second stage
    that laid nothing), and so does one that lays only what the game alone reads (2026-12-25: a soundtrack and one shader
    include waited 590 s, the play machine up, on a lane's furnishing run). The profile's lists are swapped in whole either way. The shared test
    reads the staged plugins and models whole, and a pass that ran while a row was half laid went red on a plugin that
    was not there (red-626dcc: bmv restaged under it). Inside a job that already holds the world (the shared test's
    own SKSE stage) its grant covers this one; a scratch stage (--into) touches nothing the test reads."""
    if getattr(a, "into", None):
        return _stage(a)
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock("mod stage", world="write" if lays(a) else "none", fixed_gb=1.0):
        return _stage(a)


# what the game alone reads, no tool of this machine: a row of nothing else is laid beside the readers of the stack
GAME_ONLY = re.compile(r"^(?:.*/)?(?:music/.+\.(?:wav|xwm)|shaders/.+\.(?:hlsl|hlsli)|skse/plugins/[^/]+\.(?:dll|pdb))$", re.I)


def archive_names(p) -> list[str] | None:
    """The files in an archive, "/" between folders; None when it is not held or its list cannot be read."""
    import tarfile
    import zipfile
    try:
        if tarfile.is_tarfile(p):
            with tarfile.open(p) as t:
                return [m.name for m in t.getmembers() if not m.isdir()]
        with zipfile.ZipFile(p) as z:
            return [n.replace("\\", "/") for n in z.namelist() if not n.endswith(("/", "\\"))]
    except (OSError, zipfile.BadZipFile, tarfile.TarError):
        return None


def holds_what_is_read(m, mods) -> bool:
    """Whether laying this row moves a file a tool of this machine may be reading (a plugin, a model, a sheet, a sound a
    record names): its staged copy, which goes, or what its archive or its picked files bring. Yes where it cannot be told."""
    was = [f.relative_to(mods / m["id"]).as_posix() for f in (mods / m["id"]).rglob("*") if f.is_file()]
    brings = archive_names(archive_path(m))
    if brings and m.get("pick"):
        want = [str(x).replace("\\", "/").lower().strip("/") for x in m["pick"]]
        brings = [n for n in brings if any(fnmatch.fnmatch("/" + n.lower(), "*/" + w) or f"/{w}/" in f"/{n.lower()}" for w in want)]
    laid_apart = any(m.get(k) for k in ("nested", "inner_rars", "fomod", "vanilla_files", "files", "ini", "convert_le", "install"))
    return not brings or laid_apart or any(not GAME_ONLY.match(n) for n in was + brings)


def lays(a) -> bool:
    """Whether this stage has a row to lay whose files are read here, or an old one to take away."""
    rows = chosen(manifest(), a.dev)
    ids = {m["id"] for m in rows} | {"pandora-output", LODS, ALIASES, RECOLOURS}
    gone = (MO2 / "mods").is_dir() and any(d.name not in ids for d in (MO2 / "mods").iterdir())
    return bool(getattr(a, "again", None)) or gone or any(
        not staged_ok(m, stage_key(m), STACK / "staged", MO2 / "mods", MO2 / "tools") and holds_what_is_read(m, MO2 / "mods")
        for m in rows)


def _stage(a):
    global RESERVE
    if getattr(a, "reserve_gb", None) is not None:
        RESERVE = max(int(a.reserve_gb) << 30, FLOOR)
    rows = chosen(manifest(), a.dev)
    STACK, MO2 = stack_dirs(a)  # noqa: N806 (a scratch stage for a dry run, else the build VM's stack)
    # the shared test's own tree (tooling/ready_build.sh, READY_IN_TREE) stands at the very commit it judges, and the
    # stack it stages is laid only by that commit's own update: main moving on during its hour is no fault of it
    # (2026-12-08: an hour of green place checks thrown away at this step because a landing touched skse_build.sh)
    if not getattr(a, "into", None) and not ready_tree(a) and not os.environ.get("READY_IN_TREE"):
        stale = behind_main()
        if stale:
            raise SystemExit(f"stage: this tree is behind origin/main on {', '.join(stale)}; merge main first (the "
                             "stack is shared: an older manifest would be laid over main's and pushed)")
    again = set(getattr(a, "again", None) or ())   # rows laid whole again though their key is unchanged
    unknown = again - {m["id"] for m in rows}
    if unknown:
        raise SystemExit(f"stage --again: no such row: {', '.join(sorted(unknown))}")
    only = getattr(a, "only", None)
    if only:  # a dry run's chosen rows (scratch dir only, like --group)
        if not getattr(a, "into", None):
            raise SystemExit("--only stages into a scratch dir only (--into DIR)")
        rows = [m for m in rows if m["id"] in only]
    group = getattr(a, "group", None)
    if group:  # one group alone: a dry run's file lists, never the real stack (it would remove every other row)
        if not getattr(a, "into", None):
            raise SystemExit("--group stages into a scratch dir only (--into DIR)")
        rows = [m for m in rows if m["group"] == group]
    mods, tools, root, work = MO2 / "mods", MO2 / "tools", MO2 / "root", STACK / "_unpacked"
    keys = STACK / "staged"  # a row is re-staged only when its archive or its manifest entry changed
    for d in (mods, tools, root, keys):
        d.mkdir(parents=True, exist_ok=True)
    names, record, ids, pruned, restaged = [], {}, {m["id"] for m in rows}, set(), {"pandora-output"}
    hashed = set()
    prev = {}
    for profile in (NEWWORLD, PROFILE):
        if (STACK / installed_name(profile)).exists():
            prev.update(json.loads((STACK / installed_name(profile)).read_text())["files"])
    for d in list(mods.iterdir()):
        if d.name not in ids and d.name not in ("pandora-output", LODS, ALIASES, RECOLOURS):
            shutil.rmtree(d)
    for d in list(tools.iterdir()):  # a tool no row names any more
        if d.is_dir() and d.name not in ids:
            shutil.rmtree(d)
    for m in rows:
        data, key = mods / m["id"], stage_key(m)
        kf = keys / f"{m['id']}.json"
        if m["id"] not in again and staged_ok(m, key, keys, mods, tools):
            taken = json.loads(kf.read_text())["fomod"]
            if json.loads(kf.read_text()).get("pruned"):
                pruned.add(m["id"])
        else:
            # the old content's file record goes first: while it matches push/sent.json the tidy's cut takes the row
            # for pushed and would cut the new copy as it is laid (the profile record writes it again from disk)
            (keys / f"{m['id']}.files.json").unlink(missing_ok=True)
            src = work / m["id"]
            prog = STACK / "progress" / f"{m['id']}.json"
            if m.get("nested"):  # one inner rar at a time, out of the local tar or by range from the cache
                resume = stage_nested(m, key, archive_path(m), src, data, prog)
                taken = []
            else:
                if not archive_path(m).exists():
                    fetch_one(m, secret("NEXUS_API_KEY"))
                # room is asked before the old copy goes (it is freed first, so it counts): a refused row keeps its
                # staged copy, never left with none (htbm-cipactli, 2026-11-30)
                room(max(0, stage_need(m, archive_path(m).stat().st_size) - staged_held(data)), f"unpack {m['id']}")
                shutil.rmtree(data, ignore_errors=True)
                resume = None
                unpack(archive_path(m), src)
                for inner in sorted(src.glob("*.rar")) if m.get("inner_rars") else ():  # an archive of rars (Harvestables)
                    unrar_into(inner, src)
                    inner.unlink()
                data.mkdir()
                if m.get("install") == "tool":  # a tool is never a mod: nothing of it reaches Data
                    shutil.rmtree(tools / m["id"], ignore_errors=True)
                taken = place(m, src, data, tools, root)
            shutil.rmtree(src, ignore_errors=True)
            if m.get("asset_only"):
                assets_only(data)
            if m.get("convert_le"):
                convert_le(data)
            prune(data, m)
            if resume is not None:
                complete_nested(m, archive_path(m), data, src, resume)
                shutil.rmtree(src, ignore_errors=True)
            apply_ini(m, data)
            apply_files(m, data)
            apply_vanilla(m, data)
            if not getattr(a, "into", None):
                freed = retire_asset_copy(data, ASSETS / m["id"])
                if freed:
                    print(f"  {m['id']}: its hand-laid copy retired ({freed >> 20} MB)")
            restamp(data)
            kf.write_text(json.dumps({"key": key, "fomod": taken}))
            # the row's file record as soon as it is staged, so a stage stopped later (no room) leaves each staged
            # row pushable alone (push --only) and, once pushed, cuttable
            (keys / f"{m['id']}.files.json").write_text(json.dumps(row_files(data), indent=0))
            hashed.add(m["id"])
            if resume is not None:
                resume.clear()
            restaged.add(m["id"])
            print(f"staged {m['id']}" + (f" ({'; '.join(taken)})" if taken else ""))
        if m["id"] in pruned or (data.exists() and any(data.iterdir())):
            names.append(m["id"])
        record[m["id"]] = {"fomod": taken} if taken else {}
    shutil.rmtree(work, ignore_errors=True)
    # LODSettings for the worlds whose terrain LOD ships without one (lodsettings.py; the world map needs them),
    # derived from the staged mods; kept as made when a pruned row no longer holds its .btr files
    import lodsettings
    tmp = mods / f"{LODS}.new"
    shutil.rmtree(tmp, ignore_errors=True)
    if lodsettings.derive(mods, tmp):
        shutil.rmtree(mods / LODS, ignore_errors=True)
        tmp.rename(mods / LODS)
        restaged.add(LODS)
    shutil.rmtree(tmp, ignore_errors=True)
    if (mods / LODS).exists():
        names.append(LODS)
    # the texture aliases: a file a mod ships at one path, laid again at the path its own mesh names
    if only:   # chosen rows in a scratch dir: neither the derived folders nor a profile stands on them
        return restaged - {"pandora-output"}
    if lay_aliases(mods, mods / ALIASES):
        restaged.add(ALIASES)
    if (mods / ALIASES).exists():
        names.append(ALIASES)
    # leaf textures recoloured from the mod's own (newworld/sources/flora/recolour.json), above every mod
    py = pathlib.Path.home() / ".argonia" / "venv" / "bin" / "python"
    r = subprocess.run([str(py if py.exists() else "python3"), "-m", "tools.newworld.world.recolour", "lay",
                        str(mods), str(mods / RECOLOURS)], cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"recolour: {(r.stderr or r.stdout).strip()[-400:]}")
    if "changed" in r.stdout:
        print(f"  {RECOLOURS}: laid")
        restaged.add(RECOLOURS)
    if (mods / RECOLOURS).exists():
        names.append(RECOLOURS)
    names.append("pandora-output")  # filled when Pandora runs on the machine; highest priority
    (mods / "pandora-output").mkdir(exist_ok=True)
    all_names = names
    for profile in (PROFILE, NEWWORLD):
        prows = profile_rows(rows, profile)
        pids = {m["id"] for m in prows}
        names = [n for n in all_names if n in pids or n not in ids]  # derived folders (LODs, Pandora) in both
        laid = MO2 / "profiles" / profile
        prof = laid.with_name(f"{profile}.new")     # written aside, then swapped in: a reader never finds half a list
        shutil.rmtree(prof, ignore_errors=True)
        prof.mkdir(parents=True)
        (prof / "modlist.txt").write_text("".join(f"+{n}\r\n" for n in reversed(names)))  # MO2 order: highest first
        plugins, have, unmet = [], {p.lower() for p in vanilla_plugins()}, []
        order = {m["id"]: [x.lower() for x in m.get("plugins", [])] for m in prows}

        def plugin_key(n, f):
            """A row's own `plugins` list is its load order; else masters (.esm, .esl) before .esp, then by name
            (alphabetical alone put "Black Marsh North.esp" before its master "Black Marsh.esm", 2026-11-05)."""
            want = order.get(n, [])
            if f.name.lower() in want:
                return (0, want.index(f.name.lower()), "")
            return (1, 0 if f.suffix.lower() in (".esm", ".esl") else 1, f.name.lower())

        for n in names:
            for f in sorted((mods / n).iterdir(), key=lambda f: plugin_key(n, f)):
                if f.suffix.lower() in PLUGIN_EXT and f.name.lower() not in have:
                    missing = [x for x in masters_of(f) if x.lower() not in have]
                    if missing:
                        unmet.append(f"{n}: {f.name} needs masters not loaded before it: {missing}")
                    plugins.append(f.name)
                    have.add(f.name.lower())
        if unmet and not group:
            raise SystemExit("\n".join(unmet))
        print("\n".join(f"  (one group: {u})" for u in unmet))
        (prof / "plugins.txt").write_text("".join(f"*{p}\r\n" for p in plugins))
        (prof / "loadorder.txt").write_text("".join(f"{p}\r\n" for p in vanilla_plugins() + plugins))
        old = laid.with_name(f"{profile}.old")
        shutil.rmtree(old, ignore_errors=True)
        if laid.exists():
            laid.rename(old)
        prof.rename(laid)
        shutil.rmtree(old, ignore_errors=True)
        files = {}
        for n in names:  # later mods win
            hf = keys / f"{n}.files.json"  # the row's own file hashes, kept with its key: a skipped row is not re-hashed
            if (n in restaged and n not in hashed) or not hf.exists():
                # a row restaged now is hashed from disk even if it was pruned before: the pruned record is its old
                # content (BM&V's trimmed keep list stood in for the whole mod, 2026-11-05)
                if n in pruned and n not in restaged:  # pushed, verified on the machine and cut to its plugins here
                    own = {k: v[1] for k, v in prev.items() if v[0] == n}
                else:
                    own = row_files(mods / n)
                hf.write_text(json.dumps(own, indent=0))
            files.update((k, [n, h]) for k, h in json.loads(hf.read_text()).items())
        for f in sorted(root.rglob("*")):
            if f.is_file():
                files["..\\" + f.name.lower()] = ["skse", sha256(f)]
        (STACK / installed_name(profile)).write_text(json.dumps({"rows": record, "plugins": plugins, "files": files}, indent=0))
        print(f"profile {profile}: {len(names) - 1} mods, {len(plugins)} plugins, {len(files)} files")
    return restaged - {"pandora-output"}


ASSETS = pathlib.Path(os.environ.get("ARGONIA_NW_ASSETS", HOME / "games" / "skyrimse" / "newworld-assets"))


def retire_asset_copy(data, assets):
    """The hand-laid copy of a staged row (newworld-assets/<row>, the stopgap a proper stage replaces) loses every
    file the staged row holds byte for byte: each reader (the places' resolver, extractor and build, navmesh, the
    grass census) looks in the staged row first, so what stays there is only what the hand lay alone had (an
    asset-only row's plugin, which the stage removes). Empty folders go, the row's folder too. Returns bytes freed."""
    import filecmp
    freed = 0
    if not assets.is_dir():
        return 0
    for a in list(assets.rglob("*")):
        f = data / a.relative_to(assets)
        if not (a.is_file() and not a.is_symlink() and f.is_file()):
            continue
        sa, sf = a.stat(), f.stat()
        same = sa.st_ino == sf.st_ino
        if not same and (sa.st_size != sf.st_size or not filecmp.cmp(f, a, shallow=False)):
            continue
        a.unlink()
        freed += sa.st_size if sa.st_nlink == 1 and not same else 0
    for d in sorted((x for x in assets.rglob("*") if x.is_dir()), key=lambda x: -len(x.parts)) + [assets]:
        if not any(d.iterdir()):
            d.rmdir()
    return freed


def stack_dirs(a):
    """The stage's home: --into DIR (a scratch dry run) or ~/.argonia/stack."""
    into = getattr(a, "into", None)
    return (pathlib.Path(into), pathlib.Path(into) / "MO2") if into else (STACK, MO2)


# ---- the machine --------------------------------------------------------------------------------------------------

def run(*args, check=True, capture=False):
    r = subprocess.run([RUN, *args], text=True, capture_output=capture, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"run.sh {args[0]} failed ({' '.join(args[1:])[:160]}): {(r.stderr or '')[-400:]} {(r.stdout or '')[-400:]}")
    return r.stdout if capture else ""


def stream(*args):
    """run.sh with its output printed line by line as it comes (a long machine job stays visible); returns it."""
    r = subprocess.Popen([RUN, *args], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         encoding="utf-8", errors="replace")
    lines = []
    for line in r.stdout:
        print(line, end="", flush=True)
        lines.append(line)
    r.wait()
    return "".join(lines)


PART = 1 << 30  # a mod's tar goes over in 1 GB parts, one on the build VM's disk at a time (BM&V is 21 GB)


def wide_names(src):
    """Files under `src` whose path is not plain ASCII, relative and '/'-separated. Windows tar converts each name
    through the ANSI code page (1252) and skips one it cannot convert with "empty or unreadable filename" (game-10's
    A restore: Rim Parry's and Modern Stagger Lock's `- 副本` copies and OAR's `RP弹反开启时间.xlsm`, 20 files
    missing from Data); these go in a zip instead, whose UTF-8 names .NET reads exactly."""
    return sorted(str(f.relative_to(src)).replace(os.sep, "/") for f in src.rglob("*")
                  if f.is_file() and not str(f.relative_to(src)).isascii())


def part_markers(done_dir, machine_sizes):
    """Parts a killed push already put on the machine: {part name: size} markers in `done_dir` that the machine still
    holds at that size stay; any other marker goes (the part is sent again)."""
    kept = {}
    for f in done_dir.glob("*") if done_dir.exists() else []:
        try:
            size = int(f.read_text())
        except ValueError:
            size = -1
        if machine_sizes.get(f.name) == size:
            kept[f.name] = size
        else:
            f.unlink()
    return kept


def machine_part_sizes(n):
    """{part name: bytes} of <n>.tar.NNN already in the machine's push dir (empty when none or the call fails)."""
    out = run("ps", rf"Get-ChildItem -LiteralPath C:\argonia\MO2\push -Filter '{n}.tar.*' -EA SilentlyContinue | "
                    r"% { $_.Name + ' ' + $_.Length }", check=False, capture=True) or ""
    sizes = {}
    for ln in out.splitlines():
        parts = ln.split()
        if len(parts) == 2 and parts[1].isdigit():
            sizes[parts[0]] = int(parts[1])
    return sizes


def send_tar(src, out, n, digest=""):
    """tar `src` as C:/argonia/MO2/push/<n>.tar.NNN parts, never the whole tar on the build VM's disk; the files
    with non-ASCII paths (wide_names) go as C:/argonia/MO2/push/<n>.wide.zip. Returns that zip's file count."""
    # three tries: one scp of a 1 GB part dropped with exit 255 while the machine was busy (2026-10-29)
    # resume (0037): a part put and size-checked on the machine leaves a marker under parts/<n>-<digest>/; a rerun after
    # a kill cuts the same parts again (the tar of an unchanged folder is the same bytes) and sends only the unmarked
    done_dir = out / "parts" / f"{n}-{digest[:16]}"
    for old in (out / "parts").glob(f"{n}-*") if (out / "parts").exists() else []:
        if old != done_dir:
            shutil.rmtree(old, ignore_errors=True)  # another content: its parts are not ours
    done_dir.mkdir(parents=True, exist_ok=True)
    have = machine_part_sizes(n)
    kept = part_markers(done_dir, have)
    stale = [k for k in have if k not in kept]  # a part cut mid-put, or another content's: the join would take it
    if stale:
        run("ps", "; ".join(rf"Remove-Item -LiteralPath 'C:\argonia\MO2\push\{k}' -EA SilentlyContinue" for k in stale))
    put = (f"B=$(basename \"$FILE\"); if [ ! -e \"{done_dir}/$B\" ]; then "
           f"for i in 1 2 3; do {RUN} put \"$FILE\" C:/argonia/MO2/push/ >/dev/null && break; [ $i = 3 ] && exit 1; "
           f"done && stat -c %s \"$FILE\" > \"{done_dir}/$B\"; fi && rm \"$FILE\"")
    wide = set(wide_names(src))
    names = sorted(str(f.relative_to(src)).replace(os.sep, "/") for f in src.rglob("*") if f.is_file())
    listing = "".join(f"./{x}\0" for x in names if x not in wide)
    # pax: names go as UTF-8 in pax headers; in GNU format Windows tar reads the raw bytes as cp437 and lays
    # `°` as `┬░` (2026-10-29: 64 files of BM&V, Rim Parry and Modern Stagger Lock)
    tar = subprocess.Popen(["tar", "--format=pax", "--null", "--no-recursion", "-cf", "-", "-C", str(src), "-T", "-"],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    split = subprocess.Popen(["split", "-b", str(PART), "-d", "-a", "3", f"--filter=cat > \"$FILE\" && {put}", "-",
                              str(out / f"{n}.tar.")], stdin=tar.stdout)
    tar.stdout.close()
    tar.stdin.write(listing.encode("utf-8", "surrogateescape"))
    tar.stdin.close()
    if tar.wait() or split.wait():
        raise SystemExit(f"tar of {src} failed")
    if wide:
        z = out / f"{n}.wide.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:  # non-ASCII names carry the UTF-8 flag (bit 11)
            for x in sorted(wide):
                zf.write(src / x, x)
        run("put", str(z), f"C:/argonia/MO2/push/{n}.wide.zip")
        z.unlink()
    return len(wide)


def unpack_script(n):
    """PowerShell that lays the pushed <n>: the parts joined, tar unpacked (its exit code checked: a skipped entry
    is a failed push), then <n>.wide.zip unpacked by .NET, which honours the zip's UTF-8 names."""
    d, push = rf"C:\argonia\MO2\mods\{n}", r"C:\argonia\MO2\push"
    return (rf"Remove-Item -Recurse -Force -LiteralPath '{d}' -EA SilentlyContinue; "
            rf"New-Item -ItemType Directory -Force '{d}' | Out-Null; "
            + join_parts(n) +
            rf"tar -xf '{push}\{n}.tar' -C '{d}'; if ($LASTEXITCODE) {{ 'UNPACK FAILED: {n} (tar)'; exit 1 }}; "
            rf"Remove-Item '{push}\{n}.tar'; "
            rf"if (Test-Path -LiteralPath '{push}\{n}.wide.zip') {{ Add-Type -AssemblyName System.IO.Compression.FileSystem; "
            rf"[IO.Compression.ZipFile]::ExtractToDirectory('{push}\{n}.wide.zip', '{d}'); "
            rf"Remove-Item -LiteralPath '{push}\{n}.wide.zip' }}")


def join_parts(n):
    """PowerShell that joins <n>.tar.NNN (in name order) into <n>.tar and removes the parts."""
    p = rf"C:\argonia\MO2\push\{n}.tar"
    return (rf"$o = [IO.File]::Create('{p}'); Get-ChildItem -LiteralPath C:\argonia\MO2\push -Filter '{n}.tar.*' | "
            rf"? {{ $_.Name -ne '{n}.tar' }} | Sort-Object Name | % {{ $i = [IO.File]::OpenRead($_.FullName); $i.CopyTo($o); $i.Close(); "
            rf"Remove-Item -LiteralPath $_.FullName }}; $o.Close(); ")


def restamp(folder, now=None):
    """Every file of a freshly staged row gets the stage's time: stack.ps1 on leaves a Data file alone when its length
    and write time match the mod's, and an archive that stores fixed times (our music pack's are 1970) would otherwise
    keep a changed file of the same length out of Data."""
    t = time.time() if now is None else now
    for f in folder.rglob("*"):
        if f.is_file():
            os.utime(f, (t, t))


def row_files(folder):
    """{data path (lower case, '\\\\'): sha256} of every file a staged row holds: its file record."""
    return {str(f.relative_to(folder)).replace("/", "\\").lower(): sha256(f)
            for f in sorted(folder.rglob("*")) if f.is_file()}


def files_digest(own):
    return hashlib.sha256("".join(sorted(f"{k}{h}" for k, h in own.items())).encode()).hexdigest()


def cmd_proven_pushed(a):
    """Rows whose file record is missing (a restage removed it) but whose laid files hash to what push/sent.json
    says the play machine holds: the record is written again, so the row is pushed by proof and the cut takes it."""
    out = per_machine(STACK / "push")
    sent = json.loads((out / "sent.json").read_text()) if (out / "sent.json").exists() else {}
    keys, mods = STACK / "staged", MO2 / "mods"
    proven, differ = [], []
    for n, d in sorted(sent.items()):
        hf = keys / f"{n}.files.json"
        if hf.exists() or not (mods / n).is_dir() or not (keys / f"{n}.json").exists():
            continue
        own = row_files(mods / n)
        if files_digest(own) == d:
            hf.write_text(json.dumps(own, indent=0))
            proven.append(n)
        else:
            differ.append(n)
    print(f"proven pushed: {len(proven)}: {', '.join(proven)}")
    print(f"differ from what was pushed (push them): {len(differ)}: {', '.join(differ)}")


def row_digest(keys, n):
    """A mod folder's push digest: every file the row itself laid (staged/<row>.files.json, written by stage), so a
    file another row overrides in a profile record still counts toward its own row (a newworld row's override at a
    play row's path must not hide an edit to the play row's copy)."""
    hf = keys / f"{n}.files.json"
    own = json.loads(hf.read_text()) if hf.exists() else {}
    return hashlib.sha256("".join(sorted(f"{k}{h}" for k, h in own.items())).encode()).hexdigest()


def push_dirs(out):
    """The stack's tools and root folders, each sent when the machine's own note says it holds another (they hold 243 MB
    and went whole with every push, one with no mod to send too: 2026-12-23). The note stands beside the folder, not in
    it, and counts only while the folder does."""
    note = lambda d: rf"C:\argonia\MO2\push\{d}.sent"
    held = run("ps", "; ".join(rf"'{d} ' + $(if (Test-Path C:\argonia\MO2\{d}) {{ Get-Content '{note(d)}' -EA SilentlyContinue }})"
                               for d in ("tools", "root")), check=False, capture=True) or ""
    held = dict(x.split() for x in held.splitlines() if len(x.split()) == 2)
    for d in ("tools", "root"):
        key = files_digest(row_files(MO2 / d))
        if held.get(d) == key:
            print(f"{d}: unchanged")
            continue
        tar = out / f"{d}.tar"
        subprocess.run(["tar", "-cf", str(tar), "-C", str(MO2 / d), "."], check=True)
        run("ps", rf"Remove-Item -Force '{note(d)}' -EA SilentlyContinue")
        run("put", str(tar), f"C:/argonia/MO2/push/{d}.tar")
        run("ps", rf"Remove-Item -Recurse -Force C:\argonia\MO2\{d} -EA SilentlyContinue; New-Item -ItemType Directory"
                  rf" C:\argonia\MO2\{d} | Out-Null; tar -xf C:\argonia\MO2\push\{d}.tar -C C:\argonia\MO2\{d};"
                  rf" if ($LASTEXITCODE) {{ exit 1 }}; Set-Content '{note(d)}' '{key}'")
        tar.unlink()
        print(f"{d}: sent")


def cmd_push(a):
    """Tar each changed mod folder, copy it over and unpack it into C:\\argonia\\MO2\\mods\\<id>."""
    # the staged stack's static start check (tools/stack_check.py --gate): every SKSE DLL judged for the pinned
    # runtime, every master present and earlier, the Address Library file and SKSE's runtime DLL laid (#117); our own
    # plugins, laid from C:\argonia\ours, are proven by the start proof (stack.py menu)
    gate = subprocess.run([sys.executable, "-I", str(HERE.parent.parent / "tools" / "stack_check.py"), "--gate",
                           "--profile", NEWWORLD, "--stack", str(MO2), "--argonia", ""], capture_output=True, text=True)
    print(gate.stdout.strip())
    if gate.returncode:
        raise SystemExit("push refused: the staged stack cannot start on the pinned runtime (above)")
    out = per_machine(STACK / "push")
    out.mkdir(exist_ok=True)
    sent = json.loads((out / "sent.json").read_text()) if (out / "sent.json").exists() else {}
    names = [d.name for d in sorted((MO2 / "mods").iterdir())]
    digest = {n: row_digest(STACK / "staged", n) for n in names}
    todo = [n for n in names if sent.get(n) != digest[n] and n != "pandora-output"]
    only = getattr(a, "only", None)
    if only:  # these rows alone: every other mod, and its record on the machine, stays as the machine has it
        todo = [n for n in todo if n in only]
    print(f"push: {len(todo)} mods to send: {', '.join(todo)}", flush=True)
    run("ps", r"New-Item -ItemType Directory -Force C:\argonia\MO2\mods, C:\argonia\MO2\push, C:\argonia\MO2\tools,"
              rf" C:\argonia\MO2\profiles\{PROFILE}, C:\argonia\MO2\profiles\{NEWWORLD}, C:\argonia\MO2\root | Out-Null")
    batch = [todo[i:i + 12] for i in range(0, len(todo), 12)]
    for group in batch:
        for n in group:
            print(f"sending {n}", flush=True)
            send_tar(MO2 / "mods" / n, out, n, digest[n])
        script = "; ".join(unpack_script(n) for n in group)
        out_ps = run("ps", script + "; 'UNPACKED'", check=False, capture=True)  # absent after any failure
        if "UNPACKED" not in out_ps.splitlines()[-1:]:
            raise SystemExit("push: unpack failed: " + out_ps.strip()[-600:])
        for n in group:
            sent[n] = digest[n]
            shutil.rmtree(out / "parts" / f"{n}-{digest[n][:16]}", ignore_errors=True)
        (out / "sent.json").write_text(json.dumps(sent))
        print("pushed", ", ".join(group))
    if not only:  # --only: the machine's tools and root stand
        push_dirs(out)
    for profile in (PROFILE, NEWWORLD):
        if only and not (set(read_profile_mods(profile)) - set(read_profile_mods(PROFILE))) & set(only):
            continue  # --only: a profile none of the pushed rows belong to alone stays as on the machine
        run("put", str(MO2 / "profiles" / profile) + "/.", f"C:/argonia/MO2/profiles/{profile}/")
    stale = [] if only else [n for n in sent if n not in names]
    if stale:  # rows no longer in the profile (a set swapped out)
        run("ps", "; ".join(rf"Remove-Item -Recurse -Force -LiteralPath 'C:\argonia\MO2\mods\{n}' -EA SilentlyContinue"
                            for n in stale))
        for n in stale:
            sent.pop(n)
        (out / "sent.json").write_text(json.dumps(sent))
    for profile in (PROFILE, NEWWORLD):
        src = STACK / installed_name(profile)
        if only:  # the machine's record, with only the pushed rows' files taken from here (later rows win)
            with tempfile.TemporaryDirectory() as t:
                run("get", f"C:/argonia/MO2/{installed_name(profile)}", f"{t}/m.json")  # this profile's own record
                rec = json.loads(pathlib.Path(f"{t}/m.json").read_text(encoding="utf-8-sig"))
            local = json.loads(src.read_text())
            prof_mods = set(read_profile_mods(profile))
            if profile == PROFILE and not (prof_mods & set(only)):
                continue  # nothing of this profile was pushed: its record on the machine stands
            rec["files"].update((k, v) for k, v in local["files"].items() if v[0] in only)
            rec["plugins"] = local["plugins"]
            src = out / installed_name(profile)
            src.write_text(json.dumps(rec, indent=0))
        run("put", str(src), f"C:/argonia/MO2/{installed_name(profile)}")
    # a portable MO2 instance description, so houseCARL (which reads MO2 instances) sees this profile
    ini = out / "ModOrganizer.ini"
    ini.write_text("[General]\r\ngameName=Skyrim Special Edition\r\ngamePath=@ByteArray(C:\\\\Program Files (x86)"
                   "\\\\Steam\\\\steamapps\\\\common\\\\Skyrim Special Edition)\r\n"
                   f"selected_profile=@ByteArray({PROFILE})\r\n[Settings]\r\n")
    run("put", str(ini), "C:/argonia/MO2/ModOrganizer.ini")
    (out / "portable.txt").write_text("")
    run("put", str(out / "portable.txt"), "C:/argonia/MO2/portable.txt")
    for f in ("stack.ps1", "splash.ps1", "display.ps1", "sunshine-apps.json", "make-cards.ps1", "saves-sync.ps1"):
        run("put", str(HERE / f), f"C:/argonia/infra/{f}")
    if todo:  # what changed is laid into Data at once when the profile is on
        run("ps", r"if (Test-Path C:\argonia\stack-state\mode-on) { & C:\argonia\infra\stack.ps1 on | Out-Null }")
    print(f"pushed {len(todo)} changed of {len(names)} mods")


def read_profile_mods(profile):
    return [x[1:].strip() for x in (MO2 / "profiles" / profile / "modlist.txt").read_text().splitlines() if x.startswith("+")]


def save_location(head):
    """The player's location named by a Skyrim SE save's header (.ess): magic, header size, version, save number,
    player name, level, then the location, each string a uint16 length and its bytes."""
    if not head.startswith(b"TESV_SAVEGAME"):
        raise ValueError("not a Skyrim save")
    o = 13 + 4 + 4 + 4
    n = struct.unpack_from("<H", head, o)[0]; o += 2 + n + 4   # player name, then level
    n = struct.unpack_from("<H", head, o)[0]
    return head[o + 2:o + 2 + n].decode("cp1252", "replace")


def cell_label(cell):
    """The place's name the travel menu gives a cell (newworld/sources/travel/menu.json), or None."""
    p = HERE.parent.parent / "newworld/sources/travel/menu.json"
    if not p.exists():
        return None
    found = re.search(r'"label":\s*"([^"]*)",\s*"cell":\s*"' + re.escape(cell) + '"', p.read_text())
    return found.group(1) if found else None


# our worldspaces' names (the FULL the save names when the player's cell gives no place): the proof's bar is that the
# player stands in our world, by its name or one of our places'
OUR_WORLDS = ("Argonia", "Aphon Isle", "Skeith Isle")


def our_places():
    """Every place name the travel menu lists (newworld/sources/travel/menu.json)."""
    p = HERE.parent.parent / "newworld/sources/travel/menu.json"
    return re.findall(r'"label":\s*"([^"]*)"', p.read_text()) if p.exists() else []


def start_proof_verdict(out, cell, label):
    """The start proof's rule: the game stood 90 s after the coc with no popup or crash, and a console save made then
    (refused by the game at the main menu) names a location that is the cell's place. Returns (passed, reason)."""
    if not re.search(r"^STANDING: ", out, re.M):
        return False, f"the game did not stand 90 s after coc {cell} (a popup, a crash or the game gone)"
    m = re.search(r"^SAVE HEADER (\S+)", out, re.M)
    if not m:
        n = re.search(r"^PAPYRUS LOG: (\d+) lines", out, re.M)
        if n and int(n.group(1)) > 20:  # scripts ran, which they never do at the main menu
            return False, (f"save refused in the world: no save after coc {cell}, yet the Papyrus log holds "
                           f"{n.group(1)} lines, so scripts ran in a world")
        return False, f"main menu reached, world not entered: coc {cell} took no effect (no save could be made)"
    try:
        where = save_location(base64.b64decode(m.group(1)))
    except (ValueError, struct.error) as e:
        return False, f"the proof's save could not be read: {e}"
    if not where.strip():
        return False, f"main menu reached, world not entered: the save after coc {cell} names no location"
    if label and label.lower() in where.lower():
        return True, f"IN-WORLD OK: coc {cell}, the save names the place '{where}'"
    if where.strip().lower() in {w.lower() for w in OUR_WORLDS} | {p.lower() for p in our_places()}:
        return True, f"IN-WORLD OK: coc {cell}, the save names our {'world' if where.strip() in OUR_WORLDS else 'place'} '{where}', not '{label}'"
    return False, f"world entered but not ours at {cell}: the save names '{where}', neither '{label}' nor our world or a place of ours"


def parse_faults(out):
    """pscheck.ps1's lines that stop a start: a parser error ("PARSE <file>:<line> <message>"). Its other kinds are
    advice and are printed, never blocking. A run that printed no "pscheck: N faults" line did not check at all."""
    if not re.search(r"^pscheck: \d+ faults", out, re.M):
        return ["pscheck did not run: " + (out.strip().splitlines() or ["no output"])[-1][:300]]
    return [l.strip() for l in out.splitlines() if l.startswith("PARSE ")]


def check_laid_scripts(names):
    """Parse each named script as laid in C:\\argonia\\infra on the machine (pscheck.ps1, sent first), without running
    it; refuses by file and line before any game start."""
    run("put", str(HERE / "pscheck.ps1"), "C:/argonia/infra/pscheck.ps1")
    files = ",".join(rf"C:\argonia\infra\{n}" for n in names)
    out = run("ps", rf"powershell -NoProfile -ExecutionPolicy Bypass -File C:\argonia\infra\pscheck.ps1 -Files {files}",
              check=False, capture=True)
    bad = parse_faults(out)
    if bad:
        raise SystemExit("LAID SCRIPT FAULT (nothing started):\n" + "\n".join(bad))
    print(f"laid scripts parse: {len(names)} files, 0 parse errors")


def cmd_pscheck(a):
    check_laid_scripts(a.files)


def check_start_output(out):
    """Fail at once on what stack.ps1 menu says of a start that never began: empty output or its START FAILED line."""
    if not out.strip():
        raise SystemExit("START FAILED: the start script wrote nothing back (desktop session not running?)")
    failed = [l for l in out.splitlines() if l.startswith("START FAILED:")]
    if failed:
        raise SystemExit(failed[0] + "\n" + out)


SHADER_DIRECTIVE = re.compile(r"^\s*#\s*(ifdef|ifndef|if|elif|else|endif|define|include)\b\s*(.*?)\s*$")


def shader_includes(text):
    """A shader source's includes: (line number, the file named, the condition it stands under or ""). The file's own
    include guard is no condition."""
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    lines = [(n, SHADER_DIRECTIVE.match(re.sub(r"//.*", "", ln))) for n, ln in enumerate(text.splitlines(), 1)]
    lines = [(n, m.group(1), m.group(2)) for n, m in lines if m]
    under, out = [], []
    for i, (n, word, rest) in enumerate(lines):
        if word in ("if", "ifdef", "ifndef"):
            nxt = lines[i + 1] if i + 1 < len(lines) else (0, "", "")
            guard = word == "ifndef" and nxt[1] == "define" and nxt[2].split()[:1] == rest.split()[:1]
            under.append("" if guard else f"#{word} {rest}")
        elif word in ("elif", "else") and under:
            under[-1] = f"#{word} {rest} (of {under[-1]})".replace("  ", " ")
        elif word == "endif" and under:
            under.pop()
        elif word == "include" and re.match(r'["<]([^">]+)[">]', rest):
            out.append((n, re.match(r'["<]([^">]+)[">]', rest).group(1), " and ".join(u for u in under if u)))
    return out


def shader_gaps(files, read):
    """The includes no laid file answers. `files`: a profile's record (laid path -> [row, hash]); `read(row, path)`: a
    laid file's text, or None. Community Shaders compiles from Data\\Shaders: a name is looked for there and beside the
    file that includes it. Returns (always, maybe): an include under no condition fails its shader at every compile;
    one under a condition fails only where the condition holds, and is said, never a fault."""
    laid = {k.replace("/", "\\").lower(): v[0] for k, v in files.items()}
    always, maybe = [], []
    for k, row in sorted(laid.items()):
        if not (k.startswith("shaders\\") and k.endswith((".hlsl", ".hlsli"))):
            continue
        for n, name, cond in shader_includes(read(row, k) or ""):
            rel = name.replace("/", "\\").lower()
            if any(ntpath.normpath(f"{d}\\{rel}") in laid for d in ("shaders", k.rsplit("\\", 1)[0])):
                continue
            line = f"{row}: {k} line {n} includes '{name}', which no laid mod holds"
            maybe.append(f"{line} (only under {cond})") if cond else always.append(line)
    return always, maybe


def cmd_includes(a):
    """Every shader include of the staged mods answered by a staged file, before anything reaches the play machine."""
    bad = []
    for profile in (PROFILE, NEWWORLD):
        files, where = {}, {}
        rec = STACK / installed_name(profile)
        if not rec.exists():
            raise SystemExit(f"includes: nothing staged at {rec}")
        files.update(json.loads(rec.read_text())["files"])
        where.update((v[0], MO2 / "mods") for v in files.values())
        # a scratch stage's rows (stage --into DIR --only ID), each in the profiles it is laid in
        rows = {m["id"] for m in profile_rows(manifest()["mods"], profile)}
        for mods in (pathlib.Path(x) / "MO2" / "mods" for x in a.with_ or ()):
            for d in (d for d in mods.iterdir() if d.name in rows):
                files.update((k, [d.name, h]) for k, h in row_files(d).items())
                where[d.name] = mods

        def read(row, rel):
            p = ci(where[row] / row, rel) if row in where and (where[row] / row).is_dir() else None
            return p.read_text(errors="replace") if p else None
        always, maybe = shader_gaps(files, read)
        print(f"{profile}: {len(always)} shader includes missing, {len(maybe)} more under a condition")
        print("".join(f"  {x}\n" for x in always + (maybe if a.all else [])), end="")
        bad += always
    if bad:
        raise SystemExit("SHADER INCLUDE MISSING: the shader fails to compile at every frame that asks for it. Add the "
                         "mod that ships the file as a row of its own (world-build, changes.md, A shader mod):\n"
                         + "\n".join(dict.fromkeys(bad)))


def shader_faults(out):
    """What stack.ps1 menu read in Community Shaders' own log of this start: each different failing line, with how often
    it stands. A start with Community Shaders laid and no log of it is a fault: nothing was read."""
    return [ln.strip() for ln in out.splitlines() if ln.startswith(("SHADER FAIL: ", "SHADER LOG: none"))]


def cmd_menu(a):
    check_laid_scripts(["stack.ps1"])
    """The start proof: the owner's card command in the desktop session (stack.ps1 menu), standing, never walking (walks
    are the owner's, #117); it passes on SKSE's
    data-loaded message with the game running, no DLL refused, no popup window and no new crash log."""
    os.environ.setdefault("DESKTOP_WAIT", "600")
    keep = "$env:ARGONIA_KEEP = '1'; " if os.environ.get("ARGONIA_KEEP") else ""  # leave the game running after
    world = f" -World {a.world}" if getattr(a, "world", None) else ""
    world += f" -Coc {a.coc}" if getattr(a, "coc", None) else ""
    world += " -Hand" if getattr(a, "hand", False) else ""  # the agents' hand plugin laid too (walk_ready.sh)
    world += " -Proof" if getattr(a, "proof", False) else ""  # and the proving ground's stations (walk_ready.sh --proof)
    out = run("desktop", keep + r"& C:\argonia\infra\stack.ps1 menu" + world, capture=True)
    print(out)
    check_start_output(out)
    popups = [l for l in out.splitlines() if l.startswith("POPUP: ")]
    if popups:
        raise SystemExit("START FAILED: a window other than the game's is open:\n" + "\n".join(popups))
    if "MAIN-MENU OK" not in out:
        raise SystemExit("START FAILED: main menu not reached")
    if getattr(a, "coc", None):
        ok, why = start_proof_verdict(out, a.coc, cell_label(a.coc))
        print(why)
        if not ok:
            raise SystemExit("START FAILED: " + why)
    loaded = [l for l in out.splitlines() if "loaded correctly" in l]
    # SKSE logs one "plugin <name>.dll (...)" line per DLL it finds; msdia140.dll (Crash Logger's helper) is no plugin
    failed = [l for l in out.splitlines() if re.match(r"plugin \S.*\.dll \(", l, re.I) and "loaded correctly" not in l
              and "no version data" not in l]
    print(f"{len(loaded)} DLLs loaded, {len(failed)} not")
    if failed:
        raise SystemExit("DLLs failed:\n" + "\n".join(failed))
    shaders = shader_faults(out)
    if shaders:
        raise SystemExit("START FAILED: shaders do not compile (Community Shaders tries again every frame, on the main "
                         "thread; a file it could not open: stack.py includes):\n" + "\n".join(shaders))
    if getattr(a, "coc", None) and os.environ.get("ARGONIA_KEEP"):
        print("PAPYRUS NOT READ: the game is kept running (ARGONIA_KEEP), and its log is written only when it quits")
    elif getattr(a, "coc", None):
        # every script of a laid mod binds: the Papyrus log's missing and unbound scripts, bar stack_check's allow-list
        sys.path.insert(0, str(HERE.parent.parent / "tools"))
        import stack_check
        if "game quit by qqq" not in out:
            raise SystemExit("START FAILED: the game did not quit by the console, so its Papyrus log was not written")
        if "PAPYRUS LOG: none" in out or "PAPYRUS LOG: " not in out:
            raise SystemExit("START FAILED: no Papyrus log was written (Skyrim.ini [Papyrus] bEnableLogging=1)")
        n = re.search(r"PAPYRUS LOG: (\d+) lines", out)
        if not n or int(n.group(1)) <= 20:
            # the game often writes no more than the header before it quits (2 of 3 runs, 2026-12-01): said, not failed,
            # until the log is written out every time; the script check in stack_check --gate still holds the class
            print("PAPYRUS NOT READ: the log holds only its header, so this start's scripts were not checked")
        bad = stack_check.papyrus_faults([l[len("PAPYRUS: "):] for l in out.splitlines() if l.startswith("PAPYRUS: ")])
        print(f"Papyrus: {len(bad)} scripts missing or unbound beyond the allow-list")
        if bad:
            raise SystemExit("START FAILED: scripts missing or unbound:\n" + "\n".join(bad))


def cmd_install(a):
    if not a.skip_fetch:
        cmd_fetch(argparse.Namespace(record=False, only=None))
    cmd_stage(a)
    # the game quits before the push: a running game holds its DLLs, so a mod the profile drops cannot be removed
    run("ps", r"Get-Process SkyrimSE,skse64_loader -EA SilentlyContinue | % { $_.Kill(); $_.WaitForExit(60000) | Out-Null }")
    cmd_push(a)
    print(run("ps", r"& C:\argonia\infra\stack.ps1 off", capture=True))  # bare Data first
    # Pandora runs over SSH with --auto_run --auto_close: no desktop session needed (a freshly booted machine has no
    # signed-in user, and the desktop job never started, 2026-11-06)
    print(run("ps", r"& C:\argonia\infra\stack.ps1 pandora", capture=True))
    cmd_animdata(a)
    # No main-menu launch here: agents never run the game (owner, 2026-11-05); the laid files are checked by reading.


LODS = "argonia-lodsettings"  # derived in cmd_stage, never a row
ALIASES = "argonia-texture-aliases"  # derived in cmd_stage from ALIAS_TABLE, never a row
RECOLOURS = "argonia-recolours"  # derived in cmd_stage by tools/newworld/world/recolour.py, never a row
ALIAS_TABLE = REPO / "mods" / "texture-aliases.json"


def lay_aliases(mods, out) -> bool:
    """mods/texture-aliases.json: {wanted data path: [mod, the mod's own data path]}: a mesh of that mod names a
    texture at a path the mod does not ship it at (BM&V's fern names textures\\plants\\groundplants1\\fern2.dds; the
    mod holds textures\\landscape\\plants\\fern2.dds). Each is copied from the staged mod to the wanted path, in a
    folder of its own (decision 0003: derived at stage time, never committed). Returns whether the folder changed."""
    table = json.loads(ALIAS_TABLE.read_text())["aliases"] if ALIAS_TABLE.exists() else {}
    want = {}
    for dst, (mod, src) in table.items():
        f = ci_file(mods / mod, src)
        if f is None:  # the source cut from its staged row after the alias was laid: the laid alias stands
            f = ci_file(out, dst)
        if f is None:
            raise SystemExit(f"texture alias {dst}: {mod} holds no {src}")
        want[dst.replace("\\", "/").lower()] = f
    have = {str(f.relative_to(out)).lower(): f for f in out.rglob("*") if f.is_file()} if out.exists() else {}
    changed = False
    for rel, f in have.items():
        if rel not in want:
            f.unlink()
            changed = True
    for rel, f in want.items():
        o = out / rel
        if not o.exists() or o.stat().st_size != f.stat().st_size or sha256(o) != sha256(f):
            o.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, o)
            changed = True
    if changed:
        print(f"  {ALIASES}: {len(want)} texture aliases laid")
    return changed


def ci_file(root, rel):
    """The file a data path names under a folder, matching each part's case as the game does."""
    p = root
    for part in rel.replace("\\", "/").split("/"):
        if not p.is_dir():
            return None
        hit = next((c for c in p.iterdir() if c.name.lower() == part.lower()), None)
        if hit is None:
            return None
        p = hit
    return p if p.is_file() else None
ANIMDATA = r"meshes\animationdatasinglefile.txt"


def cmd_animdata(a):
    """Pandora's animation data lacks the root motion of TK Dodge's clips (animdata.py): patched on the build VM
    and written over pandora-output's file and Data's (a copy may break the hard link), both then hashed."""
    import animdata
    mod = rf"C:\argonia\MO2\mods\pandora-output\{ANIMDATA}"
    data = rf"C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data\{ANIMDATA}"
    with tempfile.TemporaryDirectory() as t:
        src, out = pathlib.Path(t) / "in.txt", pathlib.Path(t) / "out.txt"
        run("get", mod.replace("\\", "/"), str(src))
        text, added = animdata.patch(open(src, newline="").read())
        print("\n".join(added) or "animdata: nothing missing")
        if not added:
            return
        open(out, "w", newline="").write(text)
        run("put", str(out), r"C:/argonia/animdata.tmp")
        got = run("ps", rf"Copy-Item C:\argonia\animdata.tmp '{mod}' -Force; "
                        rf"Copy-Item C:\argonia\animdata.tmp '{data}' -Force; "
                        rf"(Get-FileHash '{mod}').Hash + ' ' + (Get-FileHash '{data}').Hash", capture=True).split()
    want = hashlib.sha256(text.encode()).hexdigest().upper()
    if got != [want, want]:
        raise SystemExit(f"animdata: the machine's files hash {got}, not {want}")
    print(f"animdata: {len(added)} clips added, pandora-output and Data match")


def cmd_verify(a):
    doc, bad = manifest(), []
    for m in doc["mods"]:
        p = archive_path(m)
        if not p.exists():
            if cached_sha(p.name) != m.get("sha256"):
                bad.append(f"{m['id']}: archive neither here nor in the cache with the manifest's sha256")
        elif m.get("sha256") and m["sha256"] != sha256(p):  # a row with no recorded sha256 (by design) has nothing to compare
            bad.append(f"{m['id']}: archive sha256 differs from the manifest")
    print(f"archives: {len(doc['mods']) - len(bad)} of {len(doc['mods'])} match")
    run("put", str(HERE / "stack.ps1"), "C:/argonia/infra/stack.ps1")
    out = stream("ps", r"& C:\argonia\infra\stack.ps1 verify" + (" -Full" if getattr(a, "full", False) else ""))
    if "VERIFY OK" not in out:
        bad.append("installed files differ (above)")
    if bad:
        raise SystemExit("\n".join(bad))


def cmd_prune(a):
    """After the machine's verify passes: each staged mod cut to its plugins (the machine holds the mod,
    installed.json its hashes)."""
    out = run("ps", r"& C:\argonia\infra\stack.ps1 on | Out-Null; & C:\argonia\infra\stack.ps1 verify", capture=True)
    print(out.strip()[-600:])
    if "VERIFY OK" not in out:
        raise SystemExit("the machine does not match installed.json: nothing pruned")
    freed = 0
    for mod in sorted((MO2 / "mods").iterdir()):
        for f in sorted(mod.rglob("*"), key=lambda x: -len(x.parts)):
            if f.is_file() and not (f.parent == mod and f.suffix.lower() in PLUGIN_EXT):
                freed += f.stat().st_size
                f.unlink()
            elif f.is_dir() and not any(f.iterdir()):
                f.rmdir()
        kf = STACK / "staged" / f"{mod.name}.json"
        if kf.exists():
            kf.write_text(json.dumps({**json.loads(kf.read_text()), "pruned": True}))
    print(f"pruned {freed >> 20} MB of staged files")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--machine", help="game machine (default $ARGONIA_PLAY, else argonia-play)")
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--record", action="store_true")
    f.add_argument("--only", nargs="*")
    f.add_argument("--owed", action="store_true", help="only the rows a stage would unpack (an update of the play machine)")
    sub.add_parser("packs-present", help="every built pack the update copies is here or cached by its recorded hash")
    rb = sub.add_parser("record-built", help="record a lane's own skse pack (the sha256 skse_build.sh pack printed)")
    rb.add_argument("id")
    rb.add_argument("sha")
    for name in ("stage", "install", "plan"):
        s = sub.add_parser(name)
        s.add_argument("--dev", action="store_true", help="lay the dev rows too (houseCARL)")
        s.add_argument("--ready", action="store_true", help="this tree is the ready commit (the update's own tree)")
        s.set_defaults(into=None, group=None)
        if name == "install":
            s.add_argument("--skip-fetch", action="store_true")
        elif name == "stage":
            s.add_argument("--only", nargs="*", help="with --into: only these rows")
            s.add_argument("--into", help="stage into this dir instead of ~/.argonia/stack (a dry run)")
            s.add_argument("--group", help="with --into: only this group's rows")
            s.add_argument("--again", nargs="*", help="lay these rows whole again though their stage key is unchanged "
                           "(files gone from them: tooling/stack_record.py rows names which)")
            s.add_argument("--reserve-gb", type=int, help="free space every big write must leave, for this run "
                           "(default 10, never under 3): only when no rebuild or lane that writes is running")
    sub.add_parser("push").add_argument("--only", nargs="*", help="send these mods alone (the rest stay as on the machine)")
    sub.add_parser("menu").add_argument("--world", choices=("Argonia", "NewWorld"),
                                        help="the card to start (default: the profile laid last)")
    sub.choices["menu"].add_argument("--coc", help="then enter this cell from the main menu (a fresh character) and "
                                     "pass only if the game stands there with no popup or crash")
    sub.choices["menu"].add_argument("--hand", action="store_true", help="lay the agents' hand plugin too "
                                     "(ArgoniaHandState; tools/ingame/walk_ready.sh), never for the owner's start")
    sub.choices["menu"].add_argument("--proof", action="store_true", help="with --hand: lay the proving ground's "
                                     "stations plugin and the recorder too (proof_plugin.sh), never for the owner's start")
    sub.add_parser("includes", help="every file a staged shader includes is staged too").add_argument(
        "--with", dest="with_", nargs="*", metavar="DIR", help="with these scratch stages (stage --into DIR) laid over")
    sub.choices["includes"].add_argument("--all", action="store_true", help="print those under a condition too")
    for name in ("prune", "evict", "animdata", "proven-pushed"):
        sub.add_parser(name)
    sub.add_parser("pscheck").add_argument("files", nargs="+", help="scripts laid in C:\\argonia\\infra to parse there")
    sub.add_parser("list-key", help="the mod list's key: what reaches the play machine, its prose left out"
                   ).add_argument("file", nargs="?", default="mods/dependencies.json", help="the list, or - for stdin")
    sub.add_parser("verify").add_argument("--full", action="store_true", help="rehash every file (no cache)")
    a = p.parse_args()
    if a.machine:
        os.environ["ARGONIA_PLAY"] = a.machine  # run.sh reads it
    {"fetch": cmd_fetch, "stage": cmd_stage, "plan": cmd_plan, "push": cmd_push, "install": cmd_install, "menu": cmd_menu,
     "verify": cmd_verify, "prune": cmd_prune, "evict": cmd_evict, "animdata": cmd_animdata,
     "proven-pushed": cmd_proven_pushed, "pscheck": cmd_pscheck, "record-built": cmd_record_built, "packs-present": cmd_packs_present,
     "list-key": cmd_list_key, "includes": cmd_includes}[a.cmd](a)


if __name__ == "__main__":
    main()
