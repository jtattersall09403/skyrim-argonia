"""The studio server (docs/design/place-studio.md, Studio API): aiohttp on localhost, reached only through the
Cloudflare tunnel behind Access. Serves the API, the bundles and the front end (web/), compressed (brotli or
gzip, cached on disk), with ETags and range requests."""
from __future__ import annotations

import asyncio
import gzip
import hashlib
import json
import math
import mimetypes
import os
import time
import platform
import re
import subprocess
from pathlib import Path

import warnings

from aiohttp import web

from tools.places import navexport, needs, notes, quest_spots
from tools.places.studio import awake, frames, held, links, map_api, offline, served, walk_api
from tools.places.studio.saves import AUTOSAVE, PLACE_ID, SAVE_ID, Conflict, Saves

ROOT = Path(__file__).resolve().parents[3]
WEB = Path(__file__).resolve().parent / "web"
NO_COMPRESS = {".webp", ".png", ".jpg", ".jpeg", ".gz", ".br", ".zip", ".woff2", ".mp4", ".mp3"}
RUN_ID = re.compile(r"^[a-z0-9][a-z0-9._@-]{0,127}$")   # @: a variant draft
warnings.filterwarnings("ignore", category=web.NotAppKeyWarning)
NOTE_BYTES = 512 * 1024   # a note: 4,000 characters of words and up to 200 things
BUCKET = os.environ.get("STUDIO_BUCKET", "s3://argonia-private-050977237313/places/autosave")


class Config:
    def __init__(self) -> None:
        self.out = Path(os.environ.get("PLACES_OUT", ROOT / "out" / "places"))
        self.places = Path(os.environ.get("PLACES_DIR", ROOT / "newworld" / "places"))
        self.web = Path(os.environ.get("STUDIO_WEB", WEB))
        self.commit = os.environ.get("STUDIO_COMMIT", "1") == "1"
        self.level = self.commit and os.environ.get("STUDIO_LEVEL", "1") == "1"   # keep the served tree level (served.py)
        self.bucket = os.environ.get("STUDIO_BUCKET_SYNC", "1") == "1"
        self.awake = os.environ.get("STUDIO_AWAKE", "1") == "1"
        self.jobs = Path(os.environ.get("JOBS_DIR", Path.home() / ".argonia" / "jobs"))
        self.sources = Path(os.environ.get("NEWWORLD_SOURCES", ROOT / "newworld" / "sources"))
        self.quests = Path(os.environ.get("NEWWORLD_QUESTS", ROOT / "newworld" / "story" / "quests"))


def jerr(status: int, msg: str, **extra) -> web.Response:
    return web.json_response({"error": msg} | extra, status=status)


def jok(data, status: int = 200, **kw) -> web.Response:
    r = web.json_response(data, status=status, dumps=lambda o: json.dumps(o, ensure_ascii=False), **kw)
    r.headers["Cache-Control"] = "no-store"
    return r


async def body_capped(req: web.Request, limit: int) -> bytes:
    """The request's body, refused with 413 once it runs past limit (the app's own cap is sized for a save)."""
    buf = bytearray()
    async for chunk in req.content.iter_chunked(65536):
        buf += chunk
        if len(buf) > limit:
            raise web.HTTPRequestEntityTooLarge(max_size=limit, actual_size=len(buf))
    return bytes(buf)


async def json_capped(req: web.Request, limit: int):
    try:
        return json.loads(await body_capped(req, limit))
    except ValueError:
        raise web.HTTPBadRequest(reason="body is not JSON") from None


def inside(base: Path, rel: str) -> Path | None:
    p = (base / rel).resolve()
    return p if p.is_file() and p.is_relative_to(base.resolve()) else None


# ---- files: compression, ETag, range -------------------------------------------------------------------------

def _compress(src: Path, enc: str) -> bytes:
    data = src.read_bytes()
    if enc == "br":
        import brotli
        return brotli.compress(data, quality=5)
    return gzip.compress(data, 6)


async def send_file(req: web.Request, p: Path, cache: str = "no-cache") -> web.StreamResponse:
    """A file with its ETag; compressed when the client accepts it and no range is asked (a range is served from
    the plain file; STUDIO_COMPRESS=0, a look daemon's studio, whose one page is on this machine: always the plain
    file). Compressed afresh for each full send and never kept on disk: the browser keeps it by its ETag
    (a reload of an unchanged file is a 304), and a kept copy was read again for 12 of 38,794 copies written."""
    st = p.stat()
    ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    if p.suffix in (".jsonl", ".f32", ".glb"):
        ctype = {".jsonl": "application/x-ndjson", ".f32": "application/octet-stream",
                 ".glb": "model/gltf-binary"}[p.suffix]
    headers = {"Cache-Control": cache, "Content-Type": ctype, "Vary": "Accept-Encoding"}
    ae = req.headers.get("Accept-Encoding", "")
    enc = "br" if "br" in ae else "gzip" if "gzip" in ae else None
    if enc and os.environ.get("STUDIO_COMPRESS") != "0" and "Range" not in req.headers and st.st_size > 1024 and p.suffix.lower() not in NO_COMPRESS:
        key = hashlib.sha1(f"{p}|{st.st_size}|{st.st_mtime_ns}".encode()).hexdigest()
        # the ETag names the source file's state, so a reload of an unchanged bundle costs a 304, not megabytes
        etag = f'"{key[:20]}-{enc}"'
        if etag in req.headers.get("If-None-Match", ""):
            return web.Response(status=304, headers={"ETag": etag, "Cache-Control": cache, "Vary": "Accept-Encoding"})
        body = await asyncio.get_running_loop().run_in_executor(None, _compress, p, enc)
        headers["Content-Encoding"] = enc
        headers["ETag"] = etag
        return web.Response(body=body, headers=headers)
    return web.FileResponse(p, headers=headers)


# ---- places and bundles -------------------------------------------------------------------------------------

def place_titles() -> dict:
    p = ROOT / "newworld" / "story" / "data" / "db" / "place.jsonl"
    out = {}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r.get("name")
    return out


def bundle_stamp(cfg: Config, bundle_id: str) -> dict | None:
    bj = cfg.out / "bundles" / bundle_id / "bundle.json"
    if not bj.exists():
        return None
    return json.loads(bj.read_text(encoding="utf-8")).get("stamp")


