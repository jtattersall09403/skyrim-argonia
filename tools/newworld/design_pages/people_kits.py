"""The review page of the kits for every people (issue 168): by kit and people, a chosen few finished scenes, each with its pictures and a walk in 3D.

    ~/.argonia/venv/bin/python -m tools.newworld.design_pages.people_kits <checkout of the city kit> [OUT folder]     default out/newworld/people-kits

A lane's scenes are `cities/show-<lane>/scenes.json` of the checkout, those marked `review`; what the page shows of them is packed by its
`python tools/explore.py show-<lane> --pictures` into `work/explore/show-<lane>/`. A lane with nothing packed is left off, and its peoples say so.
The names, ideas and lanes of the peoples are read from newworld/sources/styles/identities.json and KITS below. `publish.json`
beside the page lists every file to send. His notes are in the page's own database, collection `notes`: `scene-<lane>-<scene>` and `kit-<lane>`
({note, verdict: up|down}), `spot-*` ({kit, scene, spot, note}; `deleted` ones are gone) and `done` ({at}), read with db_list."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIMIT = 500         # an artifact holds 512 files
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


def data(kit: Path, out: Path) -> dict:
    who = {p["id"]: p for p in json.loads((ROOT / "newworld/sources/styles/identities.json").read_text())["peoples"]}
    kits, lane_of = [], {p: k for k, v in KITS.items() for p in v[2].split()}
    for lane, (name, line, peoples) in KITS.items():
        src, city = kit / "work/explore" / f"show-{lane}", kit / "cities" / f"show-{lane}"
        if not src.is_dir() or not (city / "scenes.json").exists():
            continue
        every = json.loads((city / "scenes.json").read_text())["scenes"]
        dst, scenes = out / "x" / f"show-{lane}", []
        shutil.copytree(src, dst, dirs_exist_ok=True)
        for s in every:
            pics = [(v["name"], dst / "pictures" / f"{s['id']}-{n}.jpg") for n, v in enumerate(s["views"], 1)]
            pics = [{"name": n, "src": str(p.relative_to(out))} for n, p in pics if p.exists()]
            if s.get("review") and pics:
                scenes.append({k: s[k] for k in ("id", "title", "line", "peoples")} | {"pictures": pics, "walk": (dst / s["id"]).is_dir()})
        rest = [s["title"] for s in every if not s.get("review")]
        if scenes:
            kits.append({"id": lane, "name": name, "line": line, "base": f"./x/show-{lane}/", "scenes": scenes, "peoples": [{"name": who[p]["name"], "idea": who[p]["idea"]} for p in peoples.split()],
                         "also": ("Also built from this kit, and not shown here: " + "; ".join(t[0].lower() + t[1:] for t in rest) + ".") if rest else ""})
    done = {k["id"] for k in kits}
    names = [{"id": p["id"], "name": p["name"], "kit": lane_of[p["id"]] if lane_of[p["id"]] in done else None} for p in who.values()]
    n = sum(len(k["scenes"]) for k in kits)
    return {"kits": kits, "peoples": names, "hero": kits[0]["scenes"][0]["pictures"][0]["src"] if kits else "",
            "lead": f"{n} finished scenes from {len(kits)} of {len(KITS)} kits. Furniture and small things in the 3D walk are plain stand-ins at their true size; the game's own pieces take their places later."}


def main(argv: list) -> int:
    kit, out = Path(argv[0]), Path(argv[1]) if len(argv) > 1 else ROOT / "out/newworld/people-kits"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    got = data(kit, out)
    js = kit / "viewer/explorer/explorer.js"
    if js.exists():
        shutil.copy(js, out / "x/explorer.js")
    page = Path(__file__).with_suffix(".html").read_text()
    (out / "index.html").write_text(page.replace("/*DATA*/null", json.dumps(got, ensure_ascii=False).replace("<", "\\u003c")))
    files = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    (out.parent / "people-kits-publish.json").write_text(json.dumps([{"as": f, "path": str(out / f)} for f in files], indent=0))
    print(len(files), "files,", sum((out / f).stat().st_size for f in files) >> 20, "MB,", got["lead"])
    if len(files) > LIMIT:
        print("too many files for one page:", len(files), "of", LIMIT)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
