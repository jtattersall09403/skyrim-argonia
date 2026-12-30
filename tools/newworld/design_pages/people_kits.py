"""The review page of the kits for every people (issue 168): by kit and people, a chosen few finished scenes, each with its pictures and a walk in 3D.

    ~/.argonia/venv/bin/python -m tools.newworld.design_pages.people_kits add <kit> [--scenes a,b] [--latest] [--checkout DIR] [--no-rooms]
        a kit whose export is pushed, onto the page: the export fetched and checked, its review scenes packed, pictured and
        walked through every door, their rooms drawn with the game's own furniture, and the page made again. --latest: its branch's
        records of today, with the export's models. DIR: a checkout that has the kit built already, used as it stands.
        --no-rooms: without the pictures with the game's furniture.
    ... page            the page made again from what has been added
    ... published       after every call of the publish list went through: what the page holds now, so that the next list has only what changed
    ... drop <kit>      a kit off the page

What was added waits in ~/.argonia/state/people-kits/<kit>. The page is out/newworld/people-kits, and beside it people-kits-publish.json:
`calls`, each the `files` and `remove` of one publish_files call, the page itself in the last. Of the game's things only pictures are on it
(`rooms-*.jpg`); the files of the 3D walk are the kit's own models and our own stand-ins, which `add` checks. The names and ideas of
the peoples are read from newworld/sources/styles/identities.json and KITS below. His notes are in the page's own database, collection
`notes`: `scene-<kit>-<scene>` and `kit-<kit>` ({note, verdict: up|down}), `spot-*` ({kit, scene, spot, note}; `deleted` ones are gone),
`done-<kit>` and `done` ({at}: he has submitted), read with db_list."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STORE = Path.home() / ".argonia/state/people-kits"
OUT = ROOT / "out/newworld/people-kits"
REPO = Path(os.environ.get("ARGONIA_KIT_REPO", Path.home() / "codex-city-kit-builder"))
STILLS = Path.home() / ".argonia/scratch/kit-stills"
PY = str(Path.home() / ".argonia/venv/bin/python")
LIMIT = 500                                 # files: an artifact holds 512
CALL_FILES, CALL_BYTES = 250, 60 << 20      # one publish call takes 256 files and 64 MiB
FILE_BYTES = 32 << 20
THUMB = (240, 135)
WALK = {"scene.json", "world.bin", "rooms.bin", "sheets.bin"}      # what the explorer reads of a scene
KITS = {            # lane: (heading, one line, peoples)
    "stilt-reed": ("Reed and stilts", "Houses on legs over water and mud, in timber, cane, hide and bone.", "naka-desh hutan-tzel murkmire-coast naga soulrest-coast archon-harbour outlaws"),
    "woven-floating": ("Woven and floating reed", "Great light halls of reed, on ground that is cut loose and moored.", "three-waters agaceph tumnatu"),
    "red-clay": ("Red clay", "Houses dug, heaped, coiled and fired out of the ground.", "clay-mound paatru stormhold-north"),
    "kothringi": ("Kothringi stone", "Drums, domes, rings and chime-towers in fieldstone, above ground and below.", "kothringi chime-keepers"),
    "xanmeer": ("Xanmeers", "Great stepped stone, standing, drowned and lived beside.", "stone-sleepers xanmeer-age"),
    "root-canopy": ("Roots, trunks and crowns", "Homes grown in living root, hollow trunks and the tops of trees.", "root-folk sedge-wardens"),
    "lilmothiit": ("Fox-folk dens", "Low turf domes and the runs under them, and the lake people who built on top.", "lilmothiit lake-people"),
    "velothi": ("Velothi black stone", "Tall black houses with the family's dead under each.", "velothi thorn-dunmer"),
    "ayleid": ("Ayleid white stone", "White arches half buried, with the halls below, and what others cut and built against them.", "barsaebic orma gideon-frontier"),
    "wild-deep": ("Caves, sinkholes and cliffs", "The wild places under and between the others, and the peoples who live in them.", "mine-burners spray-folk sarpa"),
    "imperial-workings": ("Imperial forts, mines and prisons", "What the Empire built in the marsh, failing.", "empire"),
    "wreck-timber": ("Wrecks", "Ships as houses: beached, hung, upturned and cut open.", "smugglers"),
}



def run(*words, at=None, **env) -> int:
    print("+", " ".join(str(w) for w in words[:7]), flush=True)
    return subprocess.run([str(w) for w in words], cwd=at, env={**os.environ, "PATH": f"{Path(PY).parent}:{os.environ['PATH']}", **env}).returncode


def git(at: Path, *words) -> str:
    return subprocess.run(["git", "-C", str(at), *words], check=True, capture_output=True, text=True).stdout.strip()


def checkout(lane: str, latest: bool = False) -> Path:
    """The kit as it was when its export was made, with the explorer and the shared code of the kit repository's main, and the export in it."""
    city, at = f"show-{lane}", Path.home() / ".argonia/scratch/people-kits" / lane
    git(REPO, "fetch", "-q", "origin")
    try:
        made = json.loads(git(REPO, "show", f"origin/export/{city}:manifest.json"))["made_at"]
    except subprocess.CalledProcessError:
        raise SystemExit(f"origin/export/{city} is not there: the kit's session pushes it with `python tools/export.py push {city}`") from None
    away(at)
    at.parent.mkdir(parents=True, exist_ok=True)
    git(REPO, "worktree", "add", "-q", "--detach", str(at), "origin/main")
    branch = f"origin/kits/id-{lane}"
    git(at, "checkout", "-q", branch if latest else made, "--", f"cities/{city}")
    if not latest and (moved := git(REPO, "diff", "--name-only", made, branch, "--", f"cities/{city}/draft", f"cities/{city}/scenes.json").splitlines()):
        print(f"NOTE: {branch} has moved since its export was made at {made[:8]} ({len(moved)} files of its records): the page shows the export; --latest takes the branch's records with the export's models")
    if run(PY, "tools/export.py", "take", city, made, at=at):
        raise SystemExit("the export was not taken")
    if lost := unmade(at / "cities" / city / "draft"):
        raise SystemExit(f"{len(lost)} models its records place are not in the export, a new one is the session's to push: {', '.join(lost[:6])}")
    return at


