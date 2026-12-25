"""A place's in-game walk faults: one row per fault, and a re-check is one still from the spot it was seen from.

    python3 -m tools.ingame.faults add <place> --still N [--also M ...] [--tile r1c2] --what "..." --origin regression|missed|new-scope
                                     --origin-evidence "..." [--owner-item 118.36] [--check ID]
    python3 -m tools.ingame.faults list <place> [--state open|cured|seen|reopened|not-a-fault]
    python3 -m tools.ingame.faults state <place> <id> cured --note "..."         (the place agent, after its change)
    python3 -m tools.ingame.faults state <place> <id> seen --still N            (the walk agent, from the spot again)
    (add, state cured/reopen take --forced "<console command>" for a block passed by console; a forced look is never seen)
    python3 -m tools.ingame.faults state <place> <id> reopen --still N --what "..."
    python3 -m tools.ingame.faults reopen <place> <id> --ruling "<the owner's or the lead's words>"   (no still)
    python3 -m tools.ingame.faults note <place> <id> --text "..."              (a free note, kept in the row's note)
    python3 -m tools.ingame.faults state <place> <id> not-a-fault --why "..."
    python3 -m tools.ingame.faults accept <place> <id> --words "<the owner's words>" --source "owner, chat, <date>"
                                     [--still N]   (closed as it is on the owner's word: a one-off, no rulings row)
    python3 -m tools.ingame.faults more <place> <id> --at x,y[,z]@heading[,pitch][,hour] --at ... [--cell C]
                                     (further planned stands for a row: depth wants two directions; z given in a room)
    python3 -m tools.ingame.faults stand <place> --what "..." --owner-item 118.28 --note "<the cure that landed>"
                                     --at x,y[,z]@heading[,pitch][,hour] --at ... [--cell C]   (a cure of an owner item with no still yet:
                                     a cured row whose stands are planned, each a retake spot; z read from the ground)
    python3 -m tools.ingame.faults retakes <place> [--sh FILE]                   (every cured row's spot, as hand.sh calls;
                                     a stand tools/ingame/stand_check.py fails is printed "stand not a player's", no move)
    python3 -m tools.ingame.faults tally [<place>]
    python3 -m tools.ingame.faults propose <place> [<id>...] [--set]             (the origin the evidence gives, printed)
    python3 -m tools.ingame.faults origin <place> <id> regression|missed|new-scope --why "..." [--commit C] [--cures F003]
    python3 -m tools.ingame.faults walk <day>-<place>-<label> --stills 823-891 [--amend]
                                     (the build a walk saw, read from its stills' sidecars; an id is unique, an existing
                                     one changed only with --amend)
    python3 -m tools.ingame.faults void-walk <day | 823-891> --why "..."      (sets the walk's seen and reopen aside)
    python3 -m tools.ingame.faults churn [<place>] [--json]                     (progress per place and walk round)
    python3 -m tools.ingame.faults teach <place> <id> --skill <file> (--check <name> | --block <station> | --no-check "<why>")
                                     (a quest fault's class: the skill line that now prevents it, and the check that
                                     catches it or the proving-ground station that proves its block)
    python3 -m tools.ingame.faults class <place> <id> "<class>"                 (an existing row's fault class, logged in its
                                     class_log; a known class or `new: <a few words>`)
    python3 -m tools.ingame.faults untaught [<place>]                          (closed quest faults not yet taught; exit 1)

The ledger is `newworld/places/<place>/walk-faults.jsonl`, committed with the place; no build or map reads it. A row
keeps every event (`log`), each with its time and state; its state is the last event's. A free note is no event: it
goes in the row's `note` (`note`), and the writer refuses a log entry with no time or state. The spot (position, heading, pitch, cell, hour) is read from
the still's json beside it in ~/.argonia/state/ingame-check/ (tools/ingame/hand.sh writes it), never typed. A walk
session is the day the still was taken. A still shows the current build only by its sidecar's `stamp`, the sha256 of
the places plugin (and the world file) in the running game's Data, written at capture by hand.sh; a row is added,
seen or reopened from a still only when that hash is the hash of this tree's own built plugin of the place (the bench
plugin out/places/bench/plugin made for it, or the deployed out/places/plugin) and, for a still in the world, of this
tree's world file. A still with no stamp, or another, is refused. No hash is typed. A quest fault (added with `--quest <id>`) is
closed only when it is seen cured in the game and taught: its class has a line in the skill that owns the step and a
check or a proven block where one can exist (`teach`); `untaught` and `churn` list the seen quest rows that are not.
A row's origin (regression, missed, new-scope) is set when it is added and
overruled with `origin`; a cure that did not hold is the state `reopened`. A walk's record (`walks.jsonl` beside the
places) holds the plugin and world hashes its stills carry and the tree's commit: a walk without it is "build not proven" and
churn does not count it. A voided walk's events stay in the log marked `void` and no longer set a row's state.
Origins, rates and verdicts: tools/ingame/fault_origin.py.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from tools.ingame import fault_origin as FO
from tools.places.plugin_places import all_places
from tools.ingame.fault_origin import ORIGINS

REPO = Path(__file__).resolve().parents[2]
PLACES = REPO / "newworld" / "places"
STILLS = Path(os.environ.get("ARGONIA_INGAME_CHECK", Path.home() / ".argonia" / "state" / "ingame-check"))
NAME = "walk-faults.jsonl"
STATES = ("open", "cured", "seen", "reopened", "not-a-fault", "accepted")
WALKS = "walks.jsonl"
OUT = REPO / "out"   # this tree's own build output (each tree's out/ is its own)
OVER = 160.0   # the seat ray starts this far over the recorded feet (as tools/ingame/look.py)


def ledger(place: str, places: Path = PLACES) -> Path:
    return places / place / NAME


def read(place: str, places: Path = PLACES) -> list[dict]:
    """The place's rows; a place with no folder is refused by name, so a mistyped or short name never reads as a
    place with nothing to retake."""
    p = ledger(place, places)
    if not p.parent.is_dir():
        raise SystemExit(f"faults: no place {place!r} under {places}: give the place id, its folder's name "
                         f"(as tribal-camp-m2-m68), not its short name")
    return [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()] if p.exists() else []


LOGGED = ("open", "cured", "seen", "reopened", "not-a-fault", "accepted")   # the states a log event may carry


def bad_events(rows: list[dict]) -> list[str]:
    """Every log event that is not an event: each has a time (`at`) and a state of LOGGED. A free note is no event:
    it goes in the row's `note` (`faults note`), never in the log, where the board reads every event as a change."""
    out = []
    for r in rows:
        for n, ev in enumerate(r.get("log") or []):
            if not isinstance(ev, dict) or not ev.get("at") or ev.get("state") not in LOGGED:
                out.append(f"{r.get('id')} log entry {n + 1} {json.dumps(ev)[:80]}")
    return out


def spot_of(r: dict) -> dict:
    """Where a row was seen from: its first still's spot, else the stand a walker planned or judged it from, else
    nothing (a fault found in the records, `unseen`, has no spot until a still shows it)."""
    return r.get("spot") or (r.get("stand") or {}).get("spot") or {}


def write(place: str, rows: list[dict], places: Path = PLACES) -> None:
    p = ledger(place, places)
    if not p.parent.is_dir():
        raise SystemExit(f"faults: no place {place!r} under {places}")
    bad = bad_events(rows)
    if bad:
        raise SystemExit(f"faults: {place}: nothing written: a row's log holds only events, each with a time and a state "
                         f"({', '.join(LOGGED)}); a free note goes in the row's note "
                         f"(`python3 -m tools.ingame.faults note {place} <id> --text \"...\"`). Not events: "
                         + "; ".join(bad))
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    commit_main(p, f"walk faults: {place}")
    board_poke(f"faults {place}")


