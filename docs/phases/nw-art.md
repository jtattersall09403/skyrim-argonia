# New art, delivered through the world build

The owner, issue #94, 2026-11-30:

"Asset explorer pinch to zoom no longer working.
Upscaled root house came out with most of its texture just flat grey, presumably not loaded properly. And with these textures remember that each model is very much not just one texture!
Candidates:
• Faction emblems: approve
• shop and trade signs: approve
• bells: reauthor the quest hooks to not need them. Those quest hooks on places haven't been properly authored anyway, they were just quick rough ideas from the map maker. You can give them entirely different hooks that don't depend on anything we don't have
• eye of Argonia: approve.
• whip: Animated armoury has whips so use those, don't create new.
• tailfall carvings: approved in theory but let's just do them at the point we actually need them. Record this in the phase plan (I guess the "build everywhere else" one) so we pick it up there.
• tribes signature weapons (claw, rapier, halberd): approved but keep a record of the stand ins so we can easily switch back if I don't like them. The glaive currently in the asset explorer has slightly weird proportions, the pole looks too chunky like it wouldn't really fit in the hand; with all of these measure against the Skyrim models to make sure they will fit and get held correctly.
• Root-overgrown Xanmeer pieces (six, in the mossy and silted states we already make) - let's try this out when we need to, I.e. when we get to the point of actually building one of these. Make it so that I am reminded to make this judgment at the appropriate point when we are drafting/building those places without me having to remember.
• The Root's chamber: approve, as above, do when we need to, make it so I don't ha e to remember.
• Argonian room kit - seems to me that we definitely should have this and be using it from now. Sharing 13 interiors amongst 500 buildings is not going to feel very interesting for the player.
Root folk's houses: rewrite to fit what we have.
Project tamriel's interior guides: fold into what we are doing on interiors for places drafting (and the Argonian rooms kit above, these things need to be merged together).
Subject to the above, I approve the proposal (rewrite it once more per above feedback). Write a new world phase plan for it in the same style and format as the others, with a link to the proposal. Decide what should be delivered now and what later (at various points, decide when). Make it so I won't have to remember to ask and the stuff will just get done when it needs to be as we progress through the build."

## Added by the lead

The full proposal, rewritten to his rulings: [research/new-art/PROPOSAL.md](../research/new-art/PROPOSAL.md), with its
evidence beside it. What is made at a place's draft is data in
[`newworld/sources/art/at-draft.json`](../../newworld/sources/art/at-draft.json), keyed on each place's record (its id
or the words of its notes); `place-plan` runs `python3 -m tools.newart.at_draft <place>` at step 3, so the drafter of
such a place stops there, makes the trial and returns the owner's check to the lead, who posts it on #94, without anyone remembering. The made weapons'
stand-ins and how to switch back: [`newworld/sources/art/weapon-stand-ins.json`](../../newworld/sources/art/weapon-stand-ins.json).
How Skyrim holds a weapon, measured: [research/new-art/weapon-measures.md](../research/new-art/weapon-measures.md). The
Argonian room kit's pieces: [`newworld/sources/rooms/argonian-kit.json`](../../newworld/sources/rooms/argonian-kit.json),
used by `place-rooms` from now.

