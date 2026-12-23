"""Search over the asset catalogue (docs/design/place-studio.md, Search): two halves scored together.

  text  a small CPU embedding model (bge-small) of each row's names, editor id, model path and descriptor, with
        exact and prefix matches on editor id and name so a typed name always finds its thing first;
  look  a CLIP vector of a thumbnail of each distinct model (look.py), compared with the query's CLIP text vector,
        so a query finds a model by what it looks like.

  python -m tools.places search build [--catalogue PATH]   build or update the text index (only changed keys embed)
  python -m tools.places search look [--jobs 4] [--limit N] [--mods] [--retry-errors] [--no-embed]
                                    draw every model not yet drawn, then embed the new thumbnails (resumable)
  python -m tools.places search look-report               counts: models, looked, failed by reason, embedded
  python -m tools.places search query <text> [--scope all|source --source-id ID --kind K --limit N --look]
                                    --look prints each hit's thumbnail path
  python -m tools.places search palette [--kind K]   every sign and banner a drafter may hang, by kind (signs.py)
  python -m tools.places search signs-count <source-bundle> [--space S]
                                    a source place's placed signs and banners by kind: a reference, never a quota
  (--kind sign on query keeps only signs and banners)
  python -m tools.places search sheet <text> | --keys K ... [--n 48] [--out PNG]
                                    one contact sheet of the top hits' thumbnails with key and editor id under each
  python -m tools.places search cast "loaf rack" "oven=brick bread oven" ... [--per 8] [--out JPG]
                                    a casting sheet: one row a role, its best held pieces with their real size
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import json
import sys
from pathlib import Path

from tools.places.search.index import Index, catalogue_path


VENV_PY = Path.home() / ".argonia" / "venv" / "bin" / "python"   # where studio-install.sh puts onnxruntime


def in_venv(argv: list[str], venv: Path = VENV_PY, execv=os.execv) -> None:
    """The text model's runtime (onnxruntime, tokenizers) is installed in the project's venv only
    (infra/build-vm/studio-install.sh): a run under another python is run again under the venv's, before any work."""
    if importlib.util.find_spec("onnxruntime") is None and venv.exists() and Path(sys.executable) != venv:
        execv(str(venv), [str(venv), "-m", "tools.places", "search", *argv])


def main(argv: list[str]) -> int:
    in_venv(argv)
    ap = argparse.ArgumentParser(prog="python -m tools.places search")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--catalogue")
    lk = sub.add_parser("look")
    lk.add_argument("--jobs", type=int, default=4)
    lk.add_argument("--limit", type=int)
    lk.add_argument("--mods", action="store_true", help="mods' models only")
    lk.add_argument("--retry-errors", action="store_true")
    lk.add_argument("--no-embed", action="store_true")
    sub.add_parser("look-report")
    q = sub.add_parser("query")
    q.add_argument("text")
    q.add_argument("--scope", default="all")
    q.add_argument("--source-id")
    q.add_argument("--kind")
    q.add_argument("--limit", type=int, default=10)
    q.add_argument("--look", action="store_true", help="print each hit's thumbnail path")
    pl = sub.add_parser("palette")
    pl.add_argument("--kind")
    sc = sub.add_parser("signs-count")
    sc.add_argument("bundle")
    sc.add_argument("--space")
    s = sub.add_parser("sheet")
    s.add_argument("text", nargs="?")
    s.add_argument("--keys", nargs="+")
    s.add_argument("--kind")
    s.add_argument("--n", type=int, default=48)
    s.add_argument("--out")
    ct = sub.add_parser("cast")
    ct.add_argument("roles", nargs="+")
    ct.add_argument("--per", type=int, default=8)
    ct.add_argument("--nordic", action="store_true")
    ct.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "cast":
        from tools.places.search import sheet
        print(sheet.cast(a.roles, a.out, a.per, a.nordic))
        return 0
    if a.cmd == "build":
        stats = Index.open().update(catalogue_path(a.catalogue))
        print(json.dumps(stats))
        return 0
    if a.cmd == "look":
        from tools.places.search import look
        print(json.dumps(look.thumbs(a.jobs, a.limit, a.mods, a.retry_errors)), flush=True)
        if not a.no_embed:
            print(json.dumps(look.embed()), flush=True)
        return 0
    if a.cmd == "look-report":
        from tools.places.search import look
        print(json.dumps(look.report(), indent=1))
        return 0
    if a.cmd == "palette":
        from tools.places.search import signs
        print("\n".join(signs.list_palette(a.kind)))
        return 0
    if a.cmd == "signs-count":
        from tools.places.search import signs
        print(json.dumps(signs.count(a.bundle, a.space), indent=1))
        return 0
    if a.cmd == "sheet":
        from tools.places.search import sheet
        if not (a.text or a.keys):
            ap.error("sheet needs a query or --keys")
        path = sheet.make(a.text, a.keys, a.n, a.out, a.kind)
        print(path)
        return 0
    for hit in Index.open().query(a.text, scope=a.scope, source_id=a.source_id, kind=a.kind, limit=a.limit):
        line = (f"{hit['score']:.3f} [{hit['matched']}]  {hit['key']}  {hit.get('edid')}  {hit.get('name') or ''}  "
                f"{hit.get('model')}")
        if a.look:
            line += f"  {hit.get('look') or '(not looked: ' + (hit.get('look_why') or 'no thumbnail') + ')'}"
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