def commit_main(p: Path, label: str) -> None:
    """A ledger written in the main tree is committed by path at once (tooling/lane_commit.sh), whichever verb wrote
    it (add, state, accept, look, reopen ...): nobody is left holding an uncommitted ledger in the tree the studio
    serves, and the board, made from origin/main, sees it. A worktree's lane commits its own; tests commit nothing."""
    if not (REPO / ".git").is_dir() or os.environ.get("PYTEST_CURRENT_TEST") or not p.is_relative_to(REPO):
        return
    rel = str(p.relative_to(REPO))
    r = subprocess.run([str(REPO / "tooling" / "lane_commit.sh"), "-m", f"{label}\n\nCards: none - a ledger row "
                        "written by tools.ingame.faults", "--", rel], cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        print(f"faults: {rel} is written but not committed ({(r.stderr or r.stdout).strip()[-200:]}); commit it: "
              f"tooling/lane_commit.sh -m '{label}' -- {rel}", file=sys.stderr)


def board_poke(why: str) -> None:
    """The dashboard's board moves with every ledger write (tooling/board_refresh.py)."""
    sys.path.insert(0, str(REPO / "tooling"))
    try:
        import board_refresh
        board_refresh.poke_quietly(why)
    except ImportError:
        pass


def still(n, stills: Path = STILLS) -> tuple[str, dict]:
    """The still numbered n, or named by its name's start (`424-B9` where two share 424): its file name without .json,
    and its spot. The settled one when several match. A still's path is taken by its file name."""
    k = Path(str(n)).name.removesuffix(".jpg").removesuffix(".json")
    hits = sorted(stills.glob(f"{int(k):03d}-*.json")) if k.isdigit() else sorted(stills.glob(f"{k}*.json"))
    if not hits:
        raise SystemExit(f"faults: no still {n} in {stills}")
    hits.sort(key=lambda p: ("unsettled" in p.name, p.name))
    stems = sorted({h.stem.removesuffix("-unsettled") for h in hits})
    if k.isdigit() and len(stems) > 1:   # two writers took one number (walk 128: 17718)
        raise SystemExit(f"faults: still {n} is ambiguous ({', '.join(stems)}): give the full stem")
    d = json.loads(hits[0].read_text())
    if d.get("view_refused"):   # a walk's still not in true first person (tools/ingame/state.py)
        raise SystemExit(f"faults: still {hits[0].stem} is refused: {d['view_refused']}; then take the still again")
    st = d.get("state") or {}
    f = st.get("facing") or {}
    spot = {"pos": st.get("pos"), "heading": f.get("z"), "pitch": f.get("x"), "cell": st.get("cell"),
            "worldspace": st.get("worldspace") or "", "hour": st.get("hour"), "taken": d.get("taken"), "session": (d.get("taken") or "")[:10] or None}
    return hits[0].stem, spot


def sha256(p: Path) -> str | None:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def tree_plugins(place: str, out: Path | None = None) -> set[str]:
    """The sha256 of this tree's own built places plugin for `place`: the bench plugin made for it (its bench.json
    names the place, and the file must be there) and the deployed build's plugin."""
    out = OUT if out is None else out
    hs = {sha256(out / "places" / "plugin" / "ArgoniaNWPlaces.esp")}
    b = out / "places" / "bench" / "plugin"
    try:
        st = json.loads((b / "bench.json").read_text())
    except (OSError, ValueError):
        st = {}
    if st.get("bench") and st.get("place") == place:
        hs.add(sha256(b / "ArgoniaNWPlaces.esp"))
    return {h for h in hs if h}


def stamp_of(name: str, stills: Path = STILLS) -> dict:
    """The build stamp in a still's sidecar (plugin and world sha256 of the running game's Data), {} when absent."""
    try:
        return json.loads((stills / f"{name}.json").read_text()).get("stamp") or {}
    except (OSError, ValueError):
        return {}


BUILDS = Path(os.environ.get("ARGONIA_BENCH_BUILDS", Path.home() / ".argonia" / "state" / "bench-builds.jsonl"))


def build_of(plugin: str, place: str, builds: Path | None = None) -> dict | None:
    """The bench build (its commit and world hash) that made this plugin for this place, from the bench's ledger."""
    builds = BUILDS if builds is None else builds
    try:
        lines = builds.read_text().splitlines()
    except OSError:
        return None
    for ln in reversed(lines):
        try:
            b = json.loads(ln)
        except ValueError:
            continue
        if b.get("esp_sha256") == plugin and b.get("place") == place and b.get("commit"):
            return b
    return None


# the places deploys: each the plugin and world file it laid, the places it held and the commit it was built from
# (infra/gpu-box/places_deploy.sh appends one at the end of a deploy): a still stamped with a deploy's hashes proves
# that build from any worktree, as a bench build's does
DEPLOYS = Path(os.environ.get("ARGONIA_PLACES_DEPLOYS", Path.home() / ".argonia" / "state" / "places-deploys.jsonl"))
# a copy of each deployed plugin and its build.json, by sha, kept past later builds of out/places/plugin so a walk's
# stills still prove what they were taken on; the newest KEEP_DEPLOYED kept
KEEP_DEPLOYED = 3


def places_in(esp: Path) -> list[str]:
    """The places a places plugin holds, read from the plugin itself: a place's own records carry ANP_<place>_ or end
    in _<Place> (ArgoniaHistSapPool_ProvingGround), and its cell is ANW<Place>."""
    from tools.argonia_world import esm
    return held_of({r.edid for r in esm.Plugin.read(esp).records() if r.edid})


def held_of(edids: set, places: list[str] | None = None) -> list[str]:
    from tools.places import variant
    places = places if places is not None else variant.game_places(PLACES)
    out = []
    for pid in places:
        camel = "".join(w[:1].upper() + w[1:] for w in pid.split("-"))
        if any(e.startswith(f"ANP_{pid}_") or e.endswith("_" + camel) or e == "ANW" + camel for e in edids):
            out.append(pid)
    return sorted(out)


def stage_from_machine(dest: Path, get=None) -> Path:
    """The places plugin the game machine holds, fetched to dest/places/plugin with a build.json written from the
    plugin itself (its hash and the places it holds): a record of what is laid when no staged copy was kept."""
    plug = dest / "places" / "plugin"
    plug.mkdir(parents=True, exist_ok=True)
    esp = plug / "ArgoniaNWPlaces.esp"
    if get is None:
        run = REPO / "infra/gpu-box/run.sh"
        get = lambda p: subprocess.run([str(run), "get", "C:/argonia/ours/newworld/ArgoniaNWPlaces.esp", str(p)], check=True, capture_output=True)
    get(esp)
    held = places_in(esp)
    (plug / "build.json").write_text(json.dumps({"esp_sha256": sha256(esp), "all_places": held, "from": "the game machine"}))
    return dest


def record_deploy(out: Path | None = None, repo: Path = REPO, deploys: Path | None = None, commit: str | None = None) -> dict:
    """Append the deploy of out/places/plugin: its hashes (build.json), every place it holds (plugin_places.all_places, the
    places it was written from, not only those that build rebuilt) and the commit it was built from: a sealed build's
    own (places_deploy.sh passes it), else this tree's."""
    out = OUT if out is None else out
    deploys = DEPLOYS if deploys is None else deploys
    b = json.loads((out / "places" / "plugin" / "build.json").read_text())
    commit = commit or subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    row = {"at": today(), "esp_sha256": b["esp_sha256"], "world_sha256": b.get("world_sha256"),
           "places": all_places(b), "commit": commit}
    if not b.get("esp_sha256") or sha256(out / "places" / "plugin" / "ArgoniaNWPlaces.esp") != b["esp_sha256"]:
        raise SystemExit("faults deployed: out/places/plugin holds no plugin matching its build.json: nothing to record")
    keep = deploys.parent / "deployed-plugins" / b["esp_sha256"]
    keep.mkdir(parents=True, exist_ok=True)
    for f in ("ArgoniaNWPlaces.esp", "build.json"):
        shutil.copy2(out / "places" / "plugin" / f, keep / f)
    kept = sorted((d for d in keep.parent.iterdir() if d.is_dir()), key=lambda d: d.stat().st_mtime, reverse=True)
    for d in kept[KEEP_DEPLOYED:]:
        shutil.rmtree(d, ignore_errors=True)
    deploys.parent.mkdir(parents=True, exist_ok=True)
    with deploys.open("a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def place_edids(place: str) -> tuple[bytes, bytes]:
    """The two editor-id marks only a place's own build writes: 'ANP_<place>_' at the start of its people, quests and
    dialogue, '_<Place>' at the end of its own records (ArgoniaHistSapPool_ProvingGround)."""
    camel = "".join(w[:1].upper() + w[1:] for w in re.split(r"[-_]", place) if w)
    return f"ANP_{place}_".encode(), f"_{camel}\0".encode()


def plugin_holds(esp: Path, place: str) -> bool:
    """Whether a places plugin holds `place`, read from the plugin's own bytes: an EDID of its records."""
    try:
        b = esp.read_bytes()
    except OSError:
        return False
    head, tail = place_edids(place)
    return b"EDID" in b and (head in b or tail in b)


def deployed_plugins(repo: Path = REPO) -> list[Path]:
    """The places plugin files on this machine a deploy may have shipped: this tree's and the main tree's."""
    from tools.places import outlink
    trees = [repo, *([m] if (m := outlink.main_tree(repo)) else [])]
    d = DEPLOYS.parent / "deployed-plugins"
    kept = sorted(d.glob("*/ArgoniaNWPlaces.esp")) if d.is_dir() else []
    return [t / "out" / "places" / "plugin" / "ArgoniaNWPlaces.esp" for t in trees] + kept


def on_machine(plugin: str, deploys: Path | None = None) -> bool:
    """Whether `plugin` is the places plugin of the latest update of the play machine (the last places deploy)."""
    deploys = DEPLOYS if deploys is None else deploys
    try:
        lines = [ln for ln in deploys.read_text().splitlines() if ln.strip()]
        return bool(lines) and json.loads(lines[-1]).get("esp_sha256") == plugin
    except (OSError, ValueError):
        return False


def deploy_of(plugin: str, place: str, deploys: Path | None = None, files: list[Path] | None = None) -> dict | None:
    """The deploy whose plugin is `plugin` and holds `place`: named in its record, or proven from the plugin file of
    that sha still on this machine (a record lists only the places its build rebuilt, never what the plugin holds)."""
    deploys = DEPLOYS if deploys is None else deploys
    try:
        lines = deploys.read_text().splitlines()
    except OSError:
        return None
    for ln in reversed(lines):
        try:
            d = json.loads(ln)
        except ValueError:
            continue
        if d.get("esp_sha256") != plugin:
            continue
        if place in (d.get("places") or []):
            return {**d, "world_sha256": d.get("world_sha256")}
        for f in (deployed_plugins() if files is None else files):
            if sha256(f) == plugin and plugin_holds(f, place):
                return {**d, "world_sha256": d.get("world_sha256"), "proven_from": str(f)}
    return None


# files of a place folder no build reads: a change to them never sets a still aside
NOT_BUILT = ("STATE", "timelog", "walk-faults.jsonl", "walk-trials-", "walks.jsonl", "rulings.jsonl", "ledger.jsonl", "promises.jsonl",
             "edits/")
OWED = re.compile(r"[a-z]+_owed\.jsonl?")   # a draft check's list of owed findings (doors, scales, torchbugs): no build reads it
NEAR =4096.0   # one cell: a change this near a still's spot may show in it


def _positions(obj) -> list:
    """Every [x, y, z] found under a "pos" key in a JSON value."""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "pos" and isinstance(v, list) and len(v) >= 3 and all(isinstance(x, (int, float)) for x in v[:3]):
                out.append(v[:3])
            else:
                out += _positions(v)
    elif isinstance(obj, list):
        for v in obj:
            out += _positions(v)
    return out


def changes_since(commit: str, place: str, repo: Path = REPO) -> tuple[bool, list]:
    """What the build-read files of the place changed between `commit` and now: (everything, [(space, pos)]).
    A changed ref or agent edit gives its old and new positions; a change of any other read file (or of place.json
    beyond its list of agent edits) counts as everything."""
    base = f"newworld/places/{place}/"
    names = subprocess.run(["git", "-C", str(repo), "diff", "--name-only", commit, "HEAD", "--", base],
                           capture_output=True, text=True)
    if names.returncode:
        return True, []
    spots, everything = [], False
    for path in names.stdout.split():
        rel = path[len(base):]
        if rel.startswith(NOT_BUILT) or OWED.fullmatch(rel):
            continue
        sides = [subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{path}"], capture_output=True, text=True).stdout
                 for rev in (commit, "HEAD")]
        if rel == "place.json":
            try:
                a, b = (json.loads(x) if x else {} for x in sides)
            except ValueError:
                return True, []
            a.pop("agent_edits", None), b.pop("agent_edits", None)
            everything |= a != b
        elif rel.startswith("spaces/") and rel.endswith("refs.jsonl"):
            space = rel.split("/")[1]
            old, new = (set(x.splitlines()) for x in sides)
            for ln in old ^ new:
                try:
                    spots += [(space, q) for q in _positions(json.loads(ln))]
                except ValueError:
                    return True, []
        elif rel.startswith("agent-edits/"):
            try:
                spots += [("", q) for x in sides if x for q in _positions(json.loads(x))]
            except ValueError:
                return True, []
        else:
            everything = True
    return everything, spots


def stands(commit: str, place: str, spot: dict, repo: Path = REPO) -> bool:
    """Whether a still taken at `spot` on the build of `commit` still shows the place as it is: nothing the build reads
    changed, or every change lies more than a cell from the spot (an interior still: no interior changed)."""
    everything, spots = changes_since(commit, place, repo)
    if everything:
        return False
    pos = spot.get("pos")
    for space, q in spots:
        if not spot.get("worldspace"):   # a room: any change inside a room sets it aside
            if space != "exterior":
                return False
            continue
        if space in ("exterior", "") and pos and math.dist(pos[:2], q[:2]) <= NEAR:
            return False
    return True


def holds(commit: str, cure: str, repo: Path = REPO) -> bool:
    """Whether the build of `commit` was made from a tree holding the cure's commit."""
    if not commit or not cure:
        return False
    return subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", cure, commit],
                          capture_output=True).returncode == 0


def cure_of(row: dict, repo: Path = REPO) -> str | None:
    """The commit a cured row's cure landed in: its cured event's `cure`, else a commit its note names."""
    for ev in reversed(row.get("log") or []):
        if ev.get("state") != "cured":
            continue
        if ev.get("cure"):
            return ev["cure"]
        for m in re.findall(r"\b[0-9a-f]{7,40}\b", ev.get("note") or ""):
            if subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{m}^{{commit}}"],
                              capture_output=True).returncode == 0:
                return landed(m, repo)
    return None


def landed(commit: str, repo: Path = REPO) -> str:
    """The commit as it landed: itself where HEAD holds it, else the commit of HEAD with its subject (a lane's commit
    rebased onto main lands under another id)."""
    git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)  # noqa: E731
    if git("merge-base", "--is-ancestor", commit, "HEAD").returncode == 0:
        return commit
    subject = git("log", "-1", "--format=%s", commit).stdout.strip()
    for h in git("log", "--format=%H", "-F", f"--grep={subject[:80]}", "HEAD").stdout.split():
        if git("log", "-1", "--format=%s", h).stdout.strip() == subject:
            return h[:12]
    return commit