def unmade(draft: Path) -> list:
    """The models the records of the rooms and the outside place that the export does not hold."""
    held = {f.stem.lower() for f in (draft / "Data/meshes").rglob("*.nif")}
    f = draft / "refs.jsonl"
    rows = [json.loads(q) for q in f.read_text().splitlines() if q.strip()] if f.exists() else []
    for g in draft.glob("rooms/*/room.json"):
        rows += json.loads(g.read_text()).get("refs") or []
    return sorted({n for r in rows if (n := r.get("mesh") or r.get("key") or "").startswith("ARG") and n.lower() not in held})


def away(at: Path) -> None:
    if at.exists():
        subprocess.run(["git", "-C", str(REPO), "worktree", "remove", "--force", str(at)], check=False)
        shutil.rmtree(at, ignore_errors=True)
        subprocess.run(["git", "-C", str(REPO), "worktree", "prune"], check=False)


def pack(files: list, to: Path) -> list:
    """Pictures one after another in one file, which the page fetches as he comes near them: where each begins, and its length."""
    rows, data = [], b""
    for f in files:
        b = f.read_bytes()
        if b[:2] != b"\xff\xd8":
            raise SystemExit(f"{f} is no JPEG")
        rows.append([len(data), len(b)])
        data += b
    if data:
        to.write_bytes(data)
    return rows


def named(scene: Path) -> None:
    """The scene's sheets, pictures one after another too, under a picture's name: the publisher refuses a picture called .bin."""
    f, said = scene / "sheets.bin", scene / "scene.json"
    if f.exists():
        f.rename(f.with_suffix(".webp" if f.read_bytes()[:4] == b"RIFF" else ".jpg"))
        said.write_text(said.read_text().replace('"sheets.bin"', f'"{next(scene.glob("sheets.*")).name}"'))


def thumbs(files: list, to: Path) -> None:
    """The pictures small, one under another in one file: the row he chooses from is there before the pictures are."""
    from PIL import Image, ImageOps
    strip = Image.new("RGB", (THUMB[0], THUMB[1] * len(files)))
    for n, f in enumerate(files):
        strip.paste(ImageOps.fit(Image.open(f).convert("RGB"), THUMB), (0, n * THUMB[1]))
    strip.save(to, quality=80)


def ours(scene: Path) -> list:
    """What a walk's files hold that is not our own: a file the explorer does not read, or a sheet that is neither of the
    kit's (argonia\\..., which are all an export may hold) nor of our stand-ins (explorer\\...)."""
    said = json.loads((scene / "scene.json").read_text())
    sheets = {m["sheet"] for m in said["materials"]} | set(said["sheets"])
    return sorted({f.name for f in scene.iterdir()} - WALK) + sorted(q for q in sheets if not q.lower().startswith(("argonia\\", "explorer\\")))


