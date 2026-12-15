"""The place studio (docs/design/place-studio.md): the server in this package, the front end in web/.

  python -m tools.places studio [--host 127.0.0.1] [--port 8765]   serve (systemd: infra/build-vm/studio.service)
"""
from __future__ import annotations

import argparse
import os
import time


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m tools.places studio")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args(argv)
    from aiohttp import web

    from tools.places.studio.server import make_app
    if a.port == OWNER_PORT:   # the owner's studio (systemd): never queued, never closed under him
        web.run_app(make_app(), host=a.host, port=a.port, access_log=None)
        return 0
    from tools.places.heavy_lock import heavy_lock
    with heavy_lock("studio", world="none"):   # a lane's studio: admitted, charged what it holds, closed when idle
        web.run_app(idle_closing(make_app()), host=a.host, port=a.port, access_log=None)
    return 0


OWNER_PORT = 8765
IDLE_S = float(os.environ.get("STUDIO_IDLE_S", "300"))   # a lane's studio with no request this long leaves


def idle_closing(app, idle_s: float | None = None, clock=time.monotonic):
    """A lane's studio leaves once no request has come for idle_s (five minutes): its memory goes back to the machine
    (2026-12-15: a lane's studio and its browser held 1.3 GB, idle, while lanes waited)."""
    import asyncio
    import signal

    from aiohttp import web
    idle_s = IDLE_S if idle_s is None else idle_s
    last = [clock()]

    @web.middleware
    async def touch(req, handler):
        last[0] = clock()
        return await handler(req)

    async def watch(_app):
        async def loop():
            while True:
                await asyncio.sleep(min(30.0, idle_s))
                if clock() - last[0] >= idle_s:
                    print(f"studio: idle {clock() - last[0]:.0f} s: leaving", flush=True)
                    os.kill(os.getpid(), signal.SIGINT)
                    return
        task = asyncio.get_running_loop().create_task(loop())
        yield
        task.cancel()

    app.middlewares.append(touch)
    app.cleanup_ctx.append(watch)
    return app