def proof_of(plugin: str, kept: Path | None = None) -> dict | None:
    """The kept proof plugin (the stations' plugin) of this sha256: its commit, from the proof ledger."""
    kept = (Path(os.environ.get("ARGONIA_PROOF_KEPT", Path.home() / ".argonia/state/proof")) if kept is None else kept)
    try:
        lines = (kept / "kept.jsonl").read_text().splitlines()
    except OSError:
        return None
    for ln in reversed(lines):
        try:
            d = json.loads(ln)
        except ValueError:
            continue
        if d.get("sha256") == plugin and d.get("commit"):
            return d
    return None


def prove_build(place: str, name: str, worldspace: str = "", stills: Path = STILLS, out: Path | None = None,
                spot: dict | None = None, seen_on: bool = False, cure: str | None = None, reopen: bool = False) -> dict:
    """Refuse a still that does not show this tree's own build of the place: its stamped plugin hash must be one of
    tree_plugins(place), or (`cure`, a `seen` still) the build it was taken on holds the cure's commit: the places
    build's commit, or the kept proof plugin's (a still stamps the stations' plugin the game holds), whatever else of
    the place changed since. Otherwise
    tree_plugins(place), and for a still in the world, its stamped world hash the hash of this tree's world file.
    seen_on (a fault's first still): a still of an earlier build of the place is evidence for the build it was walked
    on, even where the place changed near it since; it comes back with `walked_on`, that build's commit, which the row
    keeps, and the row's re-check then asks for a still of a later build."""
    out = OUT if out is None else out
    st = stamp_of(name, stills)
    want = tree_plugins(place, out)
    got = (st.get("plugin") or "").lower()
    if cure:
        pr = proof_of((st.get("proof") or "").lower())
        if pr and holds(pr["commit"], cure):
            return {**st, "built_from": pr["commit"], "holds_cure": cure, "by": "proof plugin"}
        b0 = (build_of(got, place) or deploy_of(got, place)) if got and got not in want else None
        if b0 and holds(b0["commit"], cure):
            return {**st, "built_from": b0["commit"], "holds_cure": cure}
    if not got:
        raise SystemExit(f"faults: still {name} carries no build stamp (hand.sh reads the game's plugin hash at capture): "
                         f"it proves no build; take it again")
    if got in want:
        if worldspace:
            w = sha256(out / "newworld" / "plugin" / "ArgoniaNewWorld.esm")
            if not w or (st.get("world") or "").lower() != w:
                if reopen:   # a failed cure seen on the build that was walked: the fault stands on it, kept on its row
                    return {**st, "world_differs": True}
                raise SystemExit(f"faults: still {name} was taken on world file {(st.get('world') or 'none')[:12]}, not this "
                                 f"tree's ({(w or 'not built')[:12]}): take it again on the current build")
        return st
    # an earlier build of this place: its verdict stands while the place's files are as that build had them
    b = build_of(got, place) or deploy_of(got, place)
    if b is None:
        raise SystemExit(f"faults: still {name} was taken on plugin {got[:12]}, which no bench build of {place} made "
                         f"({', '.join(sorted(h[:12] for h in want)) or 'none built now'}), nor any places deploy holding it "
                         f"({DEPLOYS}): take it again on the current build")
    if not stands(b["commit"], place, spot or {}):
        if seen_on:
            return {**st, "built_from": b["commit"], "walked_on": b["commit"]}
        if on_machine(got):
            # the walk judges what the play machine holds: fixes join main during the walk, so main is ahead of it;
            # a change elsewhere in the place never voids the still. Only a newer fix of this very row, landed since
            # the update, leaves the row waiting for the next update.
            if cure and not holds(b["commit"], cure):
                raise SystemExit(f"faults: {name} shows the play machine's build of {b['commit'][:12]}, and this row's "
                                 f"newer fix ({cure[:12]}) joined main since: it waits for the next update")
            return {**st, "built_from": b["commit"], "on_machine": True}
        raise SystemExit(f"faults: still {name} shows the build of {b['commit']}, and {place} changed near it since "
                         f"(git diff {b['commit']} HEAD -- newworld/places/{place}): take it again on the current build")
    if worldspace and b.get("world_sha256") and (st.get("world") or "").lower() != b["world_sha256"]:
        raise SystemExit(f"faults: still {name} was taken on another world file than its build of {b['commit']} read: "
                         "take it again on the current build")
    st = {**st, "built_from": b["commit"]}
    return st


def today() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def extra_stills(place: str, also: list | None, stills: Path, out: Path | None, seen_on: bool = False) -> list[dict]:
    """The other stands a row was judged from (a thing with depth is judged from more than one): each a still of the
    current build (or, for a fault's first stills, of the build it was walked on), kept with its spot. The row's own
    `still` and `spot` stay the first stand, the one a player would use."""
    res = []
    for n in also or []:
        name, spot = still(n, stills)
        prove_build(place, name, spot["worldspace"], stills, out, spot, seen_on=seen_on)
        res.append({"still": int(name.split("-")[0]), "name": name, "spot": spot})
    return res



def refind(row: dict, what: str, item: str | None, check: str | None, tile: str | None) -> bool:
    """Whether a new finding is a row the ledger already holds: the same owner item, the same check at the same
    tile, or the same words."""
    norm = lambda t: " ".join(str(t or "").lower().split())
    return bool((item and row.get("owner_item") == item)
                or (check and tile and row.get("check") == check and row.get("tile") == tile)
                or (norm(what) and norm(row.get("what")) == norm(what)))

UNREACHABLE = re.compile(r"unreachable|not reachable|cannot reach|can'?t reach|can ?not be reached|blocked|no way (to|in|up|down|through|across)|"
                         r"no route|no path|cut off|can'?t get (to|in|up|down|past)|cannot get (to|in|up|down|past)", re.I)


def doubt_needed(doubt: str | None, verdict: str) -> str:
    """Every verdict carries the walker's doubt of its own look: the ways it could be observing the thing wrongly that
    would reverse the verdict, each with the simple check done (a list read end to end, two more angles and nearer, the
    event tried again, five tries before "never", the console toggles in force named and the look repeated without them,
    the hour and the person's schedule, a fresh game against a saved one), or "none: <why>" (place-walk, "Before a
    verdict")."""
    d = (doubt or "").strip()
    if len(d) < 20 or (d.lower().startswith("none") and not re.match(r"none\s*[:\-\u2013\u2014]\s*\S.{8,}", d, re.I)):
        raise SystemExit(f"faults: a {verdict} carries --doubt: the ways this look could be wrong (that would reverse it) "
                         "and the check done for each, or 'none: <why>' (place-walk, \"Before a verdict\")")
    return d


def trials_path(place: str, fid: str, places: Path = PLACES) -> Path:
    return places / place / f"walk-trials-{fid}.md"


TRIAL_HEAD = ("| n | at | kind | trial or reading | on | toggles in force | predicted or asked | result | still |\n"
              "|---|---|---|---|---|---|---|---|---|\n")
KINDS = ("live", "files")   # a trial in the running game, or a reading of the place's files, the built records or the code


def trial(place: str, fid: str, what: str, on: str, toggles: str, predict: str, result: str, still: str,
          places: Path = PLACES, now=None, kind: str = "live") -> tuple[int, str]:
    """One in-game trial of a fault's cause, its prediction written with it, as a row of the fault's trials file
    (newworld/places/<place>/walk-trials-<id>.md, beside its ledger row). The walker chooses each trial and reads each
    result; the file only holds them. Returns (the trial's number, a line to act on)."""
    from tools.game_units import refuse
    refuse(" ".join((what, predict, result)), "faults trial")
    if not any(r["id"] == fid for r in read(place, places)):
        raise SystemExit(f"faults: no row {fid} in {place}")
    if kind not in KINDS:
        raise SystemExit("faults trial: --kind live (in the running game) or files (a reading of the files, records or code)")
    need = (("--what", what), ("--on", on), ("--predict", predict), ("--result", result)) + \
        ((("--toggles", toggles),) if kind == "live" else ())
    for k, v in need:
        if not (v or "").strip():
            raise SystemExit(f"faults trial: {k} is needed (a trial is its prediction, written before, and its result)")
    if UNREACHABLE.search(result):   # a way on foot is never judged in the game: the trial says what the game did
        raise SystemExit("faults trial: a result of 'cannot reach / blocked' is settled by `python -m tools.places reach`, "
                         "never by a trial in the game; write what the game did instead")
    p = trials_path(place, fid, places)
    first = not p.exists()
    if first:
        p.write_text(f"# Trials of {place} {fid}\n\n" + TRIAL_HEAD)
    n = sum(1 for ln in p.read_text().splitlines() if re.match(r"\| \d+ \|", ln)) + 1
    at = (now or (lambda: time.strftime("%Y-%m-%d %H:%M", time.gmtime())))()
    cell = lambda x: str(x).replace("|", "/").replace("\n", " ").strip()   # noqa: E731
    with p.open("a") as h:
        h.write("| " + " | ".join(cell(x) for x in (n, at, kind, what, on, toggles or "", predict, result, still)) + " |\n")
    say = (f"trials open on {place} {fid}: tell the fault's owning agent (it may send trials back while the game is up)"
           if first else f"trial {n} written")
    return n, say


def trials_close(place: str, fid: str, how: str, why: str, proven_by: int | None = None, opposite: int | None = None,
                 places: Path = PLACES) -> str:
    """The trials ended: `proven` by a live trial whose prediction came true, with its opposite tried or a files reading
    that shows the mechanism; `not-found` (two rounds with no new information and no untried idea) with what is ruled
    out; or `files-side`: the game can show no more, and the fault passes to its owning agent with what the game ruled
    out, the walker going on."""
    p = trials_path(place, fid, places)
    if not p.exists():
        raise SystemExit(f"faults: {place} {fid} has no trials")
    kinds = {int(m.group(1)): m.group(2) for m in re.finditer(r"^\| (\d+) \| [^|]+ \| (live|files) \|", p.read_text(), re.M)}
    if how == "proven" and not (kinds.get(proven_by) == "live" and opposite in kinds and proven_by != opposite):
        raise SystemExit("faults trial --close proven: --proven-by <n> names a live trial whose prediction came true, and "
                         "--opposite <m> another row of this fault: its opposite tried, or a files reading showing the mechanism")
    if not (why or "").strip():
        raise SystemExit("faults trial --close: --why (the cause, or what is ruled out)")
    line = {"proven": f"cause proven by trial {proven_by}, with row {opposite}: {why}",
            "not-found": f"cause not found: ruled out {why}",
            "files-side": f"passed to the owning agent's files side; the game ruled out {why}"}[how]
    with p.open("a") as h:
        h.write(f"\n**Closed {time.strftime('%Y-%m-%d %H:%M', time.gmtime())}**: {line}\n")
    return f"{place} {fid}: {line} (tell the lead in a few words)"


MOVES = "trial-moves.jsonl"   # beside the stills: console moves made by a visual fault's trials in the running game


def _moves(moves: Path | None = None) -> list[dict]:
    m = moves or STILLS / MOVES
    return [json.loads(x) for x in m.read_text().splitlines() if x.strip()] if m.exists() else []


