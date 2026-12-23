# New art for Argonia: what we make, when, and how it is made to look hand-made

The programme you approved on 30 November 2026 (issue 94), with your changes folded in. It is delivered by the phase
[nw-art](../../phases/nw-art.md), which says when each piece is made and where in the world build it is picked up, so
nothing waits on anyone remembering. Your words are at the head of that file. New art and new kits beyond this programme
are made freely (your ruling of 23 December 2026, issue 131).

**Words used below.** Fal: the online service that runs the AI generators for us, paid per use. Tripo: the generator
that makes 3D models from a picture. The asset explorer: our web page that shows each model we make, stage by stage,
beside the game's own (https://claude.ai/artifact/QcwA43dLwFabYVNJi8hSpC). A place record: our researched description
of one of the 258 places of the new world. A held piece: a model we already have, from Skyrim or a mod we depend on.
King of the Murkmire: the Argonian mod we hold. Animated Armoury: the weapons mod we hold (pikes, halberds, rapiers,
whips, claws). A swap: replacing one held piece with another held piece, no new art. Texture density: how many
texture pixels cover each metre of a model's surface. Triangles: the flat facets a model is built from. A normal map:
a texture that fakes small bumps. A distant version (LOD): a simpler model the game shows far off. The Hist: the
Argonians' sacred, thinking trees. Xanmeers: the old stepped stone ruins of Black Marsh. A shell: one model that is a
whole room's walls, floor and ceiling. A line-up: a page in the explorer that sets our models beside the game's own.

## 1. The programme in short

1. **Most of what places promise is held.** A full read of every place record, main-quest record, story line, culture
   and table found 1,037 things a player is promised to see: 696 shown by a held piece, 261 rewritten to a held piece,
   30 dropped. What is left to make is small (section 2; the evidence is in [need/](need/)).
2. **What we make**, each when its first use is built (section 5): emblems for our factions on held banners; trade
   marks on sourced sign boards; the Eye of Argonia with its setting, plinth and glass copy; the Agaceph's claw, the
   coast's rapier and the Stone-Sleepers' glaive; root-overgrown Xanmeer pieces and the Root's chamber, tried at the
   first place that needs them and judged by you there; the Lilmothiit carvings of Tailfall Mound when it is drafted.
3. **What we do not make.** No bells: the hooks that needed one are re-authored to what we hold. No whip: Animated
   Armoury's whips serve the Three Waters Tribe. No root-grown houses in this programme: they are a
   building kit's work ([kits-audit](../../design/kits-audit.md)); section 4 says what stands until one is built.
4. **Argonian rooms from now** (section 8): every Argonian home's interior is chosen from a kit of the Argonian room
   shells and partitions we hold, laid to a layout of its own, so buildings stop sharing a few plans. Project Tamriel's
   interior rules are the same recipe.
5. **Money:** about $28.50 of Fal fees for the whole programme, of which about $0.76 is spent (section 11).

## 2. How the need was found

Your three tests, applied to every record:

- **Test a (promised and cannot be changed):** a record promises something visible; we hold no piece for it; and it
  cannot be dropped or rewritten to a held piece without breaking a quest, a travel route, a culture's defining trait
  or the lore.
- **Test b (placed often, nothing fitting):** our drafting places it often; nothing we hold looks right for Black Marsh;
  and nothing on Nexus can be fetched.
- **Test c (adds to the feel):** not required, but a new piece would make Argonia feel more itself.

The reading was split into nine chunks (the seven region files of place records; the 19 main-quest records, the
story lines and the factions; the culture, region, gear, dressing and travel tables), each read by a cheap reading
agent (`trawl`, `tally` in `.claude/agents/`) against one fixed question. The brief, every report and the merged
table are in [need/](need/): [the merged need table](need/NEED-TABLE.md), how often each piece is placed
([need/drafting-frequency.md](need/drafting-frequency.md)), Project Tamriel's interior pages
([need/pt-interiors.md](need/pt-interiors.md)), the Nexus searches ([need/nexus-test-b.md](need/nexus-test-b.md),
[need/research-art-nexus.md](need/research-art-nexus.md)) and the research on the look
([need/research-look-upscale.md](need/research-look-upscale.md)).