def add(lane: str, scenes: str = "", kit: Path | None = None, rooms: bool = True, latest: bool = False) -> int:
    city, own = f"show-{lane}", kit is None
    kit = kit or checkout(lane, latest)
    every = json.loads((kit / "cities" / city / "scenes.json").read_text())["scenes"]
    want = [s for s in every if (s["id"] in scenes.split(",") if scenes else s.get("review"))]
    if not want:
        raise SystemExit(f"no scene to show: {[s['id'] for s in every]}, and none of them is asked for or marked for review")
    heavy = Path.home() / ".argonia/bin/heavy"
    if run(*([heavy] if heavy.exists() else []), PY, "tools/explore.py", city, "--scenes", ",".join(s["id"] for s in want), "--pictures", "--walk", at=kit, HEAVY_NEED_MB="3300"):
        print("STOPPED: the scenes have faults, told above with their cures in docs/explorer.md of the kit repository; nothing went onto the page")
        return 1
    inside, real = sorted({r for s in want for r in s.get("rooms") or []}), {}
    if rooms and inside:
        run(PY, "-m", "tools.places.placing", "stills", city, city, "--kit", kit, "--rooms", ",".join(inside), at=ROOT)
        f = STILLS / city / "pictures/pictures.json"
        real = json.loads(f.read_text()) if f.exists() else {}
    dst, packed = STORE / f"{lane}.new", kit / "work/explore" / city
    shutil.rmtree(dst, ignore_errors=True)
    dst.mkdir(parents=True)
    out = []
    for s in want:
        shutil.copytree(packed / s["id"], dst / s["id"])
        if bad := ours(dst / s["id"]):
            raise SystemExit(f"{s['id']}: the walk's files hold what is not our own: {bad[:5]}")
        named(dst / s["id"])
        pics = [(v["name"], packed / "pictures" / f"{s['id']}-{n}.jpg", False) for n, v in enumerate(s["views"], 1)]
        pics = [p for p in pics if p[1].exists()]
        shutil.copy(pics[0][1], dst / f"first-{s['id']}.jpg")
        views = {v["name"] for v in s["views"]}
        held = [(p["name"], STILLS / city / "pictures" / p["file"], True) for r in s.get("rooms") or [] for p in real.get(r) or [] if p["name"] in views or p["name"] == "in the room"]
        where = pack([p[1] for p in pics], dst / f"pictures-{s['id']}.jpg"), pack([p[1] for p in held], dst / f"rooms-{s['id']}.jpg")
        thumbs([p[1] for p in [*pics, *held]], dst / f"thumbs-{s['id']}.jpg")
        out.append({k: s[k] for k in ("id", "title", "line", "peoples")} | {"pictures": [{"name": n, "real": r, "at": a} for (n, _, r), a in zip([*pics, *held], [*where[0], *where[1]], strict=True)]})
        if rooms and (none := [r for r in s.get("rooms") or [] if not real.get(r)]):
            print(f"{s['id']}: no picture with the game's own furniture of {', '.join(none)}")
    for f in (kit / "viewer/explorer").glob("*.js"):
        if f.name != "shoot.js":        # what draws the pictures here
            shutil.copy(f, dst)
    (dst / "kit.json").write_text(json.dumps({"scenes": out}, ensure_ascii=False, indent=1))
    shutil.rmtree(STORE / lane, ignore_errors=True)
    dst.rename(STORE / lane)
    if own:
        away(kit)
    if (tree := STILLS / city / "tree").exists():       # a checkout and models of its own: half a gigabyte a kit
        subprocess.run(["git", "-C", str(ROOT), "worktree", "remove", "--force", str(tree)], check=False)
        shutil.rmtree(STILLS / city, ignore_errors=True)
    return page(OUT)