def trial_move(place: str, fid: str, ref: str, cell: str, orig: str, placed: bool = False,
               moves: Path | None = None, places: Path = PLACES) -> str:
    """A thing a visual fault's trial will move, turn, scale, sink or swap by console, its original values
    (`getpos`/`getangle`/`getscale` read before the first move: "x,y,z@ax,ay,az*scale"), or a thing it placed
    (`placed`: deleted at the restore). Written before the move; the restore replays it."""
    if not any(r["id"] == fid for r in read(place, places)):
        raise SystemExit(f"faults: no row {fid} in {place}")
    if not placed and not re.fullmatch(r"-?[\d.]+,-?[\d.]+,-?[\d.]+@-?[\d.]+,-?[\d.]+,-?[\d.]+\*[\d.]+", orig or ""):
        raise SystemExit("faults trial --move: --orig is the thing's getpos x,y,z, getangle x,y,z and getscale, read "
                         "before the first move: 'x,y,z@ax,ay,az*scale'")
    m = moves or STILLS / MOVES
    m.parent.mkdir(parents=True, exist_ok=True)
    with m.open("a") as h:
        h.write(json.dumps({"place": place, "id": fid, "ref": ref, "cell": cell, "orig": orig, "placed": placed,
                            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
    return f"{ref} in {cell}: {'placed, deleted at the restore' if placed else 'original ' + orig + ' kept for the restore'}"


def restore_lines(place: str, fid: str, moves: Path | None = None) -> list[str]:
    """The console lines that put back every thing this fault's trials moved and delete what they placed."""
    out = []
    for mv in _moves(moves):
        if mv["place"] != place or mv["id"] != fid or mv.get("restored"):
            continue
        if mv["placed"]:
            out.append(f"prid {mv['ref']}|disable|markfordelete")
            continue
        pos, rest = mv["orig"].split("@")
        ang, scale = rest.split("*")
        (x, y, z), (ax, ay, az) = pos.split(","), ang.split(",")
        out.append(f"prid {mv['ref']}|setpos x {x}|setpos y {y}|setpos z {z}|setangle x {ax}|setangle y {ay}|"
                   f"setangle z {az}|setscale {scale}|disable|enable")
    return list(dict.fromkeys(out))


def restored(place: str, fid: str, then: str, moves: Path | None = None) -> int:
    """The fault's moves marked restored, with what the walk did next (the last clean save loaded, or a fresh game):
    nothing judged in a game a move touched stands until then."""
    if then not in ("last-clean-save", "fresh-game"):
        raise SystemExit("faults trial --restore: --then last-clean-save|fresh-game (after a console move the walk "
                         "goes on only from a save before it or a fresh game)")
    m = moves or STILLS / MOVES
    rows = _moves(m)
    n = 0
    for mv in rows:
        if mv["place"] == place and mv["id"] == fid and not mv.get("restored"):
            mv["restored"], mv["then"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), then
            n += 1
    m.write_text("".join(json.dumps(x) + "\n" for x in rows))
    return n


def unrestored_in(cell: str | None, moves: Path | None = None) -> list[dict]:
    return [mv for mv in _moves(moves) if not mv.get("restored") and (cell is None or mv["cell"] == cell)]


def moves_clear(spot: dict, verdict: str, moves: Path | None = None) -> None:
    """No verdict is taken in a game where a visual fault's trial moved something and it is not restored, with the walk
    gone on from its last clean save or a fresh game."""
    left = unrestored_in(None, moves)
    if left:
        mv = left[0]
        raise SystemExit(f"faults: no {verdict} while a trial's console move stands ({mv['ref']} in {mv['cell']}, "
                         f"{mv['place']} {mv['id']}): `faults trial {mv['place']} {mv['id']} --restore --then "
                         "last-clean-save|fresh-game`, the still that proves it, then the save loaded or a fresh game")


TOPIC_ABSENT = re.compile(r"\b(no|without|missing|lacks?|lost|absent|never (shows|offers|gives))\b.{0,50}"
                          r"(topic|barter|for sale|sale line|trade window|services? (option|line|topic))|"
                          r"(topic|barter|for sale\??|sale line|services? (option|line|topic))\W{0,3}.{0,30}"
                          r"\b(missing|absent|not (there|shown|offered|in the list))", re.I)


def topics_needed(what: str, check: str | None, record: str | None) -> None:
    """A fault that says a person's topic, sale or barter is missing is recorded only with the whole topic list read
    (`hand.sh topics`): the list shows three or four topics either side of the selection, and a top cut off is no
    evidence that a topic is absent."""
    if not TOPIC_ABSENT.search(f"{what} {check or ''}"):
        return
    from tools.ingame.topics import complete
    why = complete(record)
    if why:
        raise SystemExit(f"faults: this fault says a topic, sale or barter is missing; the whole list is read first: "
                         f"`tools/ingame/hand.sh topics <label>` with the person under the crosshair, its stills read top "
                         f"to bottom into `topics fill`, and the record given as --topics <record> ({why})")


def reach_evidence_needed(what: str, check: str | None, evidence_file: str | None) -> None:
    """A fault of the kind "cannot reach / blocked / no way to" is recorded only with the route measurement attached
    (`python -m tools.places reach`, probe --mesh, playwalk or the navmesh reader): whether a way exists on foot is never
    judged in the game, whose walkers are unreliable route finders."""
    if not UNREACHABLE.search(f"{what} {check or ''}"):
        return
    p = Path(evidence_file) if evidence_file else None
    if p is None or not p.is_file() or not p.read_text().strip():
        raise SystemExit("faults: this fault says something cannot be reached on foot. Whether a way exists is settled outside "
                         "the game: run `python -m tools.places reach <place> --from <ref> --to <ref>` (or probe --mesh) and "
                         "give its output as --route-evidence <file>; a walker's failure to find a way is no evidence.")


UNDRAWN = re.compile(r"\b(invisible|not drawn|undrawn|no body|not visible|cannot be seen|can't be seen)\b", re.I)
# Half the game's horizontal view at the walk's 1280x720 stills: 42 degrees (a focal length of 704 px, measured on
# stills 18628 and 18643 of Jal-Veesa's elders' hut from the bearings of the basket 1C6F34 and the chair 1C6F25).
HALF_VIEW = 42.0


def off_centre(state: dict, pos) -> float:
    """How far a point's bearing lies from the still's facing, in degrees (negative: left of centre)."""
    x, y = state["pos"][0], state["pos"][1]
    bearing = math.degrees(math.atan2(pos[0] - x, pos[1] - y)) % 360
    return (bearing - (state.get("facing") or {}).get("z", 0.0) + 540) % 360 - 180


def undrawn_in_frame(what: str, fclass: str | None, stills_given: list, stills: Path) -> None:
    """A fault that says a person is not drawn (invisible, no body) is recorded only from a still whose frame held the
    person by the game's own reading of them: the still's `people` row (their position and furniture). A person who
    stood outside the frame was not looked at, whatever the walker took to be their seat."""
    if not (UNDRAWN.search(what) or (fclass or "").strip().lower() == "person invisible"):
        return
    from tools.game_units import say
    seen, out = False, []
    for n in stills_given:
        name, _ = still(n, stills)
        st = json.loads((stills / f"{name}.json").read_text()).get("state") or {}
        for p in st.get("people") or []:
            if not p.get("name") or p["name"].lower() not in what.lower() or not st.get("pos") or not p.get("pos"):
                continue
            off = off_centre(st, p["pos"])
            if abs(off) <= HALF_VIEW:
                seen = True
                continue
            d = math.hypot(p["pos"][0] - st["pos"][0], p["pos"][1] - st["pos"][1])
            head = ((st.get("facing") or {}).get("z", 0.0) + off) % 360
            out.append(f"{p['name']} stood {abs(off):.0f} degrees {'left' if off < 0 else 'right'} of still {name}'s "
                       f"centre ({say(d)} away, at {[round(v) for v in p['pos']]}, furniture "
                       f"{p.get('furniture') or 'none'}; the frame reaches {HALF_VIEW:.0f} degrees either side): face "
                       f"heading {head:.0f} and take the still again")
    if out and not seen:
        raise SystemExit("faults: this fault says a person is not drawn, but no still given held them in its frame: "
                         + "; ".join(out))


def add(place: str, n: int, what: str, tile: str | None = None, item: str | None = None, check: str | None = None,
        places: Path = PLACES, stills: Path = STILLS, origin: str | None = None, evidence: str | None = None,
        out: Path | None = None, also: list | None = None, route_evidence: str | None = None,
        forced: str | None = None, fclass: str | None = None, topics: str | None = None,
        doubt: str | None = None) -> dict:
    """forced: a block the walk passed by console (the command), so the walk went on behind it (place-walk, "A block
    on the way"); the row records it."""
    from tools.game_units import refuse
    refuse(f"{what} {doubt or ''}", "faults add")    # every distance with its unit, metres matching (tools/game_units.py)
    reach_evidence_needed(what, check, route_evidence)
    topics_needed(what, check, topics)
    doubt = doubt_needed(doubt, "fault") if n is not None else doubt
    fclass = fault_class(fclass)
    if origin not in ORIGINS or not evidence:
        raise SystemExit(f"faults: add needs --origin ({'|'.join(ORIGINS)}) and --origin-evidence")
    rows = read(place, places)
    # the same fault found again (a cure that did not work in game) is its own row opened again, never a new row
    same = next((r for r in rows if refind(r, what, item, check, tile)), None)
    if same is not None:
        if same["state"] != "open":
            same["log"].append({"at": today(), "state": "reopened", "still": n, "evidence": evidence,
                                **({"forced": forced} if forced else {})})
            same["state"] = "open"
            write(place, rows, places)
        same["refound"] = True
        return same
    if n is None:   # a fault found in the records (at a deploy, a check), not yet seen in a still: marked unseen
        if not evidence:
            raise SystemExit("faults: an unseen fault needs --origin-evidence saying where it was found")
        row = {"id": f"F{len(rows) + 1:03d}", "state": "open", "what": what, "still": None, "name": None, "tile": tile,
               "spot": None, "also": [], "unseen": True, "owner_item": item, "check": check,
               "origin": {"kind": origin, "evidence": evidence, "by": "add", "at": today()},
               "log": [{"at": today(), "state": "open", "unseen": True}]}
        if origin == "new-scope":   # new work for the walk to judge, no fault seen and no cure owed: born a look,
            row["look"] = True      # waiting for its walk (as `faults look` marks one), never "not started"
        if forced:
            row["forced"] = forced
        write(place, rows + [row], places)
        return row
    undrawn_in_frame(what, fclass, [n] + list(also or []), stills)
    name, spot = still(n, stills)
    moves_clear(spot, "fault", stills / MOVES)
    st = prove_build(place, name, spot["worldspace"], stills, out, spot, seen_on=True)
    row = {"id": f"F{len(rows) + 1:03d}", "state": "open", "what": what, "still": int(name.split("-")[0]), "name": name, "tile": tile,
           "spot": spot, "also": extra_stills(place, also, stills, out, seen_on=True), "owner_item": item, "check": check,
           "origin": {"kind": origin, "evidence": evidence, "by": "add", "at": today()}, "log": [{"at": today(), "state": "open", "still": int(name.split("-")[0])}]}
    if st.get("walked_on"):   # seen on an earlier build of the place: the re-check is a still of a later one
        row["walked_on"] = {"commit": st["walked_on"], "plugin": (st.get("plugin") or "").lower()}
    if forced:
        row["forced"] = forced
    if topics:
        row["topics"] = topics
    if doubt:
        row["doubt"] = doubt
    if fclass:
        row["class"] = fclass
    write(place, rows + [row], places)
    return row


def fault_class(c: str | None) -> str | None:
    """A row's fault class: one of docs/fault-classes.jsonl's (`python3 tooling/skill_lessons.py classes`), or
    `new: <a few words>` for a kind of fault not seen before. The tick reads a class seen twice against its skill."""
    if c is None:
        return None
    sys.path.insert(0, str(REPO / "tooling"))
    import skill_lessons
    known = skill_lessons.classes()
    if c in known:
        return c
    if c.startswith("new:") and c[4:].strip():
        return c[4:].strip()
    near = [k for k in known if any(w in k for w in c.lower().split() if len(w) > 3)][:5]
    raise SystemExit(f"faults: --class {c!r} is no known class (python3 tooling/skill_lessons.py classes"
                     + (f"; near: {', '.join(near)}" if near else "") + "), or say `new: <a few words>`")


def move(place: str, fid: str, to: str, note: str | None = None, n: int | None = None, what: str | None = None,
         places: Path = PLACES, stills: Path = STILLS, out: Path | None = None, also: list | None = None,
         cure: str | None = None, forced: str | None = None, doubt: str | None = None) -> dict:
    if to in ("seen", "reopen", "not-a-fault"):
        doubt = doubt_needed(doubt, {"seen": "seen", "reopen": "reopening", "not-a-fault": "not-a-fault"}[to])
    if forced and to == "seen":
        raise SystemExit(f"faults: {fid} is not seen through a forcing ({forced}): a row is seen only on a look reached "
                         "with nothing forced past a block")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    ev: dict = {"at": today(), "state": "reopened" if to == "reopen" else to, **({"doubt": doubt} if doubt else {})}
    if to in ("seen", "reopen"):
        if n is None:
            raise SystemExit(f"faults: {to} needs --still")
        name, spot = still(n, stills)
        moves_clear(spot, to, stills / MOVES)
        st = prove_build(place, name, spot["worldspace"], stills, out, spot,
                         cure=cure_of(row) if to == "seen" else None, reopen=to == "reopen")
        if row.get("walked_on") and (st.get("plugin") or "").lower() == row["walked_on"]["plugin"]:
            raise SystemExit(f"faults: {fid} was seen on the build of {row['walked_on']['commit'][:12]}; still {name} is "
                             f"of that same build: its re-check is a still of a later build")
        ev.update(still=int(name.split("-")[0]), name=name, session=spot["session"], spot=spot)
        if st.get("holds_cure"):
            ev["built_from"] = st["built_from"]
        if also:
            ev["also"] = extra_stills(place, also, stills, out)
        if to == "reopen":   # the walker's stands, wherever it judged best to stand, are where the next look starts
            row["stand"] = {"spot": spot, "also": ev.get("also") or []}
    if forced:
        ev["forced"] = forced
    if to == "reopen":
        if not what:
            raise SystemExit("faults: reopen needs --what (what the new still shows)")
        ev["what"] = what
    if to in ("cured", "not-a-fault"):
        if not note:
            raise SystemExit(f"faults: {to} needs {'--note' if to == 'cured' else '--why'}")
        ev["note"] = note
        if to == "cured":   # the commit the cure landed in: a seen still is of a build holding it
            ev["cure"] = cure or subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=12", "HEAD"],
                                                capture_output=True, text=True).stdout.strip() or None
    row["log"] = row.get("log") or []       # a row added from the records has none yet
    last = next((e for e in reversed(row["log"]) if not e.get("void")), {})
    withdrawn = (to == "seen" and row["state"] == "reopened" and last.get("session") and
                 last.get("session") == ev.get("session"))   # the walker's own reopening of this session, withdrawn
    if to == "seen" and row["state"] != "cured" and not (row["state"] == "open" and row.get("look")) and not withdrawn:
        raise SystemExit(f"faults: {fid} is {row['state']}; only a cured row, or a look waiting for its walk, is seen")
    row["log"].append(ev)
    row["state"] = settle(row)
    write(place, rows, places)
    return row


def note(place: str, fid: str, text: str, places: Path = PLACES) -> dict:
    """A free note on a row (why a merge was refused, what a walker saw beside it): kept in the row's `note`, dated,
    added after any earlier note; it changes no state and is no event of the log."""
    if not text.strip():
        raise SystemExit("faults: note needs --text")
    from tools.game_units import refuse
    refuse(text, "faults note")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    line = f"{today()[:10]}: {text.strip()}"
    row["note"] = f"{row['note']}\n{line}" if row.get("note") else line
    write(place, rows, places)
    return row


def accept(place: str, fid: str, words: str, source: str, n: int | None = None, places: Path = PLACES) -> dict:
    """A row closed as it is on the owner's word ("Close this, I'm fine with it"): done, never "seen fixed", with his
    words, where he said them and the walk's still that showed it. A one-off: no standing ruling, so no rulings row."""
    if not words.strip() or not source.strip():
        raise SystemExit("faults: accept needs --words (the owner's own words) and --source (where he said them)")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    if row["state"] in ("seen", "accepted", "not-a-fault"):
        raise SystemExit(f"faults: {fid} is {row['state']} already")
    ev = {"at": today(), "state": "accepted", "words": words.strip(), "source": source.strip(), "one_off": True}
    if n is not None:
        ev["still"] = int(n)
    row["log"].append(ev)
    row["state"] = settle(row)
    write(place, rows, places)
    return row


NEW_CLASSES = ("stops-player", "very-broken")   # the owner's bar for new work: it stops a player going on, or it is
# plainly visually broken (a door off its building, a thing sunk or hovering, people through walls, grey planes)
LATER = REPO / "docs" / "later.jsonl"


def belonging(card: str | None, new: str | None, later: bool, why: str | None) -> str | None:
    """Why a row cannot be added as asked: every row belongs to the card whose work it checks, or is truly new of the
    owner's two classes, or goes on the later list; never a card of its own by default."""
    if card and card != "none":
        return "--new and --later are for a row of no earlier card (--earlier none)" if new or later else None
    if bool(new) == bool(later):
        return ("a row of no earlier card is --new <stops-player|very-broken> (its own card) or --later (the later "
                "list), with --why: anything a walk finds in work already delivered reopens that work's card (--earlier)")
    if not (why or "").strip():
        return "--new and --later need --why"
    return None


def place_row(place: str, fid: str, card: str | None, new: str | None, later: bool, why: str | None,
              places: Path = PLACES, later_file: Path | None = None) -> dict:
    """Where a row stands in the work: a check of its card (`card`), a new card of its own (`new`, the class and why),
    or on the later list (`later`, outside the work: its row kept, and a line in docs/later.jsonl)."""
    rows = read(place, places)
    row = next(r for r in rows if r["id"] == fid)
    for k in ("card", "new", "later"):
        row.pop(k, None)
    if card and card != "none" and not re.fullmatch(r"F\d+", card):
        row["card"] = card
    elif card and re.fullmatch(r"F\d+", card):
        row["card"] = f"fault:{place}:{card}"
    elif new:
        row["new"] = {"class": new, "why": why.strip()}
    else:
        row["later"] = {"why": (why or "").strip(), "at": today()}
        lf = later_file or LATER
        lf.parent.mkdir(parents=True, exist_ok=True)
        with lf.open("a") as h:
            h.write(json.dumps({"place": place, "row": fid, "what": row.get("what", ""), "why": row["later"]["why"],
                                "at": row["later"]["at"]}, ensure_ascii=False) + "\n")
    write(place, rows, places)
    return row


def look_only(place: str, fid: str, why: str, places: Path = PLACES) -> dict:
    """An open row whose one step is the walk's look (a check that something shows in the game, nothing to fix before
    the walk): marked `look`, with why. The board counts it as waiting for its walk, never as still to fix."""
    if not why.strip():
        raise SystemExit("faults: look needs --why")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    row["look"] = True
    line = f"{today()[:10]}: a look in the game only: {why.strip()}"
    row["note"] = f"{row['note']}\n{line}" if row.get("note") else line
    write(place, rows, places)
    return row


def reopen_by_ruling(place: str, fid: str, ruling: str, places: Path = PLACES) -> dict:
    """Open a row again on a ruling (the owner's or the lead's words), with no still: its origin is kept; a later
    `seen` still needs a build-stamped still as ever."""
    if not ruling.strip():
        raise SystemExit("faults: reopen needs --ruling (whose words, and what they say)")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    row["log"].append({"at": today(), "state": "open", "note": ruling, "by": "ruling"})
    row["state"] = settle(row)
    write(place, rows, places)
    return row


def teach(place: str, fid: str, skill: str, check: str | None = None, block: str | None = None,
          no_check: str | None = None, quest: str | None = None, places: Path = PLACES, repo: Path = REPO) -> dict:
    """Record what now prevents a quest fault's class: the skill file whose step states it, and the check that catches
    it before the game, or the proving-ground station that proves its block, or why no check can exist."""
    if not (repo / skill).is_file():
        raise SystemExit(f"faults: teach --skill {skill}: no such file in the tree")
    if not (check or block or (no_check or "").strip()):
        raise SystemExit("faults: teach needs --check, --block or --no-check \"<why no check can exist>\"")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    if quest:
        row["quest"] = quest
    if not row.get("quest"):
        raise SystemExit(f"faults: {fid} is not a quest fault (give --quest <id>)")
    row["taught"] = {"skill": skill, "check": check, "block": block, "no_check": no_check, "at": today()}
    write(place, rows, places)
    _own_class(row, skill, check or block or "", repo)
    return row


def set_class(place: str, fid: str, c: str, places: Path = PLACES) -> dict:
    """Give an existing row its fault class (a known class, or `new: <a few words>`), logged; never hand-edit the jsonl."""
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    new = fault_class(c)
    old = row.get("class")
    row["class"] = new
    row.setdefault("class_log", []).append({"at": today(), "class": new, "was": old})   # no state event: not the log
    write(place, rows, places)
    return row


def _own_class(row: dict, skill: str, guard: str, repo: Path) -> None:
    """A taught row's class is owned by the skill taught: a class with no row in docs/fault-classes.jsonl gets one
    (skill, guard, owner = the skill's name), and a row with no skill is given this one, so the lesson is not owed."""
    c = row.get("class")
    if not c:
        return
    p = repo / "docs" / "fault-classes.jsonl"
    cr = [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    name = Path(skill).parent.name
    hit = next((r for r in cr if r["class"] == c), None)
    if hit is None:
        cr.append({"class": c, "times": 1, "places": row.get("place", ""), "skill": name, "section": "",
                   "guard": guard, "owner": name})
    elif not hit.get("skill"):
        hit["skill"], hit["owner"] = name, hit.get("owner") or name
    else:
        return
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in cr))


def untaught(places: Path = PLACES, place: str | None = None) -> list[tuple[str, dict]]:
    """Quest faults seen cured in the game whose class is not yet taught to the skills."""
    names = [place] if place else sorted(p.parent.name for p in places.glob(f"*/{NAME}"))
    return [(p, r) for p in names for r in read(p, places)
            if r.get("quest") and r["state"] == "seen" and not r.get("taught")]


def settle(row: dict) -> str:
    """A row's state: its last event that is not void."""
    live = [ev for ev in row["log"] if not ev.get("void")]
    return live[-1]["state"] if live else "open"


def set_origin(place: str, fid: str, kind: str, why: str, commit: str | None = None, cures: str | None = None,
               by: str = "hand", places: Path = PLACES) -> dict:
    if kind not in ORIGINS or not why:
        raise SystemExit(f"faults: origin is one of {', '.join(ORIGINS)}, with --why")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    row["origin"] = {"kind": kind, "evidence": why, "commit": commit, "cures": cures, "by": by, "at": today()}
    write(place, rows, places)
    return row


def walks(places: Path = PLACES) -> list[dict]:
    p = places / WALKS
    return [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()] if p.exists() else []


def _span(s: str) -> tuple[int, int]:
    a, _, b = s.partition("-")
    return int(a), int(b or a)


WALK_ID = re.compile(r"(\d{4}-\d{2}-\d{2})-([a-z0-9][a-z0-9-]*)-([a-z0-9][a-z0-9-]*)")


def of_day(ws: list[dict], day: str, place: str | None = None) -> list[dict]:
    """The walk records of a day (and of a place): ids `<day>-<place>-<label>`, and an old record named by its day alone."""
    return [w for w in ws if w["walk"] == day or (w["walk"].startswith(day + "-") and
                                                  (place is None or w["walk"].startswith(f"{day}-{place}-")))]


def walk(wid: str, stills: str | None = None, note: str | None = None, places: Path = PLACES, amend: bool = False,
         stills_dir: Path = STILLS, out: Path | None = None, tree: str | None = None) -> dict:
    """Record a walk: its id `<day>-<place>-<label>` (unique: an id that exists is refused unless `amend`), its stills
    and the build it saw: the plugin and world hashes are read from the stills' sidecars (every still of the range
    carries one, the same, and this tree's own build of the place); the tree hash is this tree's commit."""
    if not WALK_ID.fullmatch(wid):
        raise SystemExit(f"faults: walk id {wid!r} is not <day>-<place>-<label> (2026-12-04-proving-ground-wildlife)")
    ws = walks(places)
    plugin = world = built = None
    if stills:
        place = WALK_ID.fullmatch(wid).group(2)
        lo, hi = _span(stills)
        stamps = []
        for n in range(lo, hi + 1):
            for f in sorted(stills_dir.glob(f"{n:03d}-*.json")):
                spot = still(f.stem, stills_dir)[1]
                stamps.append(prove_build(place, f.stem, spot["worldspace"], stills_dir, out, spot))
        if not stamps:
            raise SystemExit(f"faults: no stills {stills} in {stills_dir}")
        plugins, worlds = {x["plugin"] for x in stamps}, {x["world"] for x in stamps if x.get("world")}
        if len(plugins) > 1 or len(worlds) > 1:
            raise SystemExit(f"faults: stills {stills} saw more than one build ({len(plugins)} plugins, {len(worlds)} world files): split the walk")
        plugin, world = plugins.pop(), (worlds.pop() if worlds else None)
        built = next((x["built_from"] for x in stamps if x.get("built_from")), None)
        tree = tree or built or git("rev-parse", "HEAD").stdout.strip() or None
    w = next((x for x in ws if x["walk"] == wid), None)
    if w is not None and not amend:
        raise SystemExit(f"faults: walk {wid} is recorded already ({json.dumps(w)}); --amend to change it")
    if w is None:
        w = {"walk": wid}
        ws.append(w)
    for k, v in (("stills", stills), ("plugin_hash", plugin), ("world_hash", world), ("tree_hash", tree),
                 ("built_from", built if stills else None), ("void", note)):
        if v:
            w[k] = v
    _write_walks(ws, places)
    return w


def _write_walks(ws: list[dict], places: Path) -> None:
    (places / WALKS).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sorted(ws, key=lambda x: x["walk"])))