| Read | Records | Things promised | Held | Rewrite | Drop | Need | Feel | Open |
|---|---|---|---|---|---|---|---|---|
| Place records, 7 region files | 258 | 916 | 627 | 242 | 26 | 7 | 7 | 7 |
| Main quests, story lines and factions | 20 rows of 28 records | 23 | 10 | 1 | 2 | 4 | 6 | 0 |
| Cultures, regions, gear and travel tables | 48 | 98 | 59 | 18 | 2 | 10 | 7 | 2 |
| **All** | | **1,037** | **696** | **261** | **30** | **21** | **20** | **9** |

## 3. What is rewritten, dropped or swapped instead (no new art)

The records change in the `art-stack` commit series and the place and story work that follows, each everywhere it is
said ([consistency](../../design/consistency.md)).

- **Boats.** Canoes, dugouts, rafts, punts, house-rafts, war-canoes and ferries become King of the Murkmire's native
  riverboats (`ALPABoat02`, `ALPABoat03`) and its reed-roofed barge (`ALPABoat04`); the Agaceph's raft is "a small
  riverboat".
- **Nushara's floating raft-houses** become the stilt houses we hold, on held platforms over the channels.
- **Blackrose's drowned Hist** is a held Hist set into the water; the rootworm stops' bubbling pool is the held sap pool
  with a bubble effect.
- **Smaller stand-ins (about 230 rows):** toll bars become stockade barriers; kilns the held mud ovens; ancestor
  tablets urns and marker stones; carved totems the held totems and doomstones; Imperial eagle reliefs held Imperial
  banners; Hist-shoot shrines King of the Murkmire's Hist flower; fish weirs its woven fences; chime-posts a post with a
  held wind chime; salt pans and shell middens held salt piles and clam clutter.
- **Dropped (30 rows):** diving bells, latrines, toll chains where a barrier stands, metal-woven rope, signal horns,
  the Nordic banners of some source places, and any sign of the two secret orders (the Toh-Reel-Ka and the
  Shadowscales).
- **The Kings' Marker Stone** (quest 11) reads "a worn carving of towers in water".
- **Bells** (nothing made). Every place hook, look and give that named a bell is re-authored to what we hold, each
  passing the place records' deliverability test ([FORMAT](../../../newworld/sources/research/FORMAT.md), "Deliverable
  in Skyrim"): Balormaak's bronze bell becomes the Velothi bronze fittings in its fallen tower, which a Thorn smith
  buys; Vorannuhl's silent bell becomes the bronze arrowheads of the high tower's armoury, which Noota Nara's hunters
  buy; Bell Station keeps the name Project Tamriel's map gives it, its bell now its history (an Imperial salvage
  company's diving bell, sold for scrap long ago), its divers going down on held breath and potions and still called
  bell-divers by the old name; Naxiil-Ru Spire's cut bell-chain becomes a cut anchor chain over a sunken salvage boat;
  Va-Seeth Spire's first bell becomes the station's first diving platform; Zeshul-Tha's bell-cord token becomes a carved
  diver's token; the plantation's and Orji-Hael's bells become a lantern on a post and a wind chime. No quest changes:
  the main quests use Bell Station's name, steward and divers, never a bell.
- **The whip** (nothing made). The Three Waters Tribe's signature weapon and the slavers' are Animated Armoury's iron
  and steel whips (`NewArmoury.esp:31BDDD`, `:31BDDE`), already on the item ladder and in the tribe's kit.
- **The Root-Folk's houses** (nothing made). The forest culture lives "on stilts and in mud-and-reed huts among the
  roots"; Helstrom, Guxal and the outposts at m23-m80 and 22-m77 say the same, and each place keeps the mud and stilt
  houses its source holds. Helstrom's living-root hall is King of the Murkmire's grown-root hall pieces.

## 4. Swaps of held pieces (no new art)

The swap step of every draft (`place-adapt`, the swap pass) puts the fitting held piece where a source placed a Nordic
or ill-fitting one:

| Piece | Held piece that fits |
|---|---|
| Lanterns | ArgonianLakeHouse's four rope-hung cage lanterns; King of the Murkmire's round woven lantern; Baan Malur's paper lanterns |
| Lamp posts | Baan Malur's and Solstheim's wooden light post with the Argonian cage lantern; in Imperial towns, Lamp Posts of Cyrodil (https://www.nexusmods.com/skyrimspecialedition/mods/26700) |
| Bedrolls | the cloth Ashlander sleeping mat; Baan Malur's hay bedroll |
| Beds | Without fur, by wealth: rich, Solstheim Dunmer Additions' bed and the Xanmeer bed with its pelt part repainted; middle, King of the Murkmire's rustic, single and double beds with their pelt parts given a held cloth (an alternate texture on our copy of the record; the mesh untouched); poor, the sleeping mat and the hammock |
| Baskets and gourds | Ashlander and Here There Be Monsters native baskets, King of the Murkmire's wall baskets, the Unofficial Patch's gourd |
| Woven furniture | Garnet's Wicker Set (https://www.nexusmods.com/skyrim/mods/66282, free with credit, needs conversion), for poor homes |

**A licence to note.** Phitt's Velothi Resources now says it is "not to be used in mods which make use of AI in any
capacity"; it leaves the build, handled by the lead separately.

## 5. What we make, and when

Need is scored 0 to 10 by your three tests; cost 0 to 10. **Your looks** are the times you are asked to judge a
picture or a model. Fal fees allow one thrown-away try for every piece kept. **When** is the moment in the world build
the piece is made; the row of [nw-art](../../phases/nw-art.md) and the pointer in that phase's file carry it.

![Need against cost](need-plot.svg)

| # | Piece | Need | Cost | Fal | Your looks | When | The record that creates the need |
|---|---|---|---|---|---|---|---|
| 1 | Faction emblems on held banners, flags and tapestries (Bramman's Brethren, the Archwardens, the Blackguards' heirs, the Topal Bay Company, the Lampbearers, the Sisei-Xul, House Cardruhn; the Eelskins' and Chainbreakers' scratched marks) | 8 | 1 | $2 | on one sheet | the first making lane (*make 1*), straight after the move of the world's origin; hung in every place drafted from then | rainbreaker-keep, outlaw-camp-38-m77, aphon-belvedere, fort-silvermoth, blackrose-prison; the story lines' factions |
| 2 | Trade marks (smith, alchemist, inn, general trader, sap seller, healer, boatman, the Company's factor) painted on Jokerine's sourced sign boards | 6 | 2 | $2 | on the same sheet | *make 1*; the boards' mod row first (`art-stack`) | every trader a place record gives |
| 3 | The tribes' signature weapons: the Stone-Sleepers' glaive (made; its pole thinned to Skyrim's measures), the Agaceph's claw and the coast's rapier on Animated Armoury's own models | 4 | 4 | $6 | the glaive on the sheet; the claw and rapier once | the glaive now; the claw and rapier in *make 1* after your answer on the glaive | the tribe table (docs/design/items.md) |
| 4 | The Eye of Argonia, its setting, its root plinth and the glass copy | 7 | 3 | $3 | 3 | at Teku-Sul Spire's draft (nw-09); named by main quests 6 and 19 when built (nw-10) | mn19 `thing.mn.eye-of-argonia`, `thing.mn19.eye-plinth`; mn06 `thing.mn06.glass-eye`, `thing.mn.eye-setting` |
| 5 | Root-overgrown Xanmeer pieces (six, in the mossy and silted states) | 5 | 5 | $6 | 2 | tried at the first Xanmeer place drafted from now; your check there decides for every Xanmeer | every place whose notes name a xanmeer |
| 6 | The Root's chamber: great roots meeting round the Eye | 6 | 7 | $8 | 3 | at Teku-Sul Spire's draft (nw-09), with the Eye | mn18 `thing.mn18.far-door`, mn19 the last chamber |
| 7 | Lilmothiit carved doorposts and lintel | 5 | 2 | $1 | 1 | when Tailfall Mound is drafted (nw-11) | lilmothiit-ruin-23-m103 |
| | **All** | | | **about $28** | about 12 | | |

**Not made:** bells, a whip and root-grown houses (section 3); light shell and bone armour, more Argonian clothing, the
18 cultures' emblems, floating raft-houses, a figurehead monument, salt pans and coral spires stay off the programme.

**How "when" is kept without anyone remembering.** The pieces made at a place's draft (4 to 7) are rows of
[`newworld/sources/art/at-draft.json`](../../../newworld/sources/art/at-draft.json), keyed on the place's record: its id
or a word of its notes. The place recipe's planning step runs `python3 -m tools.newart.at_draft <place>`; for each row it
lists, the drafter stops, makes the pieces, lays them in the draft beside the held ones, and posts your check with the
captures the same hour. Your answer closes the row for every later place.

## 6. The signature weapons, made to fit the hand

Your note: the glaive's pole looked too chunky to fit the hand; measure all of them against Skyrim's models. The
measures are in [weapon-measures.md](weapon-measures.md): every one-handed grip in Skyrim is under 4 cm across and
every two-handed haft 4.0 to 4.9 cm (Animated Armoury's halberd, the glaive's donor, 4.5 cm). The glaive's pole was
7.2 cm. It is thinned to 4.5 cm with its grip on the donor's own line and origin (the hand 0.43 m above the butt, the
head along +Y), and shown in the explorer beside the donor from the side and end-on. The claw and the rapier are made
by changing Animated Armoury's own models, so they keep the skeleton, hilt and animation graph the game holds them
by.

**The stand-ins.** Each made weapon copies the record of the held weapon that stands for it until then, and that stays
the way back if you do not like it: [`newworld/sources/art/weapon-stand-ins.json`](../../../newworld/sources/art/weapon-stand-ins.json)
(the claw: Animated Armoury's iron claws; the rapier: its Imperial rapier; the glaive: its iron halberd). Switching
back is naming the stand-in in the tribe's kit again; a test checks every stand-in is on the item ladder.

## 7. The Eye of Argonia

**What it is in our story.** The priest-kings cut the Eye from Hist amber, the solid sap the trees no longer make. It
sits at the Root under Teku-Sul Spire, where the roots of every Hist meet, and it is the knot that joins them
([main-plot.md](../../../story/design/quests/lines/main-plot.md), the Eye and the Root;
[eye-of-argonia.md](../../../story/lore/eye-of-argonia.md)). The quest records show it today as Skyrim's flawless
garnet on a King of the Murkmire pedestal.

**Four pieces of one design.**

1. **The Eye.** An oval of deep Hist amber about 14 cm long: clouded gold at the rim, darkening to the centre, with one
   dark slit-shaped flaw like the pupil of an Argonian eye; broad, slightly uneven facets, as cut by a stone tool. A
   faint warm light inside it (a light record) makes it the only warm light in the chamber.
2. **Its setting.** A cage of old dark bronze and bone with a thin green patina, its prongs small roots gripping the
   amber. Empty and recoloured to tarnished silver, it is the "Old Silver Setting" of quest 6.
3. **The plinth.** Four great roots rise out of the dark water and braid into a waist-high knot, about 1.4 m tall; the
   Eye sits in the cup where they meet. Thinner roots run from the knot into the chamber's walls in every direction.
   Moss and silt by the age records we already use.
4. **The glass copy.** The fake sold in Gideon (quest 6): the same model in cheap red glass and brass.

**What the player does with it**, as the quest records say: in the last chamber the player activates the Eye and
chooses an ending; after "take the Eye" it is carried as the amulet the quest already defines; after "give her the
Eye", she lifts it from the roots in the scene. Only what the player sees changes.

## 8. Argonian rooms: the room kit and Project Tamriel's interior rules, one recipe

Your note: an Argonian room kit, used from now, because sharing 13 interiors among 500 buildings will not feel
interesting; and Project Tamriel's interior guides folded into the same work. This section is the recipe the place
skills follow (`place-rooms`, Each household its own room; `place-kit-rooms`; `place-interiors`, The loop).

**Reuse first: the kit is held pieces.** Argonian houses in the mods we hold are one-piece shells, each made to fit an
exterior: King of the Murkmire's mud huts, pods, round huts, houses and manor, Curse of Cipactli's bamboo huts and
Argonian Lake House's mud hut (about 21 shells, their interiors 80 to 120 percent of their exteriors' footprints,
[interiors.md](interiors.md) section 2), with the partitions, plank walls, floors, stairs and door frames those mods
divide them with. Indexed with their measures and layouts in
[`newworld/sources/rooms/argonian-kit.json`](../../../newworld/sources/rooms/argonian-kit.json). Nothing in it is made.

**How a building gets its interior.** Each Argonian home takes a shell that fits its building outside (footprint and
door side from the real meshes of both) and one of that shell's layouts: open; sleep and hearth; sleep, hearth and
store or work, set by the kit's partitions on its 64-unit grid. No two buildings of a place share a shell and layout,
and one shell serves at most three buildings of a place, as Skyrim's towns reuse a plan; across a region a plan
returns only turned or with its rooms used differently. Then the household decides the use of each part and the
furnishing. A non-Argonian building takes a carried room of its own people.

**Project Tamriel's rules, as the same recipe** ([need/pt-interiors.md](need/pt-interiors.md)):

- One culture's set in a room, never mixed: Argonian walls, furniture, tableware and lights together.
- Rich, middle and poor furniture never mixed; the richer, the darker the wood.
- Tableware tells culture and wealth: gourd, basketweave and clay for the poor, glazed clay and carved wood in the
  middle, Xanmeer stone and bronze for the rich ([room goods](../../design/room-goods.md)).
- Shacks and raised homes sleep on mats and hammocks, never framed beds; over water, hammocks and mats only.
- Two tapestry designs at most in a room.
- Settled rooms are lit warm, each light on its fixture, the fixtures the culture's own.
- The interior fits its exterior; pieces on one grid.
- Make rather than cobble: a building no held shell fits is named to the lead, and a made shell is then made by this
  proposal's recipe with its interior (that needs a tool that writes a shell's collision; it is owed at that moment).

**Measured.** Before the kit, the four drafted places' 41 carried rooms came from 34 source cells, after their agents
re-housed what one cell had served 17 times; across the province the same pool of about 13 Argonian house cells would
have served about 500 homes. The kit's unit is a shell with the floor pieces and fixed stairs its source cell lays in
it, measured as one thing from its real triangles (its floor height and walkable outline), and each layout is laid
inside that outline; 21 shells give 54 plans. By floor area: small, under 100 m2, 13 shells and 32 plans; medium,
100 to 200 m2, 5 shells and 16 plans; large, 200 m2 and over, 3 shells and 6 plans. Within one place (each plan once,
a shell at most three times) a place can draw 31 small, 14 medium and 5 large homes before any plan repeats. The thin
classes are the large houses (a rich family's or a hall: 5 per place) and the medium ones; and most small plans are
open or a screened sleeping end, since few small shells take a partition run. So made shells are owed for the large
and medium houses first, then partitioned small huts (nw-art A22).

## 9. Looking hand-made, not "AI"

**What people say makes AI models look off-putting, and the line of our recipe that prevents each.** Sources are in
[need/research-look-upscale.md](need/research-look-upscale.md).

| What people name | Where | Prevented by recipe line |
|---|---|---|
| Light and shadow painted into the colour texture | Liz Edwards in Game Developer, https://gamedeveloper.com/art/how-devs-can-spot-ai-generated-3d-models ; Creative Bloq, https://www.creativebloq.com/ai/this-is-how-to-spot-ai-generated-3d-models | 3 |
| Mushy, melted forms; parts fused into blobs | the same two articles | 1, 2 |
| Far too many triangles, dense and uneven | the same; Polycount, https://polycount.com/discussion/comment/2809109 | 4 |
| Jumbled texture layouts, seams, stretched and blurry detail | Tripo's own guide, https://www.tripo3d.ai/blog/why-ai-3d-models-look-bad | 5 |
| A plastic, glossy look | the same | 6 |
| Wear everywhere at once, with no reason | 80 Level, https://80.lv/articles/tips-on-environment-production ; GarageFarm, https://garagefarm.net/blog/environment-design-principles-for-building-immersive-worlds | 7 |
| Pieces that do not belong to one another | Skyrim's modular level design, https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design | 8 |

**The recipe** (every piece, every step):

1. **Reference first.** One flat-lit side-on picture per piece, made from the family's one approved anchor piece and
   our free-licence photographs, with no loose parts; the silhouette reads in a thumbnail.
2. **Shape by hand after generating.** Loose bits off, the piece split into the parts a kit would have, nothing fused.
3. **Take the light out.** No cast shadow or highlight left in the colour texture.
4. **Brought to the game's cost, the look unchanged.** What Skyrim spends on the same thing, by all its methods (draw
   calls, textures, collision, distant versions as well as triangles); never so low that round things turn to facets.
5. **One sharpness everywhere.** Every texture of the model upscaled (section 10); buildings re-laid at a set density.
6. **Matte, and in the game's colours.** Graded to the colour and brightness measured from Skyrim's own textures.
7. **Wear with a cause.** Edges, feet, hand-height and drip lines; flat areas calm; moss and silt by the age records.
8. **One kit, one grid, one hand.** A family shares its trims and Skyrim's grid; every piece judged beside its vanilla
   neighbour; a held item is made to the game's own measures (a weapon to [weapon-measures.md](weapon-measures.md)).

**The acceptance checklist.** A reader agent answers each with yes or no, from captures of the piece beside a vanilla
neighbour at 2, 8 and 30 metres and from the measured numbers; any "no" sends the piece back.

1. Is the silhouette clear in a 128-pixel thumbnail, with no fused or melted parts?
2. Is a flat face lit evenly in a flat-lit render?
3. Is the triangle count inside its class, with no faceted curves at 2 m?
4. Is the texture density inside the game's range for its material (wood 420 to 830 pixels per metre, stone about
   330), and within a quarter of that on every part?