def data(store: Path, out: Path) -> dict:
    who = {p["id"]: p for p in json.loads((ROOT / "newworld/sources/styles/identities.json").read_text())["peoples"]}
    kits, lane_of = [], {p: k for k, v in KITS.items() for p in v[2].split()}
    for lane, (name, line, peoples) in KITS.items():
        src = store / lane
        if not (src / "kit.json").exists():
            continue
        got, base = json.loads((src / "kit.json").read_text()), f"x/{lane}/"
        shutil.copytree(src, out / "x" / lane, ignore=shutil.ignore_patterns("kit.json"))
        scenes = [s | {"first": f"{base}first-{s['id']}.jpg", "thumbs": f"{base}thumbs-{s['id']}.jpg", "packs": [f"{base}pictures-{s['id']}.jpg", f"{base}rooms-{s['id']}.jpg"],
                       "size": round(sum(f.stat().st_size for f in (src / s["id"]).iterdir()) / 1e6)} for s in got["scenes"]]
        kits.append({"id": lane, "name": name, "line": line, "base": f"./{base}", "scenes": scenes, "peoples": [{"name": who[p]["name"], "idea": who[p]["idea"]} for p in peoples.split()]})
    done = {k["id"] for k in kits}
    names = [{"id": p["id"], "name": p["name"], "kit": lane_of[p["id"]] if lane_of[p["id"]] in done else None} for p in who.values()]
    n = sum(len(k["scenes"]) for k in kits)
    many = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
    return {"kits": kits, "peoples": names, "hero": kits[0]["scenes"][0]["first"] if kits else "",
            "lead": f"{many(n, 'finished scene')} from {many(len(kits), 'kit')}, of {len(KITS)} kits in all. When you walk about in 3D, the furniture and small things are plain stand-ins at their true size. "
                    "The game's own furniture is in the pictures that say so."}


def calls(out: Path, was: dict) -> list:
    """The publish calls that bring the published page from `was` ({file: hash}) to what `out` holds, the page itself last."""
    now = {str(f.relative_to(out)): f for f in sorted(out.rglob("*")) if f.is_file()}
    if big := [n for n, f in now.items() if f.stat().st_size > FILE_BYTES]:
        raise SystemExit(f"over 32 MB: {big}")
    new = [n for n, f in now.items() if n != "index.html" and was.get(n) != digest(f)]
    parts, size = [[]], 0
    for n in new:
        b = now[n].stat().st_size
        if parts[-1] and (size + b > CALL_BYTES or len(parts[-1]) >= CALL_FILES):
            parts.append([])
            size = 0
        parts[-1].append(n)
        size += b
    if size + now["index.html"].stat().st_size > CALL_BYTES or len(parts[-1]) >= CALL_FILES:
        parts.append([])
    parts[-1].append("index.html")
    return [{"files": [{"as": n, "path": str(now[n])} for n in p], "remove": sorted(set(was) - set(now)) if p is parts[-1] else []} for p in parts]


def digest(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def page(out: Path) -> int:
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    got = data(STORE, out)
    html = Path(__file__).with_suffix(".html").read_text()
    (out / "index.html").write_text(html.replace("/*DATA*/null", json.dumps(got, ensure_ascii=False).replace("<", "\\u003c")))
    f = STORE / "published.json"
    todo = calls(out, json.loads(f.read_text()) if f.exists() else {})
    listed = out.parent / f"{out.name}-publish.json"
    listed.write_text(json.dumps({"calls": todo}, indent=0))
    files = [f for f in out.rglob("*") if f.is_file()]
    print(got["lead"])
    print(f"{len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB; to publish: {len(todo)} calls, "
          + ", ".join(f"{len(c['files'])} files {sum(Path(q['path']).stat().st_size for q in c['files']) / 1e6:.0f} MB" for c in todo) + f"; {listed}")
    if len(files) > LIMIT:
        print("too many files for one page:", len(files), "of", LIMIT)
        return 1
    return 0


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("add", "page", "published", "drop"))
    ap.add_argument("kit", nargs="?", choices=sorted(KITS))
    ap.add_argument("--scenes", default="")
    ap.add_argument("--checkout", type=Path)
    ap.add_argument("--latest", action="store_true")
    ap.add_argument("--no-rooms", action="store_true")
    a = ap.parse_args(argv)
    if a.do in ("add", "drop") and not a.kit:
        ap.error("which kit?")
    if a.do == "add":
        return add(a.kit, a.scenes, a.checkout and a.checkout.resolve(), not a.no_rooms, a.latest)
    if a.do == "drop":
        shutil.rmtree(STORE / a.kit, ignore_errors=True)
    if a.do == "published":
        (STORE / "published.json").write_text(json.dumps({str(f.relative_to(OUT)): digest(f) for f in sorted(OUT.rglob("*")) if f.is_file()}, indent=0))
        return 0
    return page(OUT)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
