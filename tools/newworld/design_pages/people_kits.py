"""The review page of the kits for every people (issue 168): by kit and people, its scenes as they stand, each with its score, its pictures and a walk in 3D.

    ~/.argonia/venv/bin/python -m tools.newworld.design_pages.people_kits add <kit> [--scenes a,b] [--latest] [--checkout DIR] [--same-pictures] [--again a,b] [--whole]
        a kit whose export is pushed, onto the page, ready to publish: the export fetched and checked, its review scenes packed and walked
        through every door, and the page made again with the pictures it had. A scene that packs to the very bytes the page has is not
        walked again; one that was never on the page gets its first picture. --latest: its branch's records of today, with the export's
        models. DIR: a checkout that has the kit built already, used as it stands. --same-pictures: the 3D walk alone is made again,
        where the kit has not changed since its pictures were drawn. --again: of those, only the scenes named, which hold what has changed.
        --whole: every scene walked again and every picture owed.
    ... draw <kit> [--checkout DIR]   once that is published: the pictures that `add` left owed, of the views and rooms whose packed bytes
        changed and no others, the rooms with the game's own furniture too, and the page made again. Ends with 1 and the names
        where one could not be made: the page has the picture it had and still owes it.
    ... scores [kit]    the scores as the readers last left them on each kit's branch, and the page made again; nothing else is touched
    ... page [kit]      every page, or the one that kit is on, made again from what has been added
    ... published [--page people-kits-2]   after every call of a page's publish list went through: what the page holds now, so that the next list has only what changed
    ... drop <kit>      a kit off the page

A score is a reader's (docs/studies.md of the kit repository): the whole picture against the one it was made after, and beside it the mean of
its squares; both are to reach 95. A place read by more than one study has its latest reading, the lowest of those left together, and the
others under it. The 3D walk's own code is one copy for every kit, the kit repository's main (ARGONIA_VIEWER: a folder instead).

What was added waits in ~/.argonia/state/people-kits/<kit>. One artifact holds 256 MiB, so each kit stands on a private page of its own, the rows of
tools/newworld/note_pages.json with `kits` (slug, link and the kits on each); every page lists every kit and links to the others.
Each is out/newworld/<its page name>, and beside it <its page name>-publish.json: `slug` and `calls`, each the `files` and `remove` of one
publish_files call, the page itself in the last. A sheet that several scenes wear, byte for byte the same, is on the page once.

In the 3D walk the furniture, the containers and the loose things are the game's and the mods' own models (held_models.py makes the folder
that the explorer's packing takes them from). They are in ~/.argonia/state, out/ and these private artifacts and nowhere else: no such
model, sheet or picture goes into either repository. `add` refuses any sheet that is neither the kit's, the explorer's nor of that folder. What could
not be read stands as a grey block of its measured size; each scene's are counted in its scene.json (`held`) and told on the page.

The names and ideas of
the peoples are read from newworld/sources/styles/identities.json and KITS below. His notes are in the page's own database, collection
`notes`: `scene-<kit>-<scene>` and `kit-<kit>` ({note, verdict: up|down}), `spot-*` ({kit, scene, spot, note}; `deleted` ones are gone),
`done-<kit>` and `done` ({at}: he has submitted), read with db_list."""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STORE = Path.home() / ".argonia/state/people-kits"
OUT = ROOT / "out/newworld"
PAGES = Path(__file__).parents[1] / "note_pages.json"
REPO = Path(os.environ.get("ARGONIA_KIT_REPO", Path.home() / "codex-city-kit-builder"))
HELD = STORE / "held"                       # held_models.py
STILLS = Path.home() / ".argonia/scratch/kit-stills"
PY = str(Path.home() / ".argonia/venv/bin/python")
PAGE_BYTES = 250 << 20                      # an artifact holds 256 MiB in one version (measured, 30 December 2026)
LIMIT = 500                                 # files: an artifact holds 512
CALL_FILES, CALL_BYTES = 250, 60 << 20      # one publish call takes 256 files and 64 MiB
FILE_BYTES = 32 << 20
THUMB = (240, 135)
VIEWS = 12                                  # pictures of one scene in its designed light: MOST in the explorer's shoot.js
BAR = 95                                    # of a whole picture and of the mean of its squares: tools/closeup.py of the kit repository
VIEWER = ("explorer.js", "water.js")        # one copy for every kit
WALK = re.compile(r"scene\.json|world\.bin|(rooms|sheets)\d*\.bin")       # what the explorer reads of a scene
SHEETS_BYTES = 30_000_000                   # one file of sheets
WORTH = 1_500_000                           # bytes saved on a page that make a file of its own for the sheets some scenes have in common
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
    "imperial-above": ("Imperial towers, forts and streets", "What the Empire built above the marsh, and who has moved in since.", "empire"),
    "imperial-workings": ("Imperial forts, mines and prisons", "What the Empire built in the marsh, failing.", "empire"),
    "wreck-timber": ("Wrecks", "Ships as houses: beached, hung, upturned and cut open.", "smugglers"),
}
NUMBER = {12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen"}[len(KITS)]



def run(*words, at=None, **env) -> int:
    print("+", " ".join(str(w) for w in words[:7]), flush=True)
    return subprocess.run([str(w) for w in words], cwd=at, env={**os.environ, "PATH": f"{Path(PY).parent}:{os.environ['PATH']}", **env}).returncode


def git(at: Path, *words) -> str:
    return subprocess.run(["git", "-C", str(at), *words], check=True, capture_output=True, text=True).stdout.strip()


def fetched() -> None:
    """The kit repository as it is now. Another lane's fetch at the same moment holds the lock on a branch: then once more."""
    for last in (False, False, True):
        try:
            git(REPO, "fetch", "-q", "origin")
            return
        except subprocess.CalledProcessError as e:
            if last:
                raise SystemExit(f"the kit repository could not be fetched: {e.stderr.strip()}") from None
            time.sleep(5)


def checkout(lane: str, latest: bool = False) -> Path:
    """The kit as it was when its export was made, with the explorer and the shared code of the kit repository's main, and the export in it."""
    city, at = f"show-{lane}", CHECKOUTS / lane
    fetched()
    try:
        made = json.loads(git(REPO, "show", f"origin/export/{city}:manifest.json"))["made_at"]
    except subprocess.CalledProcessError:
        raise SystemExit(f"origin/export/{city} is not there: the kit's session pushes it with `python tools/export.py push {city}`") from None
    away(at)
    at.parent.mkdir(parents=True, exist_ok=True)
    git(REPO, "worktree", "add", "-q", "--detach", str(at), "origin/main")
    branch = f"origin/kits/id-{lane}"
    git(at, "checkout", "-q", branch if latest else made, "--", f"cities/{city}")
    if things := [f for f in git(REPO, "ls-tree", "-r", "--name-only", branch if latest else made, "kits").splitlines() if f.endswith("/items.json")]:
        git(at, "checkout", "-q", branch if latest else made, "--", *things)          # the loose things its kits made themselves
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


CHECKOUTS = Path.home() / ".argonia/scratch/people-kits"      # the checkouts this tool makes, and the only ones it takes away


def away(at: Path) -> None:
    if at.resolve().parent != CHECKOUTS.resolve():
        raise SystemExit(f"{at} is no checkout of this tool's own, which lie in {CHECKOUTS}: nothing is taken away")
    if at.exists():
        subprocess.run(["git", "-C", str(REPO), "worktree", "remove", "--force", str(at)], check=False)
        shutil.rmtree(at, ignore_errors=True)
        subprocess.run(["git", "-C", str(REPO), "worktree", "prune"], check=False)


def readings(lane: str, places: list, at: Path | None = None) -> dict:
    """{scene or room: {score, detail, read, other}} as its kit's branch has it (or the checkout `at`): `score` is the whole picture's,
    `detail` the mean of the squares that count. A verdict with no reading behind it gives no score."""
    repo, ref, d = at or REPO, "HEAD" if at else f"origin/kits/id-{lane}", f"docs/identities/{lane}/studies"
    try:
        rows = json.loads(git(repo, "show", f"{ref}:{d}/studies.json"))
    except subprocess.CalledProcessError:
        print(f"{lane}: no list of studies at {ref}, so nothing of it has a score")
        return {}
    got = {}
    for row in rows:
        if not row.get("close"):
            continue
        try:
            said = json.loads(git(repo, "show", f"{ref}:{d}/{row['close']}"))
        except subprocess.CalledProcessError:
            continue
        if (whole := (said.get("whole") or {}).get("score")) is None:
            continue
        parts = [q["score"] for q in said.get("squares") or [] if q.get("score") is not None]
        read = git(repo, "log", "-1", "--format=%cI", ref, "--", f"{d}/{row['close']}")
        for name in row["of"]:
            place, part = whose(name, places)
            if place:
                got.setdefault(place, []).append({"score": round(whole), "detail": round(sum(parts) / len(parts)) if parts else None, "read": read, "part": part})
            else:
                print(f"{lane}: `{name}` was read ({whole}) and is no scene or room on the page")
    out = {}
    for place, had in got.items():
        had.sort(key=lambda q: (not q["part"], q["read"], -q["score"]))        # last: the place itself before a part of it, the latest, the lowest
        out[place] = had[-1] | {"other": had[-2::-1]}
    return out


def studied(at: Path, lane: str) -> bool:
    """Whether a checkout holds its kit's studies: one taken from an export does not, and its scores are its branch's."""
    return not subprocess.run(["git", "-C", str(at), "cat-file", "-e", f"HEAD:docs/identities/{lane}/studies/studies.json"], capture_output=True).returncode


def compared(lane: str, s: dict, to: Path) -> list:
    """The view each score of a scene and its rooms is of: our half, the right one, of the pair on the kit's branch that was read
    beside its study. [(name, file, False, room)], the scene's own first."""
    from PIL import Image
    ref, at, places = f"origin/kits/id-{lane}", f"cities/show-{lane}/progress/pairs", [s["id"], *(s.get("rooms") or [])]
    try:
        have = set(git(REPO, "ls-tree", "--name-only", ref, f"{at}/").splitlines())
        rows = json.loads(git(REPO, "show", f"{ref}:docs/identities/{lane}/studies/studies.json"))
    except subprocess.CalledProcessError:
        return []
    out, seen = [], set()
    for r in rows:
        f = next((q for n in (r.get("picture", ""), *r["of"], r.get("close") or "") if n and (q := f"{at}/{Path(n).stem}.jpg") in have), None)
        place = next((q for q, _ in (whose(n, places) for n in r["of"]) if q), "")
        if not f or not place or f in seen:
            continue
        seen.add(f)
        raw = subprocess.run(["git", "-C", str(REPO), "show", f"{ref}:{f}"], check=True, capture_output=True).stdout
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        wide = min(im.width // 2, round(im.height * 16 / 9))
        im.crop((im.width - wide, 0, im.width, im.height)).save(g := to / f"{s['id']}-of-{Path(f).stem}.jpg", quality=92, subsampling=0)
        out.append(("the view its score is of" if r.get("close") else "the view set beside its study", g, False, None if place == s["id"] else place))
    return sorted(out, key=lambda q: q[3] is not None)


def whose(name: str, places: list) -> tuple:
    """The place a study is of, and the part of it: `KiteHall - the school` is the school in KiteHall."""
    if name in places:
        return name, ""
    for p in sorted(places, key=len, reverse=True):
        if name.startswith((f"{p} - ", f"{p}-")):
            return p, name[len(p):].strip(" -")
    return "", ""


def passes(q: dict | None) -> bool:
    return bool(q) and all(v is None or v >= BAR for r in (q, *q.get("other", [])) for v in (r["score"], r["detail"]))


def places_of(src: Path) -> list:
    """The scenes and rooms of a kit in the store."""
    out = []
    for s in json.loads((src / "kit.json").read_text())["scenes"]:
        out += [s["id"], *json.loads((src / s["id"] / "scene.json").read_text())["rooms"]]
    return out


def scores(lanes: list) -> None:
    fetched()
    for lane in lanes:
        if (STORE / lane / "kit.json").exists():
            keep(STORE / lane, readings(lane, places_of(STORE / lane)))


def keep(src: Path, got: dict) -> None:
    (src / "scores.json").write_text(json.dumps(got, ensure_ascii=False, indent=1))


def viewer(to: Path) -> None:
    """The walk's own code, as the kit repository's main has it; what was fetched last where the repository is not here."""
    own, kept = os.environ.get("ARGONIA_VIEWER"), STORE / "viewer"
    kept.mkdir(parents=True, exist_ok=True)
    for n in VIEWER:
        if own:
            shutil.copy(Path(own) / n, to / n)
            continue
        got = subprocess.run(["git", "-C", str(REPO), "show", f"origin/main:viewer/explorer/{n}"], capture_output=True, check=False)
        if got.returncode == 0:
            (kept / n).write_bytes(got.stdout)
        shutil.copy(kept / n, to / n)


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


def print_of(scene: Path) -> str:
    """What a packed scene comes to, whatever its sheets' files are called and whenever they were written."""
    said = (scene / "scene.json").read_text()
    row, h = json.loads(said), hashlib.sha1(re.sub(r'"(sheets\d*)\.(webp|jpg)"', r'"\1.bin"', said).encode())
    for f in sorted(f for f in scene.iterdir() if f.name != "scene.json"):
        b = bytearray(f.read_bytes())
        for q in [row["world"], *row["rooms"].values()]:
            if q["file"] == f.name:
                b[q["at"] + 4:q["at"] + 8] = bytes(4)          # when it was packed
        h.update(b)
    return h.hexdigest()


def unpacked(shown: Path, s: dict, to: Path) -> list:
    """The pictures of a scene of the page as files again: [(name, file, real, room)]."""
    to.mkdir(parents=True, exist_ok=True)
    out = []
    for n, p in enumerate(s["pictures"]):
        at, size = p["at"]
        with (shown / f"{'rooms' if p['real'] else 'pictures'}-{s['id']}.jpg").open("rb") as f:
            f.seek(at)
            (g := to / f"{s['id']}-was-{n}.jpg").write_bytes(f.read(size))
        out.append((p["name"], g, p["real"], p.get("room")))
    return out


def named(scene: Path) -> None:
    """The scene's sheets, pictures one after another too, under a picture's name: the publisher refuses a picture called .bin."""
    said = scene / "scene.json"
    for f in sorted(scene.glob("sheets*.bin")):
        to = f.with_suffix(".webp" if f.read_bytes()[:4] == b"RIFF" else ".jpg")
        f.rename(to)
        said.write_text(said.read_text().replace(f'"{f.name}"', f'"{to.name}"'))


def thumbs(files: list, to: Path) -> None:
    """The pictures small, one under another in one file: the row he chooses from is there before the pictures are."""
    from PIL import Image, ImageOps
    strip = Image.new("RGB", (THUMB[0], THUMB[1] * len(files)))
    for n, f in enumerate(files):
        strip.paste(ImageOps.fit(Image.open(f).convert("RGB"), THUMB), (0, n * THUMB[1]))
    strip.save(to, quality=80)


def ours(scene: Path, held: set = frozenset()) -> list:
    """What a walk's files hold that has no place there: a file the explorer does not read, or a sheet that is neither of the
    kit's (argonia\\..., which are all an export may hold) nor of our stand-ins (explorer\\...) nor one of `held`, the
    sheets of the library this very scene was packed with."""
    said = json.loads((scene / "scene.json").read_text())
    sheets = {m["sheet"] for m in said["materials"]} | set(said["sheets"])
    return sorted(f.name for f in scene.iterdir() if not WALK.fullmatch(f.name)) + sorted(q for q in sheets if q not in held and not q.lower().startswith(("argonia\\", "explorer\\")))


def parts_of(scene: Path) -> dict:
    """What the world of a packed scene ("") and each of its rooms come to, wherever the files and the order of the sheets have moved them."""
    said = json.loads((scene / "scene.json").read_text())
    whole, looks, out = {}, [], {}
    for f in scene.iterdir():
        if f.name != "scene.json":
            whole[f.name.split(".")[0]] = f.read_bytes()
    for m in said["materials"]:
        h = hashlib.sha1(json.dumps(m, sort_keys=True).encode())
        for _, (f, at, n, *_rest) in sorted((said["sheets"].get(m["sheet"]) or {}).items()):
            h.update(whole[f.split(".")[0]][at:at + n])
        looks.append(h.hexdigest())
    for name, q in [("", said["world"]), *said["rooms"].items()]:
        row = {k: v for k, v in q.items() if k not in ("file", "at", "bytes")} | {"meshes": [m | {"m": looks[m["m"]]} for m in q["meshes"]]}
        block = bytearray(whole[q["file"].split(".")[0]][q["at"]:q["at"] + q["bytes"]])
        block[4:8] = bytes(4)          # when it was packed
        out[name] = hashlib.sha1(json.dumps([row, None if name else said.get("hour")], sort_keys=True).encode() + block).hexdigest()
    return out


def changed(new: Path, old: Path | None) -> dict:
    """The pictures of a scene that no longer show it: {views: [numbers from 1], rooms: [names]}. Without `old`, all of them."""
    now, had = parts_of(new), parts_of(old) if old else {}
    seen = {v["name"]: v for v in json.loads((old / "scene.json").read_text())["views"]} if old else {}
    views = json.loads((new / "scene.json").read_text())["views"]
    other = lambda r: now.get(r or "") != had.get(r or "")
    eye = {v.get("room") for v in views if seen.get(v["name"]) != v}
    return {"views": [n for n, v in enumerate(views[:VIEWS], 1) if other(v.get("room")) or seen.get(v["name"]) != v], "rooms": [r for r in now if r and (other(r) or r in eye)]}


def pictures(s: dict, was: list, drawn: dict, pairs: list, real: dict, city: str) -> list:
    """A scene's pictures in the page's order: a new one where it is drawn, else the one the page had of that view or room."""
    out, names = [], {v["name"] for v in s["views"]}
    for n, v in enumerate(s["views"][:VIEWS], 1):
        got = (v["name"], drawn[n], False, v.get("room")) if n in drawn else next((p for p in was if not p[2] and p[0] == v["name"]), None)
        out += [got] if got else []
    out += pairs
    for r in s.get("rooms") or []:
        new = [(p["name"], STILLS / city / "pictures" / p["file"], True, r) for p in real.get(r) or [] if p["name"] in names or p["name"] == "in the room"]
        out += new or [p for p in was if p[2] and p[3] == r]
    return out


def written(lane: str, s: dict, pics: list, dst: Path) -> list:
    """The pictures of a scene into the page's files; the rows that find them again."""
    if not pics:
        raise SystemExit(f"{s['id']}: not one picture of it could be made, and the page shows none without: nothing went onto the page")
    shutil.copy(pics[0][1], dst / f"first-{s['id']}.jpg")
    pics = [p for p in pics if not p[2]] + [p for p in pics if p[2]]
    sets = [[p[1] for p in pics if p[2] is real] for real in (False, True)]
    at = pack(sets[0], dst / f"pictures-{s['id']}.jpg") + pack(sets[1], dst / f"rooms-{s['id']}.jpg")
    thumbs([p[1] for p in pics], dst / f"thumbs-{s['id']}.jpg")
    return [{"name": n, "real": r, "room": w, "at": a} for (n, _, r, w), a in zip(pics, at, strict=True)]


def explorer(kit: Path, city: str, out: Path, ids: list, *how) -> int:
    heavy, tree = Path.home() / ".argonia/bin/heavy", os.environ.get("ARGONIA_EXPLORER", kit)
    return run(*([heavy] if heavy.exists() else []), PY, Path(tree) / "tools/explore.py", city, "--folder", kit / "cities" / city, "--out", out,
               "--library", HELD / city, "--scenes", ",".join(ids), *how, at=kit, HEAVY_NEED_MB="3300")


def add(lane: str, scenes: str = "", kit: Path | None = None, latest: bool = False, same: bool = False, again: str = "", whole: bool = False) -> int:
    city, own = f"show-{lane}", kit is None
    kit = kit or checkout(lane, latest)
    every = json.loads((kit / "cities" / city / "scenes.json").read_text())["scenes"]
    want = [s for s in every if not scenes or s["id"] in scenes.split(",")]           # every scene as it stands, finished or not
    if not want:
        raise SystemExit(f"no scene to show: there are {[s['id'] for s in every]}")
    was = json.loads(f.read_text()) if (f := STORE / lane / "kit.json").exists() else {}
    on, pin = {s["id"]: s for s in was.get("scenes", []) if s.get("pictures")}, git(REPO, "rev-parse", f"origin/export/{city}") if own else git(kit, "rev-parse", "HEAD")
    if same and was.get("pin", pin) != pin:
        raise SystemExit(f"{lane} has changed since its pictures were drawn ({was['pin'][:9]}, now {pin[:9]}): add it without --same-pictures")
    if same and (new := [s["id"] for s in want if s["id"] not in on]):
        raise SystemExit(f"no pictures on the page of {', '.join(new)}: add the kit without --same-pictures")
    redo = [s["id"] for s in want if not again or s["id"] in again.split(",")]
    if again and (not same or len(redo) != len(again.split(","))):
        raise SystemExit(f"--again takes scenes that are on the page already, and goes with --same-pictures: {[s['id'] for s in want]}")
    heavy, lib = Path.home() / ".argonia/bin/heavy", HELD / city
    if run(*([heavy] if heavy.exists() else []), PY, "-m", "tools.newworld.design_pages.held_models", kit, city, at=ROOT, HEAVY_NEED_MB="1200"):
        raise SystemExit("the game's own furniture could not be read")
    packed, shown = kit / "work/explore" / city, STORE / lane
    bad = explorer(kit, city, packed, redo)
    moved = redo if same or whole else [i for i in redo if i not in on or print_of(packed / i) != print_of(shown / i)]
    if left := [i for i in redo if i not in moved]:
        print(f"as they were, to the byte, and not drawn or walked again: {', '.join(left)}")
    if bad or moved and explorer(kit, city, packed, moved, "--drawn", "--walk"):
        print("STOPPED: the scenes have faults, told above with their cures in docs/explorer.md of the kit repository; nothing went onto the page")
        return 1
    if (new := [i for i in moved if i not in on]) and explorer(kit, city, packed, new, "--drawn", "--pictures", "--views", ",".join(f"{i}:1" for i in new)):
        print("NOTE: told above of a first picture; the scene goes onto the page with it")
    dst = STORE / f"{lane}.new"
    shutil.rmtree(dst, ignore_errors=True)
    dst.mkdir(parents=True)
    out, known = [], set(json.loads((lib / "index.json").read_text())["sheets"])
    for s in want:
        i = s["id"]
        shutil.copytree((packed if i in redo else shown) / i, dst / i)
        if i in redo:
            if bad := ours(dst / i, known):
                raise SystemExit(f"{i}: the walk's files hold what is not our own: {bad[:5]}")
            named(dst / i)
        row = {k: s[k] for k in ("id", "title", "line", "peoples")}
        if same:
            for f in shown.glob(f"*-{i}.jpg"):
                shutil.copy(f, dst / f.name)
            out.append(on[i] | row)
            continue
        owed = changed(packed / i, None if whole or i not in on else shown / i)
        first = {1: f} if i not in on and (f := packed / "pictures" / f"{i}-1.jpg").exists() else {}
        before = on.get(i, {}).get("owed") or {"views": [], "rooms": []}
        names = {v["name"] for v in before["views"]}
        due = {"views": [{"name": v["name"]} for n, v in enumerate(s["views"][:VIEWS], 1) if n not in first and (n in owed["views"] or v["name"] in names)],
               "rooms": [r for r in s.get("rooms") or [] if r in owed["rooms"] or r in before["rooms"]]}
        had = unpacked(shown, on[i], packed / "had") if i in on else []
        out.append(row | {"pictures": written(lane, s, pictures(s, had, first, compared(lane, s, packed / "had" if had else packed), {}, city), dst)} | ({"owed": due} if any(due.values()) else {}))
    (dst / "kit.json").write_text(json.dumps({"scenes": out, "pin": pin}, ensure_ascii=False, indent=1))
    keep(dst, readings(lane, places_of(dst), kit if not own and studied(kit, lane) else None))
    shutil.rmtree(shown, ignore_errors=True)
    dst.rename(shown)
    if n := sum(len(v) for s in out for v in (s.get("owed") or {}).values()):
        (kit / "work/of-the-page").write_text(pin)
        shutil.rmtree(packed)          # the store has it, and the checkout waits for its drawing
        print(f"{n} views and rooms have a picture to be drawn, when the page is published: people_kits draw {lane}")
    elif own:
        away(kit)
    return page(OUT, lane)


def draw(lane: str, kit: Path | None = None) -> int:
    """The pictures a kit's page owes, and no others, drawn from what the page already has; a room whose picture cannot be made keeps the one it had."""
    city, shown, own = f"show-{lane}", STORE / lane, kit is None
    said = json.loads((shown / "kit.json").read_text())
    due = {s["id"]: s["owed"] for s in said["scenes"] if s.get("owed")}
    if not due:
        print(f"{lane}: no picture is owed")
        return 0
    kit = kit or CHECKOUTS / lane
    if own:
        fetched()
        if (pin := git(REPO, "rev-parse", f"origin/export/{city}")) != said["pin"]:
            raise SystemExit(f"{lane} has a newer export, {pin[:9]}: add it first, and only what it leaves owed is drawn")
    if own and not ((f := kit / "work/of-the-page").exists() and f.read_text() == pin):
        kit = checkout(lane)
        (kit / "work/of-the-page").write_text(pin)
    rows = {s["id"]: s for s in json.loads((kit / "cities" / city / "scenes.json").read_text())["scenes"]}
    at = kit / "work/drawn"
    shutil.rmtree(at, ignore_errors=True)
    at.mkdir(parents=True)
    numbers = {i: [n for n, v in enumerate(rows[i]["views"][:VIEWS], 1) if v["name"] in {q["name"] for q in d["views"]}] for i, d in due.items()}
    for i in due:
        (at / i).symlink_to(shown / i)
    wrong = 0
    for i in (i for i in due if numbers[i]):            # a scene at a time: another kit's walk, which its page waits for, goes in between
        wrong |= explorer(kit, city, at, [i], "--drawn", "--pictures", "--views", ",".join(f"{i}:{n}" for n in numbers[i]))
    real, inside = {}, sorted({r for d in due.values() for r in d["rooms"]})
    if inside:
        run(PY, "-m", "tools.places.placing", "stills", city, city, "--kit", kit, "--rooms", ",".join(inside), at=ROOT)
        f = STILLS / city / "pictures/pictures.json"
        real = {r: q for r, q in (json.loads(f.read_text()) if f.exists() else {}).items() if r in inside}
    if json.loads((shown / "kit.json").read_text())["pin"] != said["pin"]:
        raise SystemExit(f"{lane} was added again while its pictures were drawn: these are of the one before, and none is taken")
    lost = []
    for s in said["scenes"]:
        if s["id"] in due:
            i, d = s["id"], due[s["id"]]
            drawn = {n: f for n in numbers[i] if (f := at / "pictures" / f"{i}-{n}.jpg").exists()}
            had = unpacked(shown, s, at / "had")
            s["pictures"] = written(lane, rows[i], pictures(rows[i], had, drawn, compared(lane, rows[i], at / "had"), real, city), shown)
            left = {"views": [{"name": rows[i]["views"][n - 1]["name"]} for n in numbers[i] if n not in drawn], "rooms": [r for r in d["rooms"] if not real.get(r)]}
            lost += [f"{i}: {v['name']}" for v in left["views"]] + left["rooms"]
            s.pop("owed")
            if any(left.values()):
                s["owed"] = left
    (shown / "kit.json").write_text(json.dumps(said, ensure_ascii=False, indent=1))
    if (tree := STILLS / city / "tree").exists():       # a checkout and models of its own: half a gigabyte a kit
        subprocess.run(["git", "-C", str(ROOT), "worktree", "remove", "--force", str(tree)], check=False)
        shutil.rmtree(STILLS / city, ignore_errors=True)
    made = page(OUT, lane)
    if lost:
        print(f"NOT DRAWN, each told above with its reason; the page has the pictures it had, and still owes these: {', '.join(lost)}")
    elif own:
        away(kit)
    return int(bool(lost or wrong or made))


def scored(src: Path, s: dict, had: dict) -> dict:
    """A scene of the page with its score and each of its rooms', and with every picture the place it is of."""
    said = json.loads((src / s["id"] / "scene.json").read_text())
    rooms, seen = said["rooms"], {v["name"]: v.get("room") for v in said["views"]}
    rows = [{"id": i, "title": t, "room": i != s["id"], **{k: had[i][k] for k in ("score", "detail", "other") if i in had}, "pass": passes(had.get(i))}
            for i, t in [(s["id"], s["title"]), *((k, r.get("title") or k) for k, r in rooms.items())]]
    held = said.get("held") or {"real": {}, "plain": {}}
    alone = next(iter(rooms)) if len(rooms) == 1 else None
    of = lambda p: p.get("room") or seen.get(p["name"]) or (alone if p["real"] else None) or (None if p["real"] else s["id"])
    return s | {"places": rows, "held": sum(held["real"].values()), "blocks": held["plain"], "owed": sum(len(v) for v in (s.get("owed") or {}).values()), "pictures": [{k: v for k, v in p.items() if k != "room"} | {"of": of(p)} for p in s["pictures"]]}


def pages() -> list:
    return [q for q in json.loads(PAGES.read_text())["pages"] if q.get("kits")]


def share(x: Path) -> dict:
    """The sheets that are the same in several scenes of a page once, in a file for each set of scenes that wears them; what a set has in
    common that is too little for a file of its own stays with each scene. {kit/scene: bytes to load}."""
    says, blobs, worn = {str(f.parent.relative_to(x)): json.loads(f.read_text()) for f in sorted(x.glob("*/*/scene.json"))}, {}, {}
    for scene, said in says.items():
        whole = {}
        for sheet in said["sheets"].values():
            for part in sheet.values():
                if part[0] not in whole:
                    whole[part[0]] = (x / scene / part[0]).read_bytes()
                b = whole[part[0]][part[1]:part[1] + part[2]]
                k = hashlib.sha256(b).hexdigest()
                blobs[k] = b
                worn.setdefault(k, set()).add(scene)
                part[:] = [k, *part[1:]]
        for n in whole:
            (x / scene / n).unlink()
    sets, own = {}, {scene: [] for scene in says}
    for k in blobs:
        sets.setdefault(tuple(sorted(worn[k])), []).append(k)
    files = []
    for n, (group, ks) in enumerate(sorted(sets.items()), 1):
        if (len(group) - 1) * sum(len(blobs[k]) for k in ks) >= WORTH:
            files.append((f"sheets-{n}", group, ks))
        else:
            for scene in group:
                own[scene] += ks
    files += [(f"{scene}/sheets", (scene,), ks) for scene, ks in own.items() if ks]
    where, size = {}, dict.fromkeys(says, 0)
    for stem, group, ks in files:
        parts = [[]]
        for k in ks:
            if parts[-1] and sum(len(blobs[q]) for q in parts[-1]) + len(blobs[k]) > SHEETS_BYTES:
                parts.append([])
            parts[-1].append(k)
        for n, part in enumerate(parts):
            data, at = b"".join(blobs[k] for k in part), 0
            name = f"{stem}{f'-{n + 1}' if n else ''}.{'webp' if data[:4] == b'RIFF' else 'jpg'}"
            (x / name).write_bytes(data)
            for k in part:
                for scene in group:
                    where[scene, k] = (f"../../{name}" if stem.startswith("sheets-") else Path(name).name, at)
                at += len(blobs[k])
            for scene in group:
                size[scene] += len(data)
    for scene, said in says.items():
        for sheet in said["sheets"].values():
            for part in sheet.values():
                part[:2] = where[scene, part[0]]
        (x / scene / "scene.json").write_text(json.dumps(said, ensure_ascii=False, separators=(",", ":")))
        size[scene] += sum(f.stat().st_size for f in (x / scene).iterdir() if not f.name.startswith("sheets"))
    return size


def data(store: Path, out: Path, here: dict | None = None) -> dict:
    """What a page shows: the kits of its row whole, every other kit by its name, how many of it pass, and where it is."""
    who = {p["id"]: p for p in json.loads((ROOT / "newworld/sources/styles/identities.json").read_text())["peoples"]}
    kits, every, lane_of = [], [], {p: k for k, v in reversed(KITS.items()) for p in v[2].split()}        # of two kits for one people, the first
    on, link = (here["kits"] if here else list(KITS)), {k: q.get("link") for q in (pages() if here else []) for k in q["kits"]}
    for lane, (name, line, peoples) in KITS.items():
        src = store / lane
        if not (src / "kit.json").exists():
            every.append({"id": lane, "name": name})
            continue
        got, base = json.loads((src / "kit.json").read_text()), f"x/{lane}/"
        had = json.loads((src / "scores.json").read_text()) if (src / "scores.json").exists() else {}
        scenes = [scored(src, s, had) for s in got["scenes"]]
        rows = [p for s in scenes for p in s["places"]]
        every.append({"id": lane, "name": name, "of": len(rows), "pass": sum(p["pass"] for p in rows), "href": f"#kit-{lane}" if lane in on else f"{link[lane]}#kit-{lane}" if link.get(lane) else None})
        if lane not in on:
            continue
        shutil.copytree(src, out / "x" / lane, ignore=shutil.ignore_patterns("*.js", "kit.json", "scores.json"))
        scenes = [s | {"first": f"{base}first-{s['id']}.jpg", "thumbs": f"{base}thumbs-{s['id']}.jpg", "packs": [f"{base}pictures-{s['id']}.jpg", f"{base}rooms-{s['id']}.jpg"]} for s in scenes]
        kits.append({"id": lane, "name": name, "line": line, "base": f"./{base}", "scenes": scenes, "peoples": [{"name": who[p]["name"], "idea": who[p]["idea"]} for p in peoples.split()]})
    at = {q["id"]: q.get("href") for q in every}
    names = [{"id": p["id"], "name": p["name"], "kit": lane_of[p["id"]] if at[lane_of[p["id"]]] else None, "href": at[lane_of[p["id"]]]} for p in who.values()]
    size = share(out / "x") if kits else {}
    for k in kits:
        for s in k["scenes"]:
            s["size"] = round(size[f"{k['id']}/{s['id']}"] / 1e6)
    viewer(out / "x")
    first = next((k for k in here["kits"] if (store / k / "kit.json").exists()), None) if here else None
    hero = next((k["scenes"][0]["first"] for k in kits if k["scenes"] and first in (k["id"], None)), "")
    return {"kits": sorted(kits, key=lambda k: on.index(k["id"])), "peoples": names, "every": every, "bar": BAR, "hero": hero, "lead": standing(every)}


def standing(every: list) -> str:
    """How things stand, in one paragraph, over all the pages."""
    up = [k for k in every if k.get("of")]
    whole, n = sum(k["pass"] == k["of"] for k in up), sum(k["pass"] for k in up)
    here = f"All {NUMBER} kits are here" if len(up) == len(KITS) else f"{len(up)} of the {NUMBER} kits {'is' if len(up) == 1 else 'are'} here"
    return (f"{here}, as {'it stands' if len(up) == 1 else 'they stand'} now. {'None' if not whole else whole} of them {'is' if whole < 2 else 'are'} finished. "
            f"There are {sum(k['of'] for k in up)} scenes and rooms, and {n or 'none'} of them pass so far.")


def calls(out: Path, was: dict) -> list:
    """The publish calls that bring the published page from `was` ({file: hash}) to what `out` holds, the page itself last. What goes is taken
    away first: old and new together can be more than a version holds."""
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
    return [{"files": [{"as": n, "path": str(now[n])} for n in p], "remove": sorted(set(was) - set(now)) if p is parts[0] else []} for p in parts]


def digest(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def page(out: Path, lane: str | None = None) -> int:
    """Every page, or the one that has the kit `lane`."""
    return max([one(out / q["page"], q) for q in pages() if not lane or lane in q["kits"]], default=0)


def noted(q: dict) -> Path:
    return STORE / f"published-{q['page']}.json"


def one(out: Path, here: dict) -> int:
    if out.is_symlink():            # a lane's tree sees the main tree's by a link
        out.unlink()
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    got = data(STORE, out, here)
    title = "The kits of Black Marsh: " + "; ".join(k["name"] for k in got["kits"])
    html = Path(__file__).with_suffix(".html").read_text().replace("<title>The kits of Black Marsh</title>", f"<title>{title}</title>").replace("The twelve kits", f"The {NUMBER} kits")
    (out / "index.html").write_text(html.replace("/*DATA*/null", json.dumps(got, ensure_ascii=False).replace("<", "\\u003c")))
    f = noted(here)
    todo = calls(out, json.loads(f.read_text()) if f.exists() else {})
    listed = out.parent / f"{out.name}-publish.json"
    listed.unlink(missing_ok=True)
    listed.write_text(json.dumps({"slug": here.get("slug"), "title": title, "calls": todo}, indent=0))
    files = [f for f in out.rglob("*") if f.is_file()]
    size = sum(f.stat().st_size for f in files)
    print(f"{here['page']}: {', '.join(k['id'] for k in got['kits'])}. {got['lead']}")
    print(f"{len(files)} files, {size / (1 << 20):.0f} MiB; to publish: {len(todo)} calls, "
          + ", ".join(f"{len(c['files'])} files {sum(Path(q['path']).stat().st_size for q in c['files']) / 1e6:.0f} MB" for c in todo) + f"; {listed}")
    if len(files) > LIMIT or size > PAGE_BYTES:
        print(f"too much for one page: {len(files)} files of {LIMIT}, {size >> 20} MiB of {PAGE_BYTES >> 20}: move a kit to another row of {PAGES.name}")
        return 1
    return 0


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("add", "draw", "scores", "page", "published", "drop"))
    ap.add_argument("kit", nargs="?", choices=sorted(KITS))
    ap.add_argument("--scenes", default="")
    ap.add_argument("--checkout", type=Path)
    ap.add_argument("--latest", action="store_true")
    ap.add_argument("--same-pictures", action="store_true")
    ap.add_argument("--again", default="")
    ap.add_argument("--whole", action="store_true")
    ap.add_argument("--page", help="published: the page whose calls went through")
    a = ap.parse_args(argv)
    if a.do in ("add", "draw", "drop") and not a.kit:
        ap.error("which kit?")
    if a.do == "add":
        return add(a.kit, a.scenes, a.checkout and a.checkout.resolve(), a.latest, a.same_pictures, a.again, a.whole)
    if a.do == "draw":
        return draw(a.kit, a.checkout and a.checkout.resolve())
    if a.do == "scores":
        scores([a.kit] if a.kit else list(KITS))
    if a.do == "drop":
        shutil.rmtree(STORE / a.kit, ignore_errors=True)
    if a.do == "published":
        q = next((q for q in pages() if q["page"] == a.page), None) or ap.error(f"--page is one of {[q['page'] for q in pages()]}")
        out = OUT / q["page"]
        noted(q).write_text(json.dumps({str(f.relative_to(out)): digest(f) for f in sorted(out.rglob("*")) if f.is_file()}, indent=0))
        return 0
    return page(OUT, a.kit)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