def bundle_bytes(cfg: Config, bundle_id: str) -> int:
    """How much a bundle weighs on disk: the studio opens the lightest place first on a device with nothing remembered."""
    d = cfg.out / "bundles" / bundle_id
    return sum(f.stat().st_size for f in d.iterdir() if f.is_file()) if d.is_dir() else 0


async def fresh_draft(app: web.Application, pid: str) -> str | None:
    """Rebuild draft.<pid> when its key is stale (off the event loop; concurrent callers wait on one build).
    Returns an error message, or None."""
    from tools.places import draft_bundle, extract
    cfg: Config = app["cfg"]
    if not (cfg.places / pid / "spaces").exists():
        return None
    loop = asyncio.get_running_loop()
    async with app["draft_locks"].setdefault(pid, asyncio.Lock()):
        try:
            if cfg.level:      # the service's own tree: the ground as the world is now
                await loop.run_in_executor(None, extract.fresh, pid)
            await loop.run_in_executor(None, draft_bundle.build, pid, cfg.places, cfg.out / "bundles")
        except Exception as e:  # a half-written redraft: show the last good bundle and say why
            print(f"draft bundle {pid}: {e!r}", flush=True)
            return f"the draft bundle could not be rebuilt: {e}"
    return None


async def places(req: web.Request) -> web.Response:
    """Every place with a draft, each draft bundle brought level first; `?place=<id>`: that place alone, so the look's
    page (one place) never rebuilds the others' bundles (measured 2026-12-23: 40 to 49 s and 0.2 to 0.3 GB a fresh daemon)."""
    cfg: Config = req.app["cfg"]
    await served.ensure(req.app)   # the latest landed version of every place, before the start sheet reads them
    behind = served.places_behind(req.app)
    titles = place_titles()
    out = []
    from tools.places import variant
    from tools.places.studio import ingame
    ids = variant.game_places(cfg.places)
    ids = [x for p in ids for x in [p] + [variant.variant_id(p, v) for v in variant.variants_of(p, cfg.places)]]
    only = req.query.get("place")
    for pid in [x for x in ids if only in (None, x)]:   # each place, then its variant drafts under it
        pj = cfg.places / pid / "place.json"
        draft_error = await fresh_draft(req.app, pid)
        draft = bundle_stamp(cfg, f"draft.{pid}")
        draft_error = ([{"error": draft_error}] if draft_error else []) + list((draft or {}).get("missing_bases") or [])
        if draft is None and not (pj.parent / "spaces").exists():
            continue
        pl = json.loads(pj.read_text(encoding="utf-8"))
        title = titles.get(pid) or pl.get("title") or pid
        if variant.is_variant(pid):
            title = pl.get("title") or f"{titles.get(variant.record_id(pid)) or variant.record_id(pid)} ({pid.split('@', 1)[1]} draft)"
        out.append({"place_id": pid, "title": title,
                    **({"variant_of": variant.record_id(pid), "variant": pid.split("@", 1)[1]} if variant.is_variant(pid) else {}),
                    "source_id": pl.get("source_id"), "similar": pl.get("similar") or [],
                    "stamps": {"draft": draft, "ground": bundle_stamp(cfg, variant.ground(pid)),
                               "source": bundle_stamp(cfg, f"src.{pl.get('source_id')}")},
                    "fit": pl.get("fit"),
                    "game": ingame.status(pid, cfg.places, cfg.out),   # what of it the game has (web/js/ingame.js)
                    "agent_answers": pl.get("agent_answers") or [],   # replayed over and shown beside his session
                    "bytes": bundle_bytes(cfg, f"draft.{pid}") + bundle_bytes(cfg, f"src.{pl.get('source_id')}"),
                    **({"draft_error": draft_error} if draft_error else {}),
                    **({"served_behind": served.behind_message(title)} if pid in behind else {})})
    return jok(out)


async def bundle_file(req: web.Request) -> web.StreamResponse:
    cfg: Config = req.app["cfg"]
    bid = req.match_info["bundle_id"]
    if not RUN_ID.match(bid):
        return jerr(400, "bad bundle id")
    if bid.startswith("draft.") and req.match_info["path"] == "bundle.json":
        await served.ensure(req.app)   # a place opened: level the tree first, then serve
        await fresh_draft(req.app, bid[len("draft."):])
    if bid.startswith("src.kit.") and req.match_info["path"] == "bundle.json":
        # a kit-built place's source bundle is made on demand, as every reader of it does (draft/io.py `_kit`)
        from tools.places.kit_intake import ensure_bundle
        await asyncio.get_running_loop().run_in_executor(None, ensure_bundle, bid, cfg.out / "bundles")
    from tools.places import variant
    p = inside(cfg.out / "bundles" / variant.bundle(bid), req.match_info["path"])   # a variant: its place's ground
    if p and req.match_info["path"] == "bundle.json" and bid.split(".", 1)[0] in ("draft", "ground"):
        # the frame the bundle was built in, and the world's now: the page stamps its work with the first and opens
        # the place for editing only when they agree (frames.py)
        pid = bid.split(".", 1)[1].split("@")[0]
        meta = json.loads(p.read_text(encoding="utf-8"))
        bs = await asyncio.get_running_loop().run_in_executor(
            None, frames.bundle_shift, p.parent, cfg.places / pid, cfg.out, cfg.sources)
        meta["frame"] = frames.stamp(bs) if bs else None
        meta["frame_now"] = frames.stamp(frames.current(cfg.sources))
        return web.json_response(meta, headers={"Cache-Control": "no-store"})
    return await send_file(req, p) if p else jerr(404, "no such bundle file")


# ---- assets and search -----------------------------------------------------------------------------------------

def assets_retry() -> str:
    from tools.places import assets
    return assets.RETRY