5. Is the median brightness and colour inside the material's measured band?
6. Is the normal map's tilt inside 7 to 22 degrees?
7. Is the surface matte where the vanilla neighbour is matte?
8. Does wear sit only on edges, feet, hand-height and drip lines, with at least a third of the surface calm?
9. Are there no holes, flipped faces or paper-thin walls?
10. Does it snap to the grid, with the standard door size and its pivot at the centre of its base (a weapon: its grip
    on the origin and axis of the Skyrim weapon it copies)?
11. Do no seams show when the texture is viewed at a quarter size?
12. Is there a distant version (LOD) whose outline matches at 30 m?
13. Is its colour within the agreed distance of its line-up's reference?
14. In the line-up beside the game's own pieces, can a reader who is not told which is new not pick it out?
15. Has every texture of every material been upscaled and checked (section 10)?

## 10. Sharper textures after generation

**A model is never one texture.** Each material may carry a colour, a normal, a roughness, an occlusion and an
emissive texture, and a model may have many materials. `tools/newart/upscale.py` lists every texture every material
uses, sends the colour-like ones to Real-ESRGAN x4 on Fal (about a cent each), enlarges the normal and roughness maps
itself (an image upscaler bends normals; normals are made whole again after), and refuses unless every texture has its
copy and each copy is the same picture made larger: the same aspect, at least twice as wide or at the cap, and,
shrunk back, matching the original closely (a correlation of at least 0.9).

