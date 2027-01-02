# Order: the kit imperial-frontier to 95, by what Truowa uses first

2 January 2027, from Truowa's agent. For one cloud session on `jtattersall09403/codex-city-kit-builder`, Opus 5.6, medium effort, no connectors.

Branch `kits/id-imperial-frontier` from `origin/main` (c6e2e3d8d or later), with a draft pull request. Read first, in this order: `AGENTS.md`, `docs/identities/README.md`, `docs/light-kit.md`, `docs/cost.md`, `docs/studies.md`, `docs/solved-materials.md`, `docs/layout.md`, `docs/handover.md`, `docs/argonia.md`. They bind you, the owner's words in them above all.

**Why now.** Truowa is a town on one great wooden floor over a lake, and main quest 5 needs it. Its merchants' houses come from this kit, which stands at 90. The owner's rule: whoever builds with a kit under 95 brings it to 95 in the same work. The kits' work is paused apart from what a place he has ordered needs, so you make what is listed here and nothing else.

**No Fal and no picture maker.** Nothing is generated. Each scene and room is read against a study that exists: `docs/identities/stilt-reed/studies/lake.jpg` and `RoseHouse.jpg` for plaster, timber and rooms; `docs/identities/imperial-workings/studies/sinking-fort.jpg` for brick and stone.

**What never changes.** Gideon is in the game. None of its models, sheets, rooms or records changes: new work is new functions. You don't touch `kits/argonian-stilt-reed`, `kits/floating` or `cities/truowa`, where Truowa's agent works.

## What to make

In a new file, `kits/blackwood/lakeside.py`, on `kits/core/lite` (its `mesh`, `nif`, `works`, `wares`), with sheets painted by the library's painters to look like Gideon's own brick, ashlar, ochre plaster and turned joinery. Each part is made for its general case: its sizes, storeys, wash, wear and seed are arguments, and nothing of Truowa is in it. Other places that will call them: Blackrose, Soulrest, Lilmoth, Archon, Alten Corimont, Slough Point.

| Part | Truowa's own measures, in metres | What it is |
|---|---|---|
| `merchant(w, depth, floors, wash, seed)` | 9.0 wide, 7.2 deep, 3 floors of 2.8, door in the front at the left third, a side door | An Imperial merchant's house with no stone in it, fit to stand on a wooden floor: ochre plaster between dark posts, a gallery with turned balusters on the second floor, a hipped tile roof with finials, patched with reed at one corner. Under 20,000 triangles and 9 sheets |
| `store(w, depth, bays, seed)` | 14.4 by 9.6, one high storey of 4.2 with a loft, cart doors 2.4 wide in a long side, a small door in the end | A salt store on the shore: brick piers on an ashlar foot, brick between with white salt creeping up it, a lifting beam over the cart doors, tile roof |
| `forge_house(w, depth, seed)` | 9.6 by 7.2, its front open to the yard under a tiled lean-to 3 deep, one closed room behind | A smithy: brick hearth and a chimney that stands clear of the roof, ashlar floor, timber front |
| `shrine(seed)` | 1.6 wide, 2.4 high | A small ashlar niche with a tiled hood and an offering ledge, empty: the game's own shrine of Zenithar is stood in it |
| The rooms that belong to them | the same plans, each floor of the merchant's house in one interior with its stairs; the store with its loft, a strongroom with a door of its own, and a stair down to a cellar 7 by 5 that is flooded to 0.5 deep; the smith's back room | Built and furnished with their shells: fixed furniture, hearths, lamps, and goods made by the kit. Loose things are the game's own, by `kits/core/furnish/held.json` and `measures.jsonl`. The store's cellar has an opening 1.4 wide in one wall for a grate |

How a part hands itself over, so that it can be stood in a town: a function gives a `house.House`-like object or a `Mesh` in metres, front to -y, its middle at the origin and its floor at z = 0; `doors()` gives each door's foot, turn and leaf. Follow `kits/argonian-stilt-reed/lake.py` (`narrow`, `crane_house`, `panel`), which Truowa's other houses come from, and write the calls in `kits/blackwood/USE.md` with one worked example.

## The show, and the bar

`cities/show-imperial-frontier`: one scene, **LakeShore** (the store, the smithy and its yard, the shrine, and the merchant's house on a low wooden floor beside them), and four rooms, **Merchant**, **Store**, **Cellar** and **Smithy**. The register's row gets the folder in `folders`, so the score writes itself. Each is at 95 when a fresh reader's squares say so (`tools/closeup.py`, `tools/ownlook.py`), and so is the kit then. Gideon's own scenes stay as they are.

Not in any of it: anything Nordic, a fire on bare planks, a tally board, a ledger or an office of dues, a banner, a slave's or a prisoner's thing, a book used as a building material. Every door can be used and stands at the size of a person; every stair has headroom the whole way.

## In what order

1. `merchant` outside, and push. Truowa's street waits on it.
2. `store` and `forge_house` outside, `shrine`, and push.
3. The rooms: Smithy, Merchant, Store, Cellar.
4. The readings, to 95. The export (`python tools/export.py push show-imperial-frontier`) after each thing that passes.

Push at least every 20 minutes. Comment one line on the pull request when 1 and 2 are on the branch: Truowa's agent takes them from there. Put the finished kit on main yourself when it has passed. Decide from the files and carry on; write each decision with its reason in `docs/identities/imperial-frontier/handover.md`. You wait for nobody.