def git(*args: str, repo: Path = REPO) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False)


def cure_commit(place: str, at: str, places: Path = PLACES, repo: Path = REPO) -> str | None:
    """The commit that landed a cure: the first commit of the place's ledger dated at or after the cured event."""
    rel = str(ledger(place, places).relative_to(repo)) if ledger(place, places).is_relative_to(repo) else None
    if rel is None:
        return None
    for ln in git("log", "--reverse", "--format=%H|%aI", "--", rel, repo=repo).stdout.splitlines():
        sha, when = ln.split("|")
        if when.replace("+00:00", "Z") >= at:
            return sha
    return None


def in_build(sha: str | None, build: str, repo: Path = REPO) -> bool:
    return bool(sha) and git("merge-base", "--is-ancestor", sha, build, repo=repo).returncode == 0


def void_walk(which: str, why: str, build: str | None = None, places: Path = PLACES, repo: Path = REPO,
              landed=None) -> dict[str, int]:
    """Set aside a walk's judgements (seen and reopened events), by its day or a still range, without deleting them.
    With --build (the commit the walk's plugin was built from), a judgement stands where the row's cure commit is an
    ancestor of it and is void otherwise; without, every judgement of the walk is void. The walk's new rows stay open,
    flagged for a retake when anything of their place was voided."""
    if not why:
        raise SystemExit("faults: void-walk needs --why")
    day = which if re.fullmatch(r"\d{4}-\d{2}-\d{2}", which) else None
    lo, hi = _span(which) if day is None else (0, 0)
    landed = landed or (lambda p, at: cure_commit(p, at, places, repo))

    def hit(still, session):
        return session == day if day else lo <= (still if still is not None else -1) <= hi
    out: dict[str, int] = {}
    for p in sorted(x.parent.name for x in places.glob(f"*/{NAME}")):
        rows, n = read(p, places), 0
        for r in rows:
            cure = None
            for ev in r["log"][1:]:
                if ev["state"] == "cured":
                    cure = ev
                if ev["state"] in ("seen", "reopened") and not ev.get("void") and hit(ev.get("still"), ev.get("session")):
                    sha = landed(p, cure["at"]) if cure else None
                    if build and in_build(sha, build, repo):
                        continue
                    ev["void"] = why + (f" (cure {sha[:9] if sha else '?'} not in build {build[:9]})" if build else "")
                    n += 1
            r["state"] = settle(r)
        for r in rows:
            if n and not r.get("retake") and hit(r["still"], spot_of(r).get("session")):
                r["retake"] = f"seen on an old build: retake ({why})"
                n += 1
        if n:
            write(p, rows, places)
            out[p] = n
    if day and not build:   # every walk of the day is void
        ws = walks(places)
        hit_ws = of_day(ws, day) or [ws.append({"walk": day}) or ws[-1]]
        for w in hit_ws:
            w["void"] = why
        _write_walks(ws, places)
    return out