**When.** *now*: done in this phase's first lane. *stack*: the commit series on branch `art-stack`, landed after the
move of the world's origin (#111), because it changes what world stages read (the place research records, the culture
table, the mod list). *make 1*: the first making lane after *stack*, one deliver lane for the flat pictures (emblems
and the signs' marks), shown to the owner as one sheet. A phase name (nw-06 to nw-12) means the work is met in that
phase, by the row pointing here from its file; *at draft* means at the draft of the places `at-draft.json` names,
whichever phase drafts them.

**Money.** The proposal's whole programme is about $32 of Fal fees, less the bells ($2) and the whip ($1.50): about
$28. Spent so far: about $2.33 (29 November's trials, $0.75; 30 November's upscale of the Root house, $0.01; *make 1*, $1.57: 19 stencil pictures at $0.08 and four sharpening runs).

**Status** is the last column: `done`, `owed` or `in <lane>`; it moves in the commit that does the work.

## The actions

| # | The owner's bullet | Action | Needs first | When | Pointer | Status |
|---|---|---|---|---|---|---|
| A1 | all | His rulings recorded in owner-rulings and owner-bar where they touch writing | his reply | now | docs/owner-rulings.md | done (24a8a0b45) |
| A2 | all | CLAUDE.md's "never make art" line says what he approved: art only as this phase schedules it | A1 | now | CLAUDE.md | done |
| A3 | all | The proposal rewritten whole as current truth | A1 | now | research/new-art/PROPOSAL.md | done |
| A4 | pinch to zoom | The asset explorer's two-finger pinch on a phone zooms again (the orbit controls' zoom had been switched off with the wheel); a touch test in the gate; the lead republishes to its url | none | now | tools/newart/asset_explorer_page.html; tools/tests/test_newart_explorer_pinch.py | done (e9db907a4); republish owed |
| A5 | the grey Root house; "not just one texture" | The upscale redone over both of the Root house's textures (the first had sent a capture sheet in place of its colour texture); `tools/newart/upscale.py` covers every texture of every material, caps at 4,096 pixels (the game's measured ceiling) and refuses a copy that is not the same picture made larger; the standard step of section 10 | none | now | tools/newart/upscale.py; PROPOSAL §10 | done (600774fbb); republish owed |
| A7 | shop and trade signs | By the table of building styles against trades, cell by cell ([signs-how-skyrim-does-it](../research/new-art/signs-how-skyrim-does-it.md) §4 and §7, `newworld/sources/art/sign-table.json`): 16 cells hang held signs, 2 hang the nearest held banner that the owner sees hung before it is settled (Archon's spell seller: the Telvanni banner; its fletcher: the weapons and armour banner), and 12 need 7 things made: six trade marks for the Argonian and BM&V towns, each in two accepted kinds made by the Argonian marks lane (a mark on Mud Mother Grove's held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind), and the Topal Bay Company's ship on a blank Imperial and timber board sign at the Company house in Gideon. A drafter chooses case by case: the disc or the trade banner in an Argonian or BM&V town; at an Imperial or timber inn, Jokerine's held inn board (`Pt 17 Generic Signs/SignInn.nif`) where it fits the place's culture. Archon hangs Journey to Baan Malur's own Morrowind shop banners, which a drafter places as the mod's own movable statics by form id (`MorrowindSmithBanner` 0529C9, `MorrowindCornerclubBanner` 226D3C, `MorrowindClothierBanner` 0529BD, `MorrowindBooksBanner` 014EDC, `MorrowindAlchemyBanner` 0529C8, `MorrowindGoodsBanner` 00AC74, `MorrowindTelvanniBanner` 10C88C, all in Journey to Baan Malur.esp): the vanilla Whiterun hall banner with the mod's texture set, so no record of ours is made; flat on the hall wall beside the door, its top about 3.4 m up, the reference turned 37 degrees to hang straight (the model's rest pose leans), in place of Raven Rock's two banners (accepted where they are appropriate); villages, hamlets, outposts, camps, forts and ships hang none. Made with Fal, with the held piece's own painted mark as the style reference ([sign-design-brief](../research/new-art/sign-design-brief.md) for what each mark is); the method is chosen on the first mark (the sap seller's) by his look, then the rest made one at a time, each beside its comparator. A disc hangs as `tools/newart/hang.py` builds it: King of the Murkmire's `stockadewoodbeamshort01` at scale 0.6 out from the wall or post, its top at 2.9 to 3.06 m; two discs back to back (the disc's back is bare) at scale 1.69 (80 cm), hung 12 cm below the beam on two ties of the game's `minescaffoldfreerope01`; Mud Mother Grove's `ArgonianBoneChime01` at 0.15 by the wall | none | first mark at his look (#94) | place-dressing, Banners and signs; nw-06, nw-08 to nw-11 | in making (the first generated pictures and the brush-drawn glyphs were tried and dropped) |
| A6 | faction emblems | Emblems of the seven factions and the two scratched marks, dyed into held hanging banners (Incaendo's Banner Resource) as Skyrim dyes a banner ([signs-how-skyrim-does-it](../research/new-art/signs-how-skyrim-does-it.md) §3, §6): the cloth at a natural dye's saturation (median 0.30), the emblem two to three times the field's brightness (darker than the field on a pale cloth), tinted toward the field, broken by the weave and faded toward the foot and edges; the two scratched marks toned to the cloth and findable close to; worked beside the Stormcloak banner and read blind (`tools/newart/emblem.py`, `distances.py`); each emblem fitted to the cloth the model really shows (UV triangles less the alpha cut), centred on its centre line, at most 65% of its narrowest clear width and its top 15% down (`FIT` in `tools/newart/emblem.py`; Skyrim's Imperial banner is 59%); the Chainbreakers' chain hangs down the banner (his ruling); the Lampbearers hang on the same tattered cloth as the others (Incaendo 47), recoloured to the pale undyed linen of the plain banner by the `recolour` option of `emblem.py`, their lamp a dark dye on it; no flag or tapestry made unless a place or quest record names one (only Fort Silvermoth's: the Archwardens' banner on its tower); the Topal Bay Company's banner also marks the Company house in Gideon; placed by `place-dressing` wherever a record names a faction's banner, hung straight (the model's rest pose leans 27 degrees) | `art-stack` landed | approved 2026-12-01 on #94 | place-dressing, Banners and signs; place-adapt, the swap pass; nw-08, nw-09 | done: the nine are final, the Lampbearers' lamp worn by hand after his look (`wear` in emblem.py: the outline off the straight, blotched, broken along the weave). Records `newworld/sources/art/faction-banners.json`; `python -m tools.newart.banners build` makes the nine textures on the machine (BGRA DDS with mips in `~/.argonia/derived/argonia-banners`, decision 0014), `check` proves each, `render` draws them on the model; `places_deploy.sh` builds, checks and sends them; each is a static of ours `ArgoniaBanner<Faction>` (ArgoniaOwn.esp:00D010 to 00D018) over Incaendo's model with its cloth swapped, in the piece index (`search query "faction banner"`) with whose it is, where it hangs and what it replaces |
| A8 | bells | No bell made. Every hook, look and give that needed one re-authored to what we hold (Balormaak, Vorannuhl, Bell Station, Naxiil-Ru, Va-Seeth and Zeshul-Tha Spires, the shipwreck at 25-m111, Dunhallow Plantation, Orji-Hael), by `place-research` and its deliverability test; Balormaak's quest text follows | none | stack | branch `art-stack` | done (landed on main with the rebuild at the new origin) |
| A9 | Eye of Argonia | The Eye, its setting, its root plinth and the glass copy (§7); made at Teku-Sul Spire's draft with the Root's chamber; the glass copy and the setting go into main quests 6 and 19 when they are built | Teku-Sul Spire drafted | at draft (nw-09); the quests' records name the models in nw-10 | at-draft.json `eye-of-argonia`; nw-09, nw-10 | owed |
| A10 | whip | No whip made. The Three Waters Tribe's kit is filled by Animated Armoury's iron and steel whips (`NewArmoury.esp:31BDDD`, `:31BDDE`), already on the item ladder; the need table's whip row corrected | none | now | need/NEED-TABLE.md; kits.json tribe-plum | done |
| A11 | tailfall carvings | The Lilmothiit carved doorposts and lintel, made when Tailfall Mound is drafted | Tailfall Mound drafted | at draft (nw-11) | at-draft.json `tailfall-carvings`; nw-11 | owed |
| A12 | signature weapons | Measured against Skyrim's own models (done: weapon-measures.md); the glaive's pole thinned to Skyrim's 4.5 cm, its grip on the donor's axis and origin, shown beside the donor from the side and end-on in the explorer; the claw and the rapier made by changing Animated Armoury's own models to the measures; each made weapon's stand-in kept with how to switch back; the glaive on his make-1 sheet, the claw and rapier after his answer on it | Measured against Skyrim's own models (weapon-measures.md); the glaive's pole thinned to Skyrim's 4.5 cm, its grip on the donor's axis and origin; the claw and the rapier made by changing Animated Armoury's own models to the measures (the claw's grip 3.2 cm round on the axis, the rapier's 3.0 cm, its donor the iron rapier whose measures the stand-in row gives), each shown beside its donor and the nearest Skyrim weapon of its class from the side and end-on; each made weapon's stand-in kept with how to switch back; all three on his make-1 sheet as one check | now (measures, stand-ins, glaive); make 1 (claw, rapier); in the game when the tribes' places are stocked (nw-08, nw-11) | make 1 (all three); in the game when the tribes' places are stocked (nw-08, nw-11) | done (make 1: agaceph-claw.json, lilmoth-rapier.json, stone-glaive.json; on his sheet, issue #94) |
| A13 | root-overgrown Xanmeer pieces | The trial of six overgrown pieces at the first Xanmeer place drafted from now (every place whose notes name a xanmeer: the seven drowned spires, Soulrest, Badal, Bucalos, Echo-Deep, Ashiit Den and others); the drafter stops at place-plan step 3, makes them, lays them in the draft and posts his check; his answer closes the row for every Xanmeer | the first Xanmeer place's draft | at draft (the first of nw-08, nw-09 or nw-11 to draft one) | at-draft.json `overgrown-xanmeer`; place-plan step 3; nw-08, nw-09, nw-11 | owed |
| A14 | the Root's chamber | The chamber's roots round the Eye, made on the carried West Xanmeer room at Teku-Sul Spire's draft, his check posted with captures | Teku-Sul Spire drafted | at draft (nw-09) | at-draft.json `root-chamber`; nw-09 | owed |
| A15 | Argonian room kit | The kit from held pieces (the Argonian interior shells, partitions, floors, stairs and door frames of King of the Murkmire, Curse of Cipactli and Argonian Lake House) indexed with its layouts; `place-rooms` chooses each house's shell, layout and use from it so no two buildings of a place share a plan; one room laid by the kit as proof | none | now; used by every draft from now (nw-06 onwards) | argonian-kit.json; place-rooms, Each household its own room; place-kit-rooms | done (index, rule, proof); a made shell piece only when a building has no held shell that fits (a tool to write collision is then owed, named to the lead) |
| A21 | Argonian room kit | A tool that writes a shell piece's collision (MOPP) for a made Argonian shell, owed at the first building that no held shell of the kit fits: `place-rooms` step 1 makes the drafter name that building to the lead, which is the trigger; the made shell then goes through the recipe of §9 | a building no held shell fits, named by the place-rooms step | at draft (the first such building) | place-rooms, Each household its own room, step 1 | owed |
| A22 | Argonian room kit | The thin classes, measured from the kit's units (shell with its floor pieces, from real triangles): large houses (200 m2 and over) have 3 shells and 6 plans, 5 per place; medium (100 to 200 m2) 5 shells and 16 plans, 14 per place; small huts 32 plans but mostly open rooms. Made shells (two large, two medium, two partitioned small; reed and mud, by wealth), each with its exterior, by the recipe of §9, and the collision-writing tool they need (A21) made for them | *make 1* done | before the first place with more than 5 large or 14 medium homes is drafted (Helstrom's next change, or nw-08's first town), the lead briefing it from this row; at the latest before nw-11 | nw-08, nw-11; place-rooms step 1 | owed |
| A16 | Project Tamriel's interior guides | Their rules (one culture's set per room, rich, middle and poor never mixed, tableware by culture and wealth, shacks and raised homes on mats and hammocks, the interior fits its exterior, a 64-unit grid, make rather than cobble) merged with the kit into one recipe in `place-rooms` and `place-dressing` | none | now | PROPOSAL §8; place-rooms; place-dressing | done |
| A17 | Root-Folk's houses | Rewritten to what we hold: the forest culture lives "on stilts and in mud-and-reed huts among the roots"; Helstrom, Guxal and the outposts at m23-m80 and 22-m77 say the same; their places keep their sources' mud and stilt houses | none | stack | branch `art-stack` | done (landed on main) |
| A18 | all | The need table's rows for the bells, the whip and the Root-Folk's houses brought to these rulings | none | now | need/NEED-TABLE.md | done |
| A19 | "make it so I won't have to remember" | A row pointing here in each phase file whose work meets new art: nw-06, nw-08, nw-09, nw-10, nw-11 | none | now | those files | done |
| A20 | "make it so I won't have to remember" | The skills that meet new art name its data: place-plan (step 3 runs at_draft), place-rooms (the kit), place-dressing (banners and signs), place-stock (the stand-ins) | none | now | the skills | done |