async def asset(req: web.Request, kind: str, args: tuple, cache: str = "public, max-age=86400"):
    """Lane A converts synchronously (a cold mesh is under a second), off the event loop."""
    try:
        p = await asyncio.get_running_loop().run_in_executor(None, links.asset, kind, *args)
    except FileNotFoundError as e:
        return jerr(404, str(e))
    if p is None or not p.exists():
        return jerr(404, f"no such {kind}")
    if f".{assets_retry()}." in p.name:
        # the conversion could not run now (the converter timed out or was killed on a busy machine): not the model's
        # fault, so the viewer is told to ask again, never handed the stand-in box it would keep for the session
        return web.Response(status=202, text="converting", headers={"Retry-After": "3", "Cache-Control": "no-store"})
    return await send_file(req, p, cache=cache)


async def asset_mesh(req: web.Request):
    m, lv = req.query.get("model"), req.query.get("level", "0")
    if not m:
        return jerr(400, "model= is required")
    if lv not in ("0", "1"):
        return jerr(400, "level is 0 or 1")
    return await asset(req, "mesh", (m, int(lv), None, req.query.get("alt") or None))


MISSING_TEX: dict = {}


def missing_tex() -> bytes:
    """A 4x4 neutral grey WebP for a texture the profile lacks."""
    if "b" not in MISSING_TEX:
        import io

        from PIL import Image
        buf = io.BytesIO()
        Image.new("RGB", (4, 4), (128, 128, 128)).save(buf, "WEBP", lossless=True)
        MISSING_TEX["b"] = buf.getvalue()
    return MISSING_TEX["b"]


async def asset_tex(req: web.Request):
    p = req.query.get("path")
    if not p:
        return jerr(400, "path= is required")
    try:
        size = int(req.query.get("size", "512"))
    except ValueError:
        return jerr(400, "size must be a number")
    cache = "public, max-age=2592000, immutable"
    try:
        f = await asyncio.get_running_loop().run_in_executor(None, links.asset, "tex", p, size)
    except FileNotFoundError:
        f = None
    except Exception as e:  # a texture the converter cannot read is logged here and drawn as the stand-in
        print(f"texture {p}: {type(e).__name__}: {e}"[:300], flush=True)
        f = None
    if f is None or not f.exists():  # the profile lacks it: a neutral stand-in, marked, so the console stays clean
        return web.Response(body=missing_tex(), content_type="image/webp",
                            headers={"Cache-Control": "public, max-age=86400", "X-Argonia-Missing": "1"})
    return await send_file(req, f, cache=cache)


async def asset_thumb(req: web.Request):
    m = req.query.get("model")
    return await asset(req, "thumb", (m,)) if m else jerr(400, "model= is required")


async def asset_land(req: web.Request):
    return await asset(req, "land", (), cache="no-cache")


async def asset_land_file(req: web.Request):
    t = await asyncio.get_running_loop().run_in_executor(None, links.asset, "land")
    p = inside(t.parent, req.match_info["file"]) if t else None
    return await send_file(req, p, cache="public, max-age=86400") if p else jerr(404, "no such land texture")


async def light_pairs(req: web.Request) -> web.Response:
    """The measured pairing of light sources and their lights (tools/places/light_pairs.py): {base: {light, offset}}."""
    from tools.places.light_pairs import pairs
    return jok({k: {"light": v["light"], "offset": v["offset"]} for k, v in pairs().items()})


async def search(req: web.Request) -> web.Response:
    from urllib.parse import quote

    from tools.places.search.index import Index
    q = req.query
    scope = q.get("scope", "all")
    if scope not in ("all", "source"):
        return jerr(400, "scope is source or all")
    if scope == "source" and not q.get("source_id"):
        return jerr(400, "scope=source needs source_id")
    try:
        limit = max(1, min(200, int(q.get("limit", "40"))))
    except ValueError:
        return jerr(400, "limit must be a number")

    def run():
        ix = Index.open(req.app["cfg"].out / "search")
        return ix.query(q.get("q", ""), scope=scope, source_id=q.get("source_id"), kind=q.get("kind") or None,
                        limit=limit)
    hits = await asyncio.get_running_loop().run_in_executor(None, run)
    for h in hits:
        h["thumb"] = f"/api/asset/thumb?model={quote(h['model'])}" if h.get("model") else None
        h.pop("look", None)   # a path on the build machine; the page draws `thumb`
    return jok({"q": q.get("q", ""), "scope": scope, "results": hits})


# ---- what a place holds and who its people are (Stock) -------------------------------------------------------------

def record(pid: str) -> str:
    """The place whose record, people, stock and needs a draft reads: a variant draft reads its place's."""
    from tools.places import variant
    return variant.record_id(pid)


async def variant_use(req: web.Request) -> web.Response:
    """"Use this version": the variant draft becomes the place, the draft it replaces becomes variant `previous`
    (tools/places/variant.py use); refused while either has unsaved studio edits. Both folders are committed."""
    from tools.places import variant
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    if not PLACE_ID.match(pid) or not variant.is_variant(pid):
        return jerr(400, "only a variant draft can be used instead of its place")
    place, name = variant.record_id(pid), pid.split("@", 1)[1]
    async with req.app["locks"].setdefault(place, asyncio.Lock()):
        try:
            said = await asyncio.get_running_loop().run_in_executor(
                None, lambda: variant.use(place, name, cfg.places, cfg.out / "autosave"))
        except ValueError as e:
            return jerr(409, str(e))
    if cfg.commit:
        dirs = tuple(sorted({str((cfg.places / d).relative_to(ROOT)) for d in
                             (place, variant.variant_id(place, name), variant.variant_id(place, variant.PREVIOUS))}))
        await req.app["commit_q"].put((dirs, f"places: the owner chose {pid} as {place}"))   # one commit of the renames
    return jok({"place_id": place, "said": said})


def _stock_args(req: web.Request):
    from tools.places.studio import stock
    cfg: Config = req.app["cfg"]
    return stock, stock.Sources(cfg.sources), cfg.out / "catalogue" / "bases.jsonl"