def table(rows: list[dict]) -> str:
    out = []
    for r in rows:
        tile = f" {r['tile']}" if r.get("tile") else ""
        o = (r.get("origin") or {}).get("kind") or "-"
        out.append(f"{r['id']}  {r['state']:<11} {o:<10} {r['still']}{tile:<6}  {r['what'][:100]}")
    return "\n".join(out) or "(none)"


def outside(spot: dict) -> bool:
    return bool(spot.get("worldspace"))   # a room has no worldspace


def order(rows: list[dict]) -> list[dict]:
    """Nearest neighbour from the first row: the walk that is short enough."""
    left, out = list(rows), []
    while left:
        here = (spot_of(out[-1]) if out else spot_of(left[0])).get("pos") or [0.0, 0.0]
        nxt = min(left, key=lambda r: math.dist(here[:2], (spot_of(r).get("pos") or [0.0, 0.0])[:2]))
        left.remove(nxt)
        out.append(nxt)
    return out


WORLDSPACE = "ArgoniaBlackMarsh 0A000800"   # the new world's worldspace, as a still's sidecar names it


def parse_at(text: str, ground=None) -> dict:
    """A planned stand `x,y[,z]@heading[,pitch][,hour]` as a spot: z from `ground(x, y)` when left out (the retake
    drops the player from OVER above it), pitch 0, hour 12 (a look at midday) unless given."""
    where, _, look = text.partition("@")
    xyz = [float(v) for v in where.split(",")]
    hpl = [float(v) for v in look.split(",")] if look else []
    if len(xyz) not in (2, 3) or not 1 <= len(hpl) <= 3:
        raise SystemExit(f"faults: a stand is x,y[,z]@heading[,pitch][,hour], not {text!r}")
    if len(xyz) == 2:
        if ground is None:
            raise SystemExit(f"faults: {text!r} has no z and no ground was given")
        xyz.append(float(ground(xyz[0], xyz[1])))
    return {"pos": xyz, "heading": hpl[0] % 360, "pitch": hpl[1] if len(hpl) > 1 else 0.0,
            "hour": hpl[2] if len(hpl) > 2 else 12.0, "cell": None, "worldspace": WORLDSPACE, "planned": True}


def place_ground(place: str):
    """The studio's ground of the place (with its own land patch), as a height at x, y."""
    from tools.places.look.scene import Scene
    sc: list = []

    def height(x: float, y: float) -> float:
        if not sc:
            sc.append(Scene(place, [], space="exterior"))
        return sc[0].ground.height(x, y)
    return height


def stand(place: str, what: str, item: str, note: str, ats: list[str], places: Path = PLACES, ground=None,
          cell: str | None = None) -> dict:
    """A cure of an owner item that no walk still showed yet: a row cured at once, its stands the planned retake spots
    (the first the row's own spot, the rest its `also`), so `retakes` lists them as where the walking agent starts, and `state ... seen --still N`
    judges them as any row."""
    if not ats or not note or not item:
        raise SystemExit("faults: stand needs --owner-item, --note and at least one --at")
    rows = read(place, places)
    spots = [parse_at(a, None if cell else ground) for a in ats]
    for sp in spots if cell else ():   # a stand in a room: the retake goes into its cell before the position
        sp.update(cell=cell, worldspace="")
    row = {"id": f"F{len(rows) + 1:03d}", "state": "cured", "what": what, "still": None, "name": None, "tile": None,
           "spot": spots[0], "also": [{"still": None, "name": None, "spot": sp} for sp in spots[1:]], "owner_item": item,
           "check": None, "origin": {"kind": "missed", "evidence": f"owner item {item}: the owner saw it in the game", "by": "stand",
                                      "at": today()},
           "log": [{"at": today(), "state": "cured", "note": note}]}
    write(place, rows + [row], places)
    return row


def more(place: str, fid: str, ats: list[str], cell: str | None = None, places: Path = PLACES, ground=None) -> dict:
    """Further planned stands for a row already in the ledger (a thing with depth judged from two directions or more,
    a person at their hour), kept in its `also` as `stand` keeps them; in a room with `cell` (z then given)."""
    if not ats:
        raise SystemExit("faults: more needs at least one --at")
    rows = read(place, places)
    row = next((r for r in rows if r["id"] == fid), None)
    if row is None:
        raise SystemExit(f"faults: no row {fid} in {place}")
    for a in ats:
        sp = parse_at(a, None if cell else ground)
        if cell:
            sp.update(cell=cell, worldspace="")
        row.setdefault("also", []).append({"still": None, "name": None, "spot": sp})
    write(place, rows, places)
    return row


RETAKEN = ("open", "reopened", "cured")   # every row not yet seen fixed nor ruled no fault
NOT_A_PLAYERS = "stand not a player's"


def check_stands(place: str, fid: str | None = None, places: Path = PLACES) -> list[str]:
    """Each stand of a row (or of every open, reopened or cured row) measured by tools/ingame/stand_check.py: off the
    walk by more than a body, cut off from the main walk, or closed by a piece on every side and overhead. Kept on the
    row as `stand_check`, a failing stand marked "stand not a player's"; the failing stands' labels are returned.
    Measured only on the real ledgers, where the place's build is."""
    if places != PLACES:
        return []
    from tools.ingame import stand_check as SC
    rows, bad, changed = read(place, places), [], False
    for r in rows:
        if (fid and r["id"] != fid) or (not fid and r["state"] not in RETAKEN):
            continue
        got = {}
        for label, sp in SC.row_stands(r):
            v = SC.judge(place, sp)
            if v["ok"] is None:
                continue
            got[label] = {"ok": v["ok"], "why": v["why"] if v["ok"] else f"{NOT_A_PLAYERS}: {v['why']}"}
            if not v["ok"]:
                bad.append(label)
        if got and (r.get("stand_check") or {}).get("stands") != got:
            r["stand_check"] = {"at": today(), "stands": got}
            changed = True
    if changed:
        write(place, rows, places)
    return bad


