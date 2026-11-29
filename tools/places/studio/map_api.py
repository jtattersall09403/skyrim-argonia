"""The studio's place map calls (docs/design/place-studio.md, Place maps): the place's map, brought level with its
files first (tools/places/placemap.py, keyed: an unchanged place answers at once), and one model's footprint for a
structure added in the session from a model the map does not hold yet.

    GET /api/place/<id>/map           the map JSON (placemap.build); 404 when the place has no draft
    GET /api/footprint?model=<path>   {model, rings, area, z} | {model, rings: null} for a model with no mesh"""
from __future__ import annotations

import asyncio

from aiohttp import web

from tools.places import placemap
from tools.places.studio.saves import PLACE_ID


async def get_map(req: web.Request) -> web.StreamResponse:
    from tools.places.studio import server
    pid, cfg = req.match_info["place_id"], req.app["cfg"]
    if not PLACE_ID.match(pid):
        return server.jerr(400, "bad place id")
    await server.fresh_draft(req.app, pid)   # the draft bundle the map is read from, level with the place files
    loop = asyncio.get_running_loop()
    locks = req.app.setdefault("map_locks", {})
    async with locks.setdefault(pid, asyncio.Lock()):
        try:
            got = await loop.run_in_executor(None, lambda: placemap.ensure(pid, cfg.out / "bundles", cfg.out / "maps"))
        except Exception as e:  # noqa: BLE001 - the last good map, said why
            print(f"place map {pid}: {e!r}", flush=True)
            got = {"path": str(placemap.path_of(pid, cfg.out / "maps"))}
    p = placemap.path_of(pid, cfg.out / "maps")
    if not got.get("path") or not p.exists():
        return server.jerr(404, "this place has no draft to map yet")
    return await server.send_file(req, p)


async def get_footprint(req: web.Request) -> web.Response:
    from tools.places.studio import server
    model = (req.query.get("model") or "").strip().lower()
    if not model or len(model) > 300 or ".." in model:
        return server.jerr(400, "bad model")
    fp = await asyncio.get_running_loop().run_in_executor(None, placemap.footprint, model)
    return server.jok({"model": model, **(fp or {"rings": None})})


def add_routes(app: web.Application) -> None:
    app.router.add_get("/api/place/{place_id}/map", get_map)
    app.router.add_get("/api/footprint", get_footprint)