async def stock_get(req: web.Request) -> web.Response:
    """The place's identities and stock from the database's sources, with the items' facts and the scale."""
    pid = req.match_info["place_id"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    stock, src, cat = _stock_args(req)
    out = await asyncio.get_running_loop().run_in_executor(
        None, lambda: stock.payload(record(pid), src, stock.Catalogue.open(cat)))
    return jok(out)


async def items_get(req: web.Request) -> web.Response:
    """Item search for adding to a holder: each result says whether this place may hold it, and why not."""
    pid = req.match_info["place_id"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    try:
        limit = max(1, min(60, int(req.query.get("limit", "30"))))
    except ValueError:
        return jerr(400, "limit must be a number")
    stock, src, cat = _stock_args(req)
    q, kind = req.query.get("q", ""), req.query.get("kind") or None
    out = await asyncio.get_running_loop().run_in_executor(
        None, lambda: stock.search(record(pid), q, kind, limit, src, stock.Catalogue.open(cat)))
    return jok(out)


# ---- saves ---------------------------------------------------------------------------------------------------------

def git_dirty(paths: list[Path]) -> set[str]:
    if not paths:
        return set()
    r = subprocess.run(["git", "status", "--porcelain", "--", *map(str, paths)], cwd=ROOT, capture_output=True,
                       text=True, timeout=30)
    return {line[3:].strip() for line in r.stdout.splitlines()}


async def saves_list(req: web.Request) -> web.Response:
    cfg: Config = req.app["cfg"]
    pid = req.match_info["place_id"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    rows = req.app["saves"].list(pid)
    named = [Path(r["path"]) for r in rows if r["save_id"] != AUTOSAVE]
    dirty = git_dirty(named) if cfg.commit else set()
    for r in rows:
        p = Path(r.pop("path"))
        if r["save_id"] == AUTOSAVE:
            r["kept"] = "disk+bucket"
        else:
            rel = str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
            r["kept"] = "pending" if (rel in dirty or req.app["pending"].get(rel)) else "committed"
    return jok(rows)


async def save_get(req: web.Request) -> web.Response:
    try:
        s = req.app["saves"].read(req.match_info["place_id"], req.match_info["save_id"])
    except ValueError as e:
        return jerr(400, str(e))
    return jok(s) if s else jerr(404, "no such save")


def flush_needs(cfg, pid: str, sid: str) -> list[str]:
    """A named save carries the needs changes the owner made since the last one: written into the change log and
    loaded into the database in this step, and the story digest (which names the database's revision) generated
    again so the gate takes the commit; returns the tracked paths written (relative to the tree), to commit."""
    root = cfg.sources / "needs"
    if not needs.flush_held(pid, record(pid), cfg.out / AUTOSAVE, sid, root):
        return []
    p = needs.changes_path(record(pid), root).resolve()
    if not p.is_relative_to(ROOT):
        return []
    from tools.argonia_world import db
    from tools.newworld import needsdb, story_digest
    w = needsdb.reload()
    tables = [Path(w.root) / db.DB_DIR / f"{t}.jsonl" for t in needsdb.TABLES]
    story_digest.generate()
    out = story_digest.OUT   # the generated files only: the folder's numbered lore notes are written by hand
    digest = [out / "index.md", out / "province.md", out / "people.md", *sorted((out / "regions").glob("*.md"))] \
        if out.is_relative_to(ROOT) else []
    return [str(p.relative_to(ROOT)), *[str(t.relative_to(ROOT)) for t in tables if t.exists()],
            *[str(d.relative_to(ROOT)) for d in digest]]


async def save_put(req: web.Request) -> web.Response:
    pid, sid = req.match_info["place_id"], req.match_info["save_id"]
    if not PLACE_ID.match(pid) or not SAVE_ID.match(sid):
        return jerr(400, "bad place or save id (lower case letters, digits, dot, dash, underscore)")
    try:
        body = await req.json()
    except ValueError:
        return jerr(400, "body is not JSON")
    if not isinstance(body, dict):
        return jerr(400, "body must be a save object")
    cfg0 = req.app["cfg"]
    try:   # work made in an older frame of the world is moved to the current one first (frames.py)
        body, said = frames.to_current(body, pid=pid, kind="save", out=cfg0.out, places=cfg0.places,
                                       sources=cfg0.sources)
    except frames.Refused as r:
        return jerr(409, f"this work was kept on the build machine but not applied: {r}. An agent will place it by "
                         "hand; nothing is lost", quarantined=str(r.path.name), current={"quarantined": True})
    locks = req.app["locks"]

    def refused(status: int, msg: str, **extra) -> web.Response:
        # a save not stored is never dropped: kept whole beside its reason, for him and for us (`places held`)
        kept = frames.quarantine(cfg0.out, pid, f"refused-{sid}", body, msg)
        return jerr(status, msg, kept=kept.name, **extra)
    async with locks.setdefault(pid, asyncio.Lock()):
        if finalising(req.app, pid, sid):
            return refused(409, "this save is being finalised, so it can no longer change; save under a new name",
                           current={"final": True})
        try:
            save = req.app["saves"].write(pid, sid, body)
        except Conflict as c:
            return refused(409, "another tab or session stored this place's save since this tab read it",
                           current=c.current)
        except ValueError as e:
            return refused(400, str(e))
    p = req.app["saves"].path(pid, sid)
    if save.get("repeat"):   # the same tablet write sent again: already stored, nothing new to keep
        return jok({"save_id": sid, "rev": save["rev"], "at": save["at"], "kept": "repeat"})
    if sid == AUTOSAVE:
        req.app["bucket_q"][pid] = p
        kept = "disk+bucket"
    else:
        kept = "pending" if req.app["cfg"].commit else "disk"
        cfg = req.app["cfg"]
        extra = await asyncio.get_running_loop().run_in_executor(None, lambda: flush_needs(cfg, pid, sid))
        if cfg.commit:
            rel = str(p.relative_to(ROOT))
            req.app["pending"][rel] = True
            msg = f"places: studio save {pid}/{sid} (rev {save['rev']})"
            await req.app["commit_q"].put(((rel, *extra) if extra else rel, msg))
    return jok({"save_id": sid, "rev": save["rev"], "at": save["at"], "kept": kept})


async def nav_get(req: web.Request) -> web.StreamResponse:
    """The built place's walking mesh (walk_api.nav_path: a studio rebuild newer than the build, else navexport's,
    exported again when the plugin was rebuilt; one export at a time for a place: tabs that ask together wait)."""
    pid = req.match_info["place_id"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    async with req.app["nav_locks"].setdefault(pid, asyncio.Lock()):
        p = await asyncio.get_running_loop().run_in_executor(None, walk_api.nav_path, pid, req.app["cfg"].out)
    if not p:
        return jerr(404, "this place has not been built")
    stale = navexport.older_than_files(p, req.app["cfg"].places / pid)
    return await send_file(req, p) if not stale else web.Response(
        text=json.dumps({**json.loads(p.read_text(encoding="utf-8")), "from_last_build": True}),
        content_type="application/json")


async def notes_get(req: web.Request) -> web.Response:
    """The owner's notes on a place (tools/places/notes.py), oldest first."""
    try:
        return jok(notes.read(req.match_info["place_id"], req.app["cfg"].places))
    except ValueError as e:
        return jerr(400, str(e))


async def notes_post(req: web.Request) -> web.Response:
    """Add a note ({text, things, view, save}); change the words of one not sent yet ({id, text}) or delete it ({id,
    delete: true}); close or reopen a sent one ({id, done})."""
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    body = await json_capped(req, NOTE_BYTES)
    try:
        if not isinstance(body, dict):
            raise ValueError("body must be a note")
        nid = str(body["id"]) if body.get("id") else None
        async with req.app["locks"].setdefault(pid, asyncio.Lock()):
            if nid and body.get("delete"):
                note = notes.delete(pid, nid, cfg.places)
            elif nid and "text" in body:
                note = notes.edit(pid, nid, body["text"], cfg.places)
            elif nid:
                note = notes.done(pid, nid, places=cfg.places, undo=not body.get("done", True))
            else:
                try:
                    body, _ = frames.to_current(body, pid=pid, kind="note", out=cfg.out, places=cfg.places,
                                                sources=cfg.sources)
                except frames.Refused as r:
                    return jerr(409, f"this note was kept on the build machine but not applied: {r}",
                                quarantined=str(r.path.name))
                note = notes.add(pid, body, cfg.places)
    except (ValueError, TypeError) as e:
        return jerr(400, str(e))
    await commit_notes(req.app, pid, f"places: the owner's studio note {pid}/{note['id']}")
    return jok(note)


async def commit_notes(app: web.Application, pid: str, msg: str) -> None:
    p, cfg = notes.path(pid, app["cfg"].places), app["cfg"]
    if cfg.commit and p.is_relative_to(ROOT):
        rel = str(p.relative_to(ROOT))
        app["pending"][rel] = True
        await app["commit_q"].put((rel, msg))


async def notes_send(req: web.Request) -> web.Response:
    """Send every unsent note of the place to the agent as one batch, and start the agent on it
    (tools/places/notes_batch.py): {batch, sent: [notes], job}."""
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    await body_capped(req, 4096)
    try:
        async with req.app["locks"].setdefault(pid, asyncio.Lock()):
            out = notes.send(pid, cfg.places)
    except ValueError as e:
        return jerr(400, str(e))
    await commit_notes(req.app, pid, f"places: the owner sent {len(out['sent'])} studio note(s) on {pid} ({out['batch']})")
    job = await asyncio.get_running_loop().run_in_executor(None, links.notes_start, pid, cfg.places)
    lessons = None   # each batch also sends the lessons of his edits so far (the served studio only, never a test's)
    if cfg.commit:
        lessons = await asyncio.get_running_loop().run_in_executor(None, links.lessons_start, pid, cfg.out / AUTOSAVE / f"{pid}.json", cfg.places)
    return jok(out | {"job": job, "lessons": lessons}, status=202)


async def lessons_now(req: web.Request) -> web.Response:
    """Send lessons now: the place-lessons agent on his autosaved session's fault edits that no lessons run has taken
    yet (tools/places/lessons_now.py), with no finalise: {edits, job}."""
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    await body_capped(req, 4096)
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    out = await asyncio.get_running_loop().run_in_executor(None, links.lessons_start, pid, cfg.out / AUTOSAVE / f"{pid}.json", cfg.places)
    return jok(out, status=202)


async def needs_get(req: web.Request) -> web.Response:
    """What the stories need of the place and what they use its people for (tools/places/needs.py), in plain words."""
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    out = await asyncio.get_running_loop().run_in_executor(
        None, lambda: needs.payload(record(pid), cfg.sources / "needs", cfg.sources / "people", cfg.places))
    return jok(out)


async def quests_get(req: web.Request) -> web.Response:
    """The things the quest records put at the place, when each is in the world, its spot (the place's quests.jsonl)
    and its links into the story explorer (tools/places/quest_spots.py)."""
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    out = await asyncio.get_running_loop().run_in_executor(
        None, lambda: quest_spots.payload(pid, cfg.places, cfg.quests, cfg.sources))
    return jok(out)


async def needs_changed_post(req: web.Request) -> web.Response:
    """The owner carried on past a need's warning ({need | person, change, what, save}): the edit stands as any other,
    and the need is marked changed by the owner, for the story to be changed to fit the place."""
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    body = await json_capped(req, NOTE_BYTES)
    try:
        if not isinstance(body, dict):
            raise ValueError("body must be a change")
        if body.get("save") not in (None, "", AUTOSAVE):   # a named save: the change stands in the log now
            row = await asyncio.get_running_loop().run_in_executor(
                None, lambda: needs.record_change(record(pid), body, cfg.sources / "needs"))
        else:   # an autosave is a working state: held outside every tracked file until a named save
            row = await asyncio.get_running_loop().run_in_executor(
                None, lambda: needs.hold_change(pid, record(pid), body, cfg.out / AUTOSAVE, cfg.sources / "needs"))
            return jok(row)
    except (ValueError, TypeError) as e:
        return jerr(400, str(e))
    p = needs.changes_path(record(pid), cfg.sources / "needs")
    if cfg.commit and p.is_relative_to(ROOT):
        rel = str(p.relative_to(ROOT))
        req.app["pending"][rel] = True
        await req.app["commit_q"].put((rel, f"places: the owner changed what a story needs, {pid}"))
    return jok(row)


COMMIT_TRIES, COMMIT_WAIT_S = 6, 5.0


async def commit_worker(app: web.Application) -> None:
    """Commit and push each named save and the notes by path, one at a time. A commit that fails (the finalise
    chain or an agent committing in the same tree at that moment, the network) is tried again after a wait, a few
    times, then left for the next write of that file; a file another commit already carried is done."""
    q: asyncio.Queue = app["commit_q"]
    tries: dict[str, int] = {}
    loop = asyncio.get_running_loop()
    while True:
        rel, msg = await q.get()
        latest = {rel: msg}
        while not q.empty():
            r2, m2 = q.get_nowait()
            latest[r2] = m2
        for path, m in latest.items():
            proc = await asyncio.create_subprocess_exec(
                str(ROOT / "tooling" / "lane_commit.sh"), "-m", m, "--", *([path] if isinstance(path, str) else path), cwd=ROOT,
                stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
                env=dict(os.environ, STUDIO_OWNER_SAVE="1"))   # his save never waits on the story explorer's republish
            out, _ = await proc.communicate()
            print(f"commit {path}: rc={proc.returncode} {out.decode(errors='replace')[-300:]}", flush=True)
            if proc.returncode == 0 or b"nothing to commit" in out:
                app["pending"].pop(path, None)
                tries.pop(path, None)
            elif tries.get(path, 0) + 1 < COMMIT_TRIES:
                tries[path] = tries.get(path, 0) + 1
                loop.call_later(COMMIT_WAIT_S * tries[path], q.put_nowait, (path, m))
            else:
                tries.pop(path, None)


async def bucket_worker(app: web.Application) -> None:
    """Copy each place's autosave to the private bucket at most once a minute."""
    while True:
        await asyncio.sleep(60)
        todo, app["bucket_q"] = app["bucket_q"], {}
        for pid, p in todo.items():
            proc = await asyncio.create_subprocess_exec("aws", "s3", "cp", "--only-show-errors", str(p),
                                                        f"{BUCKET}/{pid}.json", stdout=asyncio.subprocess.DEVNULL,
                                                        stderr=asyncio.subprocess.PIPE)
            _, err = await proc.communicate()
            if proc.returncode:
                print(f"bucket {pid}: {err.decode(errors='replace')[-200:]}", flush=True)


# ---- finalise and runs -----------------------------------------------------------------------------------------

def finalising(app: web.Application, pid: str, sid: str) -> bool:
    """True from the moment a save's finalise is accepted until its chain ends: the chain reads the save and writes
    it back final, so a write in between would be lost. A chain that failed leaves the save open to change again."""
    t = app["finalising"].get((pid, sid))
    if t is None:
        return False
    job = app["cfg"].jobs / f"finalise.{pid}.{sid}"

    def since(suffix: str) -> bool:   # the job's file of this run (an earlier run of the same save leaves older ones)
        try:
            return Path(f"{job}.{suffix}").stat().st_mtime >= t
        except OSError:
            return False
    over = since("rc") or (time.time() - t > 120 and not since("pid"))   # ended, or never started
    if over:
        del app["finalising"][(pid, sid)]
    return not over


async def finalise(req: web.Request) -> web.Response:
    pid = req.match_info["place_id"]
    body = await json_capped(req, 4096)
    sid = body.get("save_id", "") if isinstance(body, dict) else ""
    if not isinstance(sid, str) or not PLACE_ID.match(pid) or not SAVE_ID.match(sid) or sid == AUTOSAVE:
        return jerr(400, "finalise needs the save_id of a named save")
    if not req.app["saves"].read(pid, sid):
        return jerr(404, "no such save")
    async with req.app["locks"].setdefault(pid, asyncio.Lock()):   # after any write of the save now in hand
        req.app["finalising"][(pid, sid)] = time.time()
    # the save's own commit lands first: the chain commits the same file, and two commits of it at once collide
    rel = str(req.app["saves"].path(pid, sid).relative_to(ROOT)) if req.app["cfg"].commit else None
    for _ in range(120):
        if not rel or not req.app["pending"].get(rel):
            break
        await asyncio.sleep(0.5)
    run_id = await asyncio.get_running_loop().run_in_executor(None, links.run_start, pid, sid)
    return jok({"run_id": run_id}, status=202)


async def run_get(req: web.Request) -> web.Response:
    """The contract's {run_id, save_id, state, step, rc, log, report} over lane F's read_run (kept whole beside)."""
    cfg: Config = req.app["cfg"]
    rid, pid = req.match_info["run_id"], req.match_info["place_id"]
    if not RUN_ID.match(rid) or not rid.startswith(pid + "."):
        return jerr(404, "no such run for this place")
    rdir = cfg.out / "runs" / rid
    job = cfg.jobs / f"finalise.{rid}"
    pidf, rcf = Path(f"{job}.pid"), Path(f"{job}.rc")
    if not rdir.exists() and not pidf.exists():
        return jerr(404, "no such run")
    st = await asyncio.get_running_loop().run_in_executor(None, links.run_read, rdir)
    rc = rcf.read_text().strip() if rcf.exists() else None
    state = st.get("state")
    if state in (None, "queued"):
        state = "starting" if rc is None else ("done" if rc == "0" else "failed")
    elif state == "running" and rc is not None:
        state = "done" if rc == "0" else "failed"
    return jok(st | {"run_id": rid, "save_id": st.get("save_id") or rid[len(pid) + 1:], "state": state,
                     "step": st.get("step"), "rc": rc, "log": "\n".join(st.get("log_tail") or []),
                     "report": st.get("report_md")})


# ---- offline: what a place needs on a tablet with no connection --------------------------------------------------

async def offline_get(req: web.Request) -> web.Response:
    """Every URL the front end asks for when it opens and edits the place, with sizes (tools/places/studio/offline.py).
    Meshes, textures and thumbnails are converted first; the list is kept until a stamp, the app or the saves change."""
    cfg: Config = req.app["cfg"]
    pid = req.match_info["place_id"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    if not (cfg.places / pid / "place.json").exists():
        return jerr(404, "no such place")
    await fresh_draft(req.app, pid)
    saves = [r["save_id"] for r in req.app["saves"].list(pid)]
    loop = asyncio.get_running_loop()
    stamps = await loop.run_in_executor(None, lambda: offline.Bundles(cfg.out, cfg.places, pid).stamps())
    key = json.dumps([stamps, offline.web_version(cfg.web), saves])
    hit = req.app["offline"].get(pid)
    if hit and hit[0] == key:
        return jok(hit[1])
    async with req.app["offline_locks"].setdefault(pid, asyncio.Lock()):
        try:
            m = await loop.run_in_executor(None, offline.manifest, pid, cfg.out, cfg.places, cfg.web, links.asset, saves)
        except FileNotFoundError as e:
            return jerr(404, str(e))
    req.app["offline"][pid] = (key, m)
    return jok(m)


# ---- seat, heartbeat, status --------------------------------------------------------------------------------------

async def seat(req: web.Request) -> web.Response:
    cfg: Config = req.app["cfg"]
    pid = req.match_info["place_id"]
    if not PLACE_ID.match(pid):
        return jerr(400, "bad place id")
    try:
        x, y = float(req.query["x"]), float(req.query["y"])
    except (KeyError, ValueError):
        return jerr(400, "x= and y= are required numbers")
    if not (math.isfinite(x) and math.isfinite(y)):
        return jerr(400, "x= and y= are required numbers")
    try:
        r = await asyncio.get_running_loop().run_in_executor(None, links.seat_at, pid, x, y, cfg.out / "bundles",
                                                             cfg.places)
    except FileNotFoundError as e:
        return jerr(404, str(e))
    return jok(r)


async def heartbeat(req: web.Request) -> web.Response:
    if not req.app["cfg"].awake:
        return jok({"held": False, "disabled": True})
    r = await asyncio.get_running_loop().run_in_executor(None, awake.beat)
    return jok(r)


async def client_log(req: web.Request) -> web.Response:
    """What the studio page reports about itself (load stages, errors, the device's graphics): one line each in
    out/places/studio-client.log, so a fault on the owner's tablet can be read here."""
    try:   # the first 4,000 bytes; the rest is never read
        head = await req.content.readexactly(4000)
    except asyncio.IncompleteReadError as e:
        head = e.partial
    body = head.decode("utf-8", "replace")
    line = json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ua": req.headers.get("User-Agent", "")[:200],
                       "body": body}, ensure_ascii=False)
    log = req.app["cfg"].out / "studio-client.log"
    if log.exists() and log.stat().st_size > 2_000_000:
        log.write_text("")
    with open(log, "a") as f:
        f.write(line + "\n")
    return web.Response(status=204)


def git_sha() -> str:
    r = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()


async def status(req: web.Request) -> web.Response:
    from importlib.metadata import version

    from tools.places.search.embed import MODEL
    from tools.places.search.index import Index
    try:
        g = await asyncio.get_running_loop().run_in_executor(None, links.ground_status)
    except Exception as e:  # the check failing is itself the answer the studio shows
        g = {"ground_sha": None, "deployed_sha": None, "match": False, "error": str(e)[:300]}
    n = Index.count(req.app["cfg"].out / "search")
    return jok(g | {"versions": {"studio": req.app["sha"], "repo_head": git_sha(), "python": platform.python_version(),
                                 "aiohttp": version("aiohttp"), "search_model": MODEL, "search_rows": n,
                                 "web": offline.web_version(req.app["cfg"].web)},
                    "awake": {"job_alive": awake.job_alive(), "release_after_s": awake.HOLD},
                    "frame": frames.stamp(frames.current(req.app["cfg"].sources))})


async def held_post(req: web.Request) -> web.Response:
    """What this browser holds and the server has not stored (studio/held.py)."""
    body = await json_capped(req, NOTE_BYTES)
    try:
        if not isinstance(body, dict):
            raise ValueError("body must be a report")
        return jok(held.record(req.app["cfg"].out, body, req.headers.get("User-Agent", "")))
    except ValueError as e:
        return jerr(400, str(e))


# ---- the front end ----------------------------------------------------------------------------------------------

async def web_file(req: web.Request) -> web.StreamResponse:
    cfg: Config = req.app["cfg"]
    rel = req.match_info.get("path") or "index.html"
    p = inside(cfg.web, rel)
    if p is None and (cfg.web / rel).is_dir():
        p = inside(cfg.web, rel.rstrip("/") + "/index.html")
    return await send_file(req, p) if p else web.Response(status=404, text="not found")


async def atlas_file(req: web.Request) -> web.StreamResponse:
    """The Atlas (the world map page built by `python3 -m tools.newworld.map_page`), served read-only as it was
    built, so the studio can show it without a copy of its code; 404 when it has not been built."""
    base = Path(os.environ.get("STUDIO_ATLAS", ROOT / "out" / "newworld" / "map"))
    p = inside(base, req.match_info.get("path") or "index.html")
    return await send_file(req, p) if p else web.Response(status=404, text="the Atlas has not been built")


async def listen_file(req: web.Request) -> web.StreamResponse:
    """The soundscape's Listen page and its mixes (`python3 -m tools.newworld.soundscape_mix render`, docs/design/
    soundscape.md "Listening"), served read-only from the machine's own copy: the mixes hold the game's and the mods'
    sounds, so they are never published elsewhere; 404 when they have not been rendered."""
    base = Path(os.environ.get("STUDIO_LISTEN", Path.home() / ".argonia" / "listen"))
    p = inside(base, req.match_info.get("path") or "index.html")
    return await send_file(req, p) if p else web.Response(status=404, text="the soundscape mixes have not been rendered")


def access(req: web.Request, status: int) -> None:
    """One line per request for the page and its scripts in out/places/studio-access.log (not the bundles, assets
    or heartbeats): which device asked for what and what it got, so a page that will not start on one device can
    be traced here."""
    if req.path.startswith(("/api/asset/", "/api/bundle/", "/api/heartbeat", "/api/clientlog", "/vendor/")):
        return
    log = req.app["cfg"].out / "studio-access.log"
    try:
        if log.exists() and log.stat().st_size > 2_000_000:
            log.write_text("")
        with open(log, "a") as f:
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {status} {req.method} {req.path_qs[:200]} "
                    f"| {req.headers.get('User-Agent', '')[:160]}\n")
    except OSError:
        pass


WRITES_MAX = 5_000_000   # bytes: then the log is rotated to .1 (the one before it dropped), never wiped
WRITE_KIND = (("/saves/autosave", "autosave"), ("/saves/", "save"), ("/notes/send", "notes-send"), ("/notes", "note"),
              ("/needs/changed", "need-change"), ("/finalise", "finalise"), ("/lessons/now", "lessons"))


def writes(req: web.Request, r: web.Response | None, status: int | None = None, reason: str = "") -> None:
    """One JSON line per write of the owner's (a save, the autosave, a note, a need change, a finalise) in
    out/places/studio-writes.log: when, which place, what kind, how big, the status and the reason for any refusal.
    `python -m tools.places held` reads it."""
    if req.method not in ("PUT", "POST") or not req.path.startswith("/api/place/"):
        return
    status = r.status if r is not None else status
    if r is not None and status >= 400:
        try:
            reason = json.loads(r.body).get("error", "") if isinstance(r.body, (bytes, bytearray)) else ""
        except (ValueError, AttributeError):
            reason = ""
    parts = req.path.split("/")
    kind = next((k for frag, k in WRITE_KIND if frag in req.path), "other")
    row = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "place": parts[3] if len(parts) > 3 else "",
           "kind": kind, "path": req.path[:200], "bytes": req.content_length or 0, "status": status,
           "reason": str(reason)[:300], "agent": req.headers.get("User-Agent", "")[:120]}
    log = req.app["cfg"].out / "studio-writes.log"
    try:
        if log.exists() and log.stat().st_size > WRITES_MAX:
            os.replace(log, log.with_name(log.name + ".1"))
        with open(log, "a") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


@web.middleware
async def errors(req: web.Request, handler):
    sv = req.app["served"]   # what is in flight and when the last write came: a restart waits for both (served.py)
    sv["inflight"] += 1
    if req.method in ("PUT", "POST") and req.path != "/api/heartbeat" and req.path != "/api/clientlog":
        sv["last_write"] = time.time()
    try:
        r = await handler(req)
        access(req, r.status)
        writes(req, r)
        return r
    except web.HTTPException as e:
        access(req, e.status)
        writes(req, None, e.status, e.reason)
        if req.path.startswith("/api/"):
            return jerr(e.status, e.reason)
        raise
    except Exception as e:
        writes(req, None, 500, f"{type(e).__name__}: {e}")
        raise
    finally:
        sv["inflight"] -= 1


def warm_search(out: Path) -> None:
    """Load the index and the model at start, so the first query is as fast as the rest."""
    from tools.places.search.index import Index
    ix = Index.open(out / "search")
    if ix.rows:
        ix.embed(["warm"])


async def on_start(app: web.Application) -> None:
    if os.environ.get("STUDIO_WARM_SEARCH") != "0":   # a look daemon's studio never searches: 12 s and 0.35 GB saved
        asyncio.get_running_loop().run_in_executor(None, warm_search, app["cfg"].out)
    app["tasks"] = [asyncio.create_task(commit_worker(app))]
    if app["cfg"].bucket:
        app["tasks"].append(asyncio.create_task(bucket_worker(app)))
    if app["cfg"].level:   # level at the start, then every minute; restart when landed code changed and all is quiet
        app["tasks"].append(asyncio.create_task(served.watch(app)))


async def on_stop(app: web.Application) -> None:
    for t in app["tasks"]:
        t.cancel()


def make_app(cfg: Config | None = None) -> web.Application:
    cfg = cfg or Config()
    app = web.Application(middlewares=[errors], client_max_size=64 * 1024 * 1024)
    app["cfg"], app["saves"] = cfg, Saves(cfg.places, cfg.out)
    app["draft_locks"], app["nav_locks"], app["finalising"] = {}, {}, {}
    app["offline"], app["offline_locks"] = {}, {}
    app["locks"], app["pending"], app["bucket_q"] = {}, {}, {}
    app["commit_q"] = asyncio.Queue()
    app["sha"] = git_sha()
    served.setup(app)
    r = app.router
    r.add_get("/api/places", places)
    r.add_post("/api/held", held_post)
    r.add_get("/api/bundle/{bundle_id}/{path:.+}", bundle_file)
    r.add_get("/api/asset/mesh", asset_mesh)
    r.add_get("/api/asset/tex", asset_tex)
    r.add_get("/api/asset/thumb", asset_thumb)
    r.add_get("/api/asset/land", asset_land)
    r.add_get("/api/asset/land/{file:.+}", asset_land_file)
    r.add_get("/api/search", search)
    r.add_get("/api/light_pairs", light_pairs)
    r.add_get("/api/place/{place_id}/saves", saves_list)
    r.add_get("/api/place/{place_id}/saves/{save_id}", save_get)
    r.add_put("/api/place/{place_id}/saves/{save_id}", save_put)
    r.add_post("/api/place/{place_id}/finalise", finalise)
    r.add_post("/api/place/{place_id}/variant/use", variant_use)
    r.add_get("/api/place/{place_id}/nav", nav_get)
    r.add_get("/api/place/{place_id}/notes", notes_get)
    r.add_get("/api/place/{place_id}/stock", stock_get)
    r.add_get("/api/place/{place_id}/items", items_get)
    r.add_post("/api/place/{place_id}/notes", notes_post)
    r.add_post("/api/place/{place_id}/notes/send", notes_send)
    r.add_post("/api/place/{place_id}/lessons/now", lessons_now)
    r.add_get("/api/place/{place_id}/needs", needs_get)
    r.add_get("/api/place/{place_id}/quests", quests_get)
    r.add_post("/api/place/{place_id}/needs/changed", needs_changed_post)
    r.add_get("/api/place/{place_id}/runs/{run_id}", run_get)
    r.add_get("/api/place/{place_id}/seat", seat)
    r.add_get("/api/place/{place_id}/offline", offline_get)
    r.add_post("/api/heartbeat", heartbeat)
    r.add_post("/api/clientlog", client_log)
    r.add_get("/api/status", status)
    r.add_get("/atlas/{path:.*}", atlas_file)
    r.add_get("/listen/{path:.*}", listen_file)
    r.add_get("/", web_file)
    r.add_get("/{path:(?!api/).+}", web_file)
    walk_api.add_routes(app)
    map_api.add_routes(app)
    app.on_startup.append(on_start)
    app.on_cleanup.append(on_stop)
    return app