def _say_bad(place: str, bad: list[str]) -> None:
    for label in bad:
        print(f"{label}: {NOT_A_PLAYERS} (python3 -m tools.ingame.stand_check {place} {label.split('-')[0]}): find a "
              f"stand a player reaches (look {place} stand --for <thing>, then faults more) before judging from it")


def _into_room(place: str, edid: str, places: Path) -> str:
    """The console line into a room: `coc` for an id the console can type, else `player.moveto` a reference inside it
    (tools/ingame/room_entry.py); where that cannot be made (no load order yet) the coc line stands, said by its cell."""
    from tools.ingame import room_entry as R
    if R.typeable(edid):
        return f"coc {edid}"
    try:
        return R.entry(place, R.space_of(edid), places)
    except ValueError:
        return f"coc {edid}"


def retake_stands(place: str, places: Path = PLACES) -> list[dict]:
    """Every open, reopened or cured row's stands, each one still to take: outside in walking order; then each room by
    its cell, its spots in walking order. A stand in a room carries the coc into its cell in the same call, so any one
    line takes the player there from anywhere. Each is {label, args (hand.ps1's), what}. A stand is where the walker
    starts: it moves, turns and steps back from it as the thing needs, and the still it judges by is what the row
    records."""
    rows = []
    for r in read(place, places):
        if r["state"] in RETAKEN and (r.get("spot") or {}).get("pos"):
            # where the walker last judged it from (a reopen's stills), else where it was first seen and planned
            last = r.get("stand") or {"spot": r["spot"], "also": r.get("also") or []}
            rows.append({**r, "spot": last["spot"]})
            # each further stand the row was judged from is retaken too: a cure is seen only when no angle shows it
            rows += [{**r, "id": f"{r['id']}-{chr(98 + i)}", "spot": e["spot"]} for i, e in enumerate(last["also"])
                     if (e.get("spot") or {}).get("pos")]
    def shot(r: dict) -> dict:
        s = r["spot"]
        x, y, z = s["pos"]
        hour = s.get("hour", 12) if s.get("planned") else 12   # at midday, as a look is taken, or a planned stand's hour
        cmd = f"pos={x:.1f},{y:.1f},{z + OVER:.1f}|drop=1|angle={s['pitch']},{s['heading']}|view=first|hour={hour:g}"
        args = {"Cmd": cmd, "Wait": True}
        room = None if outside(s) else s.get("cell")
        if room:   # a jump of position stays in the cell the player is in: a stand in a room goes into the room first
            args = {"Console": _into_room(place, room.split()[0], places), **args}
        return {"label": f"retake-{place}-{r['id']}", "args": args, "what": r["what"][:60],
                "place": place, "row": r["id"], "state": r["state"], "room": room}
    out_rows = [r for r in rows if outside(spot_of(r))]
    rooms: dict[str, list[dict]] = {}
    for r in rows:
        if r not in out_rows:
            rooms.setdefault(spot_of(r).get("cell") or "", []).append(r)
    out = [shot(r) for r in order(out_rows)]
    for cell, rs in sorted(rooms.items()):
        out += [shot(r) for r in order(rs)]
    return out


def retakes(place: str, places: Path = PLACES, judge: bool = True) -> list[str]:
    """The stands as hand.sh calls, the list a walking agent starts from: it makes each move by hand and looks at each still before the next.
    judge=False reads the stands' marks as the ledger holds them (each written when its row was added, judged, moved or
    begun) and measures nothing: what a listing of every card uses, in seconds."""
    lines = []
    if judge:
        check_stands(place, places=places)
    marks = {r["id"]: (r.get("stand_check") or {}).get("stands") or {} for r in read(place, places)}
    for st in retake_stands(place, places):
        m = marks.get(st["row"].split("-")[0], {}).get(st["label"].rsplit(f"{place}-", 1)[-1]) or {}
        if m.get("ok") is False:
            lines.append(f"# {st['label']}: {m['why']}; find a stand a player reaches (look {place} stand --for "
                         f"<thing>, then faults more)   # {st['what']}")
            continue
        a = st["args"]
        arg = " ".join(f"-{k} '{a[k]}'" for k in ("Console", "Cmd") if k in a)
        lines.append(f"tools/ingame/hand.sh {st['label']} {arg} -Wait   # {st['what']}")
    return lines