**The cap.** Results are shrunk with a good filter to 4,096 pixels on the longest side, the ceiling of the game's own
buildings: King of the Murkmire's diffuse textures are 332 at 1,024, 130 at 2,048 and one at 4,096 (its lizard hut, a
whole building on one texture); Skyrim's own architecture is 1,024 to 2,048. The gain is sharper detail at the size the
game uses, never more memory.

**The Root house's fault.** The first upscale (29 November) sent a capture sheet of the hut, six views on a grey
ground, to the upscaler in place of its colour texture, and stretched its normal map; the explorer drew the hut with
that sheet wrapped round it, mostly flat grey. Both textures are now upscaled from the model itself (the colour's
correlation with the original 0.98, the normal's 0.99), and the check above refuses what was shipped (a correlation of
-0.01).

What upscaling cannot do: it adds sharpness, not information, and it cannot take out light painted into the texture
(recipe line 3). To reach the middle of Skyrim's range on a big building, the densify step re-lays the texture at a set
density with fine grain from our own swatches. The hut is cut only as far as its roots stay round.

## 11. Money

Spent: about $0.75 on 29 November's trials (two upscales, two reference pictures, one Tripo model) and $0.01 on 30
November's upscale of the Root house. To come: about $28 for the pieces of section 5. Every Fal request is listed in
the explorer beside the model it made, and each making lane reports its fees before its next batch.

## 12. Moss and upkeep, kept

Every place keeps a record of how ruined or maintained it is, and each held ruin piece and rock has its mossy, silted
and algae-grown twins (102 built). Everything new is made in the same states: the overgrown Xanmeer pieces in all
three, the Eye's plinth with moss and silt.

## 13. Concept art and references

**Free-licence references** ([need/research-art-nexus.md](need/research-art-nexus.md)): the Marsh Arabs' reed halls,
the living root bridges of Meghalaya, and the roots over Ta Prohm's stone at Angkor (Wikimedia Commons) for the
overgrown Xanmeer pieces and the Root's chamber. No free-licence concept art of Argonian buildings exists; our own
generated references fill that gap.

**For looking only** (official art, copyright): the Elder Scrolls Online's Murkmire concept art
(https://en.uesp.net/wiki/Online:Concept_Art/Murkmire) and its Argonian furnishings
(https://app.uesp.net/wiki/Online:Murkmire_Furnishings). What our pieces hold to: dark wet wood and reed, never squared
planks; steep thatched or leaf-shingled roofs; everything on posts over water; carved and painted posts with spiral and
scale patterns; bone, shell, feather and hide as ornament; small warm lights against a dim green world; stone only in
the old Xanmeers and the Imperial forts.