## The lead's command list for the stack series (after #111's move)

On the build VM, the main tree level with origin, no rebuild running:

1. `tooling/lane_land.sh <worktree>` with the branch `art-stack` (its commits: the bell hooks re-authored in the place
   research records and the story text that names them; the Root-Folk's culture line and four place records). Done:
   merged to main with today's rebuild at the new origin.
2. A mod row is never committed to `mods/dependencies.json` without a real file id: `stack.py` reads every row's
   archive, so one row without it stops plan, fetch and stage for all. The making lane that needs a mod writes its row
   whole (the file id from the Nexus files tab), runs `python3 infra/gpu-box/stack.py fetch --record` for its archive
   name and sha256, and commits the row only then; `stack.py stage` and `push` follow.
3. `tools/newworld/rebuild.sh plan`, then the rebuild straight after the origin's move: `db` and what reads the place
   notes run (no ground stage).
4. `python3 -m tools.newworld.story_explorer` and republish to its url (the culture line and the hooks changed); the
   Atlas if `atlas_state` says so.
5. Republish the asset explorer (A4, A5): `aws s3 sync` the workshop's `explorer/` back to `out/newart/explorer/`,
   `python3 tools/newart/asset_explorer.py`, publish the folder as `PUBLISH.json` lists it to its url.
6. Launch *make 1* the same day from its brief below.

## The brief of *make 1* (the lead launches it straight after #111's move and `art-stack`)

One deliver lane; Fal budget $6, with each batch's fees reported before the next is sent; nothing else spent.
Inputs: the proposal's [§9](../research/new-art/PROPOSAL.md) (the recipe and the acceptance checklist) and §10 (the
upscale step, `tools/newart/upscale.py` over every texture); the factions and their marks in PROPOSAL §5 row 1 and
`story/design/quests/lines/*.md`; the trades in §5 row 2; Incaendo's banner packs (held) and Jokerine's sign boards,
whose mod row this lane adds whole first (A7: the file id from the Nexus files tab, then `stack.py fetch --record`, then
the commit; the draft row is `~/.argonia/scratch/art/jokerine-row.json`); `weapon-measures.md` and `weapon-stand-ins.json`.
Work: (1) the nine emblems as flat designs on one reference sheet, painted onto the held banner, flag and tapestry
textures (every texture of each model, never one), graded to the game's measured colour band; (2) the eight trade
marks on the sourced boards the same way; (3) each as an asset record in `newworld/sources/art/` with its versions in
the explorer's line-up beside the game's own banners and signs; (4) the owner's one sheet: the emblems, the signs and
the thinned glaive beside its donor, returned to the lead to post on #94 (`tooling/owner_inbox.py --post check --on 94`) with the replies he can give per row
("as made", or what to change); (5) after his answer on the glaive, the claw and the rapier on Animated Armoury's own
models to the measures, their stand-in rows' `made` filled, shown once in the explorer.
Acceptance: the checklist of §9 answered yes for each piece by a reader from captures at 2, 8 and 30 m; every texture
of every model upscaled and checked; the sheet posted; spend reported; A6, A7 and A12 moved here.