def tally(places: Path = PLACES, place: str | None = None) -> str:
    names = [place] if place else sorted(p.parent.name for p in places.glob(f"*/{NAME}"))
    out = []
    for p in names:
        rows = read(p, places)
        by = {s: sum(r["state"] == s for r in rows) for s in STATES}
        out.append(f"{p}: {len(rows)} rows; " + ", ".join(f"{k} {v}" for k, v in by.items()))
        sess: dict[str, dict[str, int]] = {}
        for r in rows:
            for ev in r["log"]:
                if ev.get("void"):
                    continue
                day = ev.get("session") or (spot_of(r).get("session") if ev["state"] == "open" and ev.get("still") == r["still"] else None)
                if day:
                    c = sess.setdefault(day, {})
                    c[ev["state"]] = c.get(ev["state"], 0) + 1
        for day, c in sorted(sess.items()):
            out.append(f"  walk {day}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    return "\n".join(out) or "(no ledgers)"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m tools.ingame.faults", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="verb", required=True)
    a = sub.add_parser("add")
    a.add_argument("place"); a.add_argument("--still", help="the still's number, or its name's start")
    a.add_argument("--unseen", action="store_true", help="a fault found in the records with no still yet (its evidence says where)"); a.add_argument("--tile")
    a.add_argument("--also", action="append", help="another still of the same thing from another stand (repeat for each)")
    a.add_argument("--what", required=True); a.add_argument("--owner-item"); a.add_argument("--check")
    a.add_argument("--forced", help="a block: the console command the walk passed it with, going on behind it")
    a.add_argument("--quest", help="the quest or proving-ground station whose walk found it (a quest fault)")
    a.add_argument("--origin", required=True, choices=ORIGINS)
    a.add_argument("--class", dest="fclass", help="the fault's kind, from python3 tooling/skill_lessons.py classes, or "
                   "`new: <a few words>`")
    a.add_argument("--earlier", "--card", dest="earlier", required=True,
                   help="the card whose work this checks: an earlier row (F012: reopened with this still, no new row) or a "
                   "work-pile card (ask:<slug>, quest:<code>, item:<issue>.<k>, talk:<place>: the row is a check of it and "
                   "reopens it, never a card of its own); 'none' only with --new or --later")
    a.add_argument("--new", choices=NEW_CLASSES, help="with --earlier none: a truly new thing, of one of the owner's two "
                   "classes (it stops a player going on, or it looks very visually broken): its own card")
    a.add_argument("--later", action="store_true", help="with --earlier none: new but not of those classes: kept on the later "
                   "list (docs/later.jsonl), outside the work and the lines")
    a.add_argument("--why", help="with --new or --later: why")
    a.add_argument("--doubt", help="the ways this look could be wrong (that would reverse the verdict) and the check done for each, or 'none: <why>'")
    a.add_argument("--topics", help="a person's whole topic list (`hand.sh topics`, filled): a fault saying a topic, sale "
                   "or barter is missing must carry it")
    a.add_argument("--route-evidence", help="a file holding the route measurement (tools.places reach, probe --mesh) a fault of the "
                   "kind unreachable / blocked / no way to must carry; never judged by a walk in the game")
    a.add_argument("--origin-evidence", required=True, help="what shows it: the commit and the row it cured, or the earlier still")
    sub.add_parser("deployed", help="record the places deploy of out/places/plugin (places_deploy.sh runs it)").add_argument(
        "--out", help="the folder whose places/plugin was laid (places_deploy.sh's staged copy)")
    sub.choices["deployed"].add_argument("--from-machine", action="store_true",
                                         help="record the plugin the game machine holds, fetched back (read only)")
    sub.choices["deployed"].add_argument("--commit", help="the commit the laid build was made from (a sealed build's)")
    li = sub.add_parser("list")
    li.add_argument("place"); li.add_argument("--state", choices=STATES)
    s = sub.add_parser("state")
    s.add_argument("place"); s.add_argument("id"); s.add_argument("to", choices=("cured", "seen", "reopen", "not-a-fault"))
    s.add_argument("--note"); s.add_argument("--why"); s.add_argument("--still"); s.add_argument("--what")
    s.add_argument("--forced", help="the console command this look needed past a block (a forced look is never seen)")
    s.add_argument("--doubt", help="the ways this look could be wrong (that would reverse the verdict) and the check done for each, or 'none: <why>'")
    tr = sub.add_parser("trial", help="one in-game trial of a fault's cause, with its prediction, into the fault's trials file")
    tr.add_argument("place"); tr.add_argument("id"); tr.add_argument("--what"); tr.add_argument("--on")
    tr.add_argument("--toggles", help="the console toggles in force (tgm, tdetect, tcl, sneaking ...), each on or off")
    tr.add_argument("--predict", help="what the walker expects, written before the trial"); tr.add_argument("--result")
    tr.add_argument("--still"); tr.add_argument("--close", choices=("proven", "not-found", "files-side"))
    tr.add_argument("--kind", choices=KINDS, default="live", help="live: in the running game; files: a reading of the "
                    "place's files, the built records or the code (no still, no toggles)")
    tr.add_argument("--proven-by", type=int); tr.add_argument("--opposite", type=int); tr.add_argument("--why")
    tr.add_argument("--move", metavar="REF", help="a visual fault: the ref a trial will move by console (before the first move)")
    tr.add_argument("--placed", metavar="REF", help="a visual fault: a ref a trial placed (deleted at the restore)")
    tr.add_argument("--cell", help="with --move/--placed: the cell it stands in"); tr.add_argument("--orig")
    tr.add_argument("--restore", action="store_true", help="every moved thing put back and every placed thing deleted")
    tr.add_argument("--then", help="with --restore: last-clean-save or fresh-game, how the walk goes on")
    s.add_argument("--cure", help="cured: the commit the cure landed in (default: this tree's HEAD)")
    s.add_argument("--also", action="append", help="another still from another stand (repeat for each)")
    nt = sub.add_parser("note", help="a free note on a row, kept in its note (never in its log)")
    nt.add_argument("place"); nt.add_argument("id"); nt.add_argument("--text", required=True)
    ac = sub.add_parser("accept", help="closed as it is on the owner's word (a one-off: no rulings row)")
    ac.add_argument("place"); ac.add_argument("id"); ac.add_argument("--words", required=True)
    ac.add_argument("--source", required=True); ac.add_argument("--still")
    pl = sub.add_parser("belongs", help="say where an existing row stands: a check of its card, a new card, or the later list")
    pl.add_argument("place"); pl.add_argument("id"); pl.add_argument("--card")
    pl.add_argument("--new", choices=NEW_CLASSES); pl.add_argument("--later", action="store_true"); pl.add_argument("--why")
    lk = sub.add_parser("look", help="an open row whose one step is the walk's look: waits for its walk, nothing to fix")
    lk.add_argument("place"); lk.add_argument("id"); lk.add_argument("--why", required=True)
    ro = sub.add_parser("reopen", help="open a row again on a ruling, with no still")
    ro.add_argument("place"); ro.add_argument("id"); ro.add_argument("--ruling", required=True)
    mo = sub.add_parser("more", help="further planned stands for a row already in the ledger")
    mo.add_argument("place"); mo.add_argument("id"); mo.add_argument("--at", action="append", required=True)
    mo.add_argument("--cell", help="a room's cell (each --at then gives z)")
    st = sub.add_parser("stand", help="a cured row for an owner item, its stands planned (no still yet)")
    st.add_argument("place"); st.add_argument("--what", required=True); st.add_argument("--owner-item", required=True)
    st.add_argument("--note", required=True, help="the cure that landed"); st.add_argument("--at", action="append", required=True)
    st.add_argument("--cell", help="a room's cell, as a still names it (ANP_StewPot 1B0153FE); each --at then gives z")
    r = sub.add_parser("retakes", aliases=["retake"])
    r.add_argument("place"); r.add_argument("--sh", help="also write the calls to this file, to run with bash")
    t = sub.add_parser("tally")
    t.add_argument("place", nargs="?")
    pr = sub.add_parser("propose", help="print the origin the evidence gives (default: the rows of the latest walk)")
    pr.add_argument("place"); pr.add_argument("ids", nargs="*"); pr.add_argument("--set", action="store_true", help="also set it")
    og = sub.add_parser("origin")
    og.add_argument("place"); og.add_argument("id"); og.add_argument("kind", choices=ORIGINS); og.add_argument("--why", required=True)
    og.add_argument("--commit"); og.add_argument("--cures")
    wk = sub.add_parser("walk")
    wk.add_argument("id", help="<day>-<place>-<label>, unique"); wk.add_argument("--amend", action="store_true"); wk.add_argument("--stills")
    vw = sub.add_parser("void-walk")
    vw.add_argument("which", help="the walk's day or a still range such as 823-891"); vw.add_argument("--why", required=True)
    vw.add_argument("--build", help="the commit the walk's plugin was built from: judgements of cures in it stand")
    ch = sub.add_parser("churn", description="Churn verdicts" + FO.__doc__.split("Churn verdicts")[1],
                        formatter_class=argparse.RawDescriptionHelpFormatter)
    ch.add_argument("place", nargs="?"); ch.add_argument("--json", action="store_true")
    te = sub.add_parser("teach", help="the skill line and check that now cover a quest fault's class")
    te.add_argument("place"); te.add_argument("id"); te.add_argument("--skill", required=True)
    te.add_argument("--check"); te.add_argument("--block"); te.add_argument("--no-check"); te.add_argument("--quest")
    cl = sub.add_parser("class", help="give an existing row its fault class (never hand-edit the jsonl)")
    cl.add_argument("place"); cl.add_argument("id"); cl.add_argument("fclass", metavar="class")
    ut = sub.add_parser("untaught", help="closed quest faults whose class no skill line or check covers yet")
    ut.add_argument("place", nargs="?")
    o = ap.parse_args(argv)
    if o.verb == "add":
        if (o.still is None) != o.unseen:
            raise SystemExit("faults add: give --still, or --unseen for a fault no still shows yet")
        why = belonging(o.earlier, o.new, o.later, o.why)
        if why:
            raise SystemExit(f"faults add: {why}")
        if o.earlier and o.earlier != "none" and re.fullmatch(r"F\d+", o.earlier):
            if o.still is None:
                raise SystemExit(f"faults add: {o.earlier} is reopened with the still that shows the fault: give --still")
            move(o.place, o.earlier, "reopen", None, o.still, o.what, also=o.also, forced=o.forced, doubt=o.doubt)
            print(f"{o.earlier} reopened (a failed cure of an earlier row, not a new one)")
            _say_bad(o.place, check_stands(o.place, o.earlier))
            return
        if not o.fclass and not (o.earlier and re.fullmatch(r"F\d+", o.earlier)):
            raise SystemExit("faults add: --class names the fault's kind (python3 tooling/skill_lessons.py classes), or "
                             "`new: <a few words>`: the tick reads a kind seen twice against the skill that should stop it")
        row = add(o.place, None if o.unseen else o.still, o.what, o.tile, o.owner_item, o.check, origin=o.origin, evidence=o.origin_evidence, also=o.also, route_evidence=o.route_evidence, forced=o.forced, fclass=o.fclass, topics=o.topics, doubt=o.doubt)
        refound = row.pop("refound", False)
        if not refound:   # a new row stands where the work says: a check of its card, new, or on the later list
            place_row(o.place, row["id"], o.earlier, o.new, o.later, o.why)
        if o.quest:
            rows = read(o.place)
            next(r for r in rows if r["id"] == row["id"])["quest"] = o.quest
            write(o.place, rows)
        print(f"{row['id']} " + ("opened again (the same fault as before, not a new one)" if refound else f"open: {row['name'] or 'unseen'}"))
        _say_bad(o.place, check_stands(o.place, row["id"]))
    elif o.verb == "deployed":
        if o.from_machine:
            import tempfile
            o.out = str(stage_from_machine(Path(tempfile.mkdtemp(prefix="faults-stage-"))))
        try:
            r = record_deploy(Path(o.out) if o.out else None, commit=o.commit)
        finally:
            if o.from_machine:
                import shutil
                shutil.rmtree(o.out, ignore_errors=True)
        print(f"places deploy recorded: plugin {r['esp_sha256'][:12]}, world {(r['world_sha256'] or '')[:12]}, {len(r['places'])} places, {r['commit'][:9]}")
    elif o.verb == "list":
        print(table([x for x in read(o.place) if not o.state or x["state"] == o.state]))
    elif o.verb == "state":
        row = move(o.place, o.id, o.to, o.note or o.why, o.still, o.what, also=o.also, cure=o.cure, forced=o.forced,
                   doubt=o.doubt)
        print(f"{row['id']} {row['state']}")
        if o.to == "seen":
            sys.path.insert(0, str(REPO / "tooling"))
            import skill_lessons
            note_ = skill_lessons.unproven_note(row.get("class") or "")
            if note_:
                print(note_)
        if o.to == "reopen":
            _say_bad(o.place, check_stands(o.place, o.id))
    elif o.verb == "trial":
        if o.move or o.placed:
            if not o.cell:
                raise SystemExit("faults trial --move/--placed: --cell (the cell the thing stands in)")
            print(trial_move(o.place, o.id, o.move or o.placed, o.cell, o.orig or "", placed=bool(o.placed)))
            return
        if o.restore:
            if o.then not in ("last-clean-save", "fresh-game"):
                raise SystemExit("faults trial --restore: --then last-clean-save|fresh-game")
            lines = restore_lines(o.place, o.id)
            for ln in lines:
                r = subprocess.run([str(REPO / "tools/ingame/hand.sh"), f"restore-{o.id}", "-Console", ln],
                                   capture_output=True, text=True)
                if r.returncode:
                    raise SystemExit(f"faults trial --restore: hand.sh refused ({(r.stderr or r.stdout).strip()[-200:]})")
            n = restored(o.place, o.id, o.then or "")
            print(f"{n} move(s) put back; take a still from the fault's stand to prove it, then go on from "
                  f"{'the last clean save' if o.then == 'last-clean-save' else 'a fresh game'}")
            return
        if o.close:
            print(trials_close(o.place, o.id, o.close, o.why, o.proven_by, o.opposite))
        else:
            print(trial(o.place, o.id, o.what, o.on, o.toggles, o.predict, o.result, o.still or "", kind=o.kind)[1])
    elif o.verb == "accept":
        r = accept(o.place, o.id, o.words, o.source, int(o.still) if o.still else None)
        print(f"{r['id']}: accepted as it is on the owner's word")
    elif o.verb == "belongs":
        why = belonging(o.card or "none", o.new, o.later, o.why)
        if why:
            raise SystemExit(f"faults belongs: {why}")
        r = place_row(o.place, o.id, o.card, o.new, o.later, o.why)
        print(f"{r['id']}: " + (f"a check of {r['card']}" if r.get("card") else f"new ({r['new']['class']})" if r.get("new")
                                else "on the later list"))
    elif o.verb == "look":
        r = look_only(o.place, o.id, o.why)
        print(f"{r['id']}: a look in the game only; waits for its walk")
    elif o.verb == "note":
        row = note(o.place, o.id, o.text)
        print(f"{row['id']} noted")
    elif o.verb == "reopen":
        row = reopen_by_ruling(o.place, o.id, o.ruling)
        print(f"{row['id']} {row['state']}")
    elif o.verb == "more":
        row = more(o.place, o.id, o.at, o.cell, ground=None if o.cell else place_ground(o.place))
        print(f"{row['id']} {1 + len(row['also'])} stands")
        _say_bad(o.place, check_stands(o.place, o.id))
    elif o.verb == "stand":
        row = stand(o.place, o.what, o.owner_item, o.note, o.at, ground=None if o.cell else place_ground(o.place), cell=o.cell)
        print(f"{row['id']} cured, {1 + len(row['also'])} stands")
        _say_bad(o.place, check_stands(o.place, row["id"]))
    elif o.verb in ("retakes", "retake"):
        lines = retakes(o.place)
        text = "\n".join(lines)
        if o.sh:
            Path(o.sh).write_text("#!/usr/bin/env bash\nset -e\ncd " + str(REPO) + "\n" + text + "\n")
        print(text or "(nothing cured)")
    elif o.verb == "propose":
        rows = read(o.place)
        last = max((spot_of(r).get("session") or "" for r in rows), default="")
        for r in [r for r in rows if (r["id"] in o.ids if o.ids else spot_of(r).get("session") == last)]:
            built = next((w.get("built_from") for w in of_day(walks(), spot_of(r).get("session") or "", o.place)
                          if w.get("built_from")), None)
            p = FO.propose(o.place, r, rows, PLACES, STILLS, build=built)
            if r.get("retake"):
                p["evidence"].append(r["retake"])
            print(f"{r['id']}: {p['origin']}" + (f" ({p['commit']}, cures {p['cures']})" if p.get("commit") else "") + f"  {r['what'][:80]}")
            for ln in p["evidence"]:
                print("   " + ln)
            if o.set and p["origin"]:
                set_origin(o.place, r["id"], p["origin"], "; ".join(p["evidence"]), p.get("commit"), p.get("cures"), by="propose")
    elif o.verb == "origin":
        set_origin(o.place, o.id, o.kind, o.why, o.commit, o.cures)
        print(f"{o.id} {o.kind}")
    elif o.verb == "walk":
        print(json.dumps(walk(o.id, o.stills, amend=o.amend)))
    elif o.verb == "void-walk":
        print(json.dumps(void_walk(o.which, o.why, o.build)))
    elif o.verb == "churn":
        names = [o.place] if o.place else sorted(p.parent.name for p in PLACES.glob(f"*/{NAME}"))
        c = FO.churn(PLACES, names, walks())
        print(json.dumps(c, indent=1, default=str) if o.json else FO.churn_text(c))
        left = untaught(place=o.place)
        if left and not o.json:
            print(f"untaught quest faults {len(left)}: " + ", ".join(f"{p} {r['id']}" for p, r in left))
    elif o.verb == "teach":
        row = teach(o.place, o.id, o.skill, o.check, o.block, o.no_check, o.quest)
        print(f"{row['id']} taught: {row['taught']['skill']}")
    elif o.verb == "class":
        row = set_class(o.place, o.id, o.fclass)
        print(f"{row['id']} class: {row['class']}")
    elif o.verb == "untaught":
        left = untaught(place=o.place)
        for p, r in left:
            print(f"{p} {r['id']} {r['quest']}: {r['what'][:90]}")
        return 1 if left else 0
    else:
        print(tally(place=o.place))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
