# Signs and banners: what they are for, how Skyrim paints them, and which ones we need

The owner asked on issue #94 (2026-12-01) what our trade signs are aiming for, how Skyrim paints its signs and banners,
and for a table of our real building styles against the trades that need a sign, each cell settled as held, sourced
from a mod or to be made. This page answers all three. The numbers come from the game's own archives and the laid mod
folders on the build machine, read with `tools/places/assets` (scratch scripts, not committed); the place counts come
from the story database (`newworld/story/data/db/`: `place`, `place_give`, `place_source`, `source_place`).

## 1. What a sign is for, and what we are aiming for

In Skyrim a painted board hangs at the door of a shop in a built town, so that a stranger walking the street can find
the smith or the inn without asking. Bethesda hangs one only where the town is a market for strangers. Riverwood,
Whiterun, Solitude, Riften, Windhelm and Markarth have them, each in its own city's carving. Orc strongholds, Khajiit
caravans, the Skaal village, camps, forts and ships have none. In Raven Rock, the one Dunmer town of the game, Bethesda
did not hang a board at all: the shops are marked by dyed cloth banners on carved posts (`DLC2BannerAlchemy01` and
`DLC2BannerGeneralGoods01` on `DLC2RRBannerPost01`, in Dragonborn.esm). So in Skyrim the sign belongs to the people who
built the street, and its shape is their carving or their cloth.

Our lore gives the same split. Argonians speak Jel, which has no written tradition in our lore files, and a tribe's
trader is known to everyone in the village, so a tribal camp or a small village needs no sign. The towns that trade
with outsiders (Lilmoth, Korydon, Inoja, Jal-Veesa, Toklea, Blackrose, Thorn, Helstrom) do need one, because traders,
sailors and the player come to them as strangers. The lore says Argonians weave grass and fibre "with secrets closely
guarded", paint totems with marks and hang chimes at every threshold (`story/lore/topics/material-culture.md`). A
woven, painted hanging at the door belongs to them far more than a carved Nordic board does. Imperial and Dunmer
buildings keep their own peoples' ways: a Solitude-style board on an iron bracket, a Raven Rock banner on a post.

What we are aiming for, then, is not a set of Argonian versions of the Skyrim boards. Each building style gets the
marker its own builders would hang, taken from what we already hold wherever possible, and painted the way Skyrim
paints: a picture of the trade with no words, several close tones, worn into the material. A trade gets no marker
where Bethesda's nearest equivalent has none.

## 2. How Skyrim paints a sign (measured)

Measured on the diffuse textures of the vanilla shop signs (512 or 1,024 pixels square). "Design" below means the
painted pixels, taken as those with a saturation over 0.25.

| Sign | Saturation, 95th percentile | Share of the board painted | Spread of brightness inside the design (std) | Darkest to brightest of the design |
|---|---|---|---|---|
| Whiterun alchemist (`SignAlchemyShop01`) | 0.37 | 26% | 0.126 | 0.08 to 0.49 |
| Windhelm general goods (`SignGeneralGoods01`) | 0.33 | 22% | 0.136 | 0.02 to 0.53 |
| Solitude fletcher (`SFletcher`) | 0.52 | 57% | 0.101 | 0.05 to 0.37 |
| Markarth alchemist (`MrkSignAlchemyShop01`) | 0.42 | 54% | 0.081 | 0.10 to 0.37 |
| Ours, first pass: alchemist | 0.65 | 26% | 0.079 | 0.07 to 0.37 |
| Ours, first pass: the Company's factor | 0.62 | 33% | 0.064 | 0.10 to 0.34 |
| Ours, first pass: inn | 0.84 | 30% | 0.073 | 0.08 to 0.36 |

What the eye sees in the vanilla textures, and what the numbers confirm:

- **Colours.** Every vanilla design has three to five painted colours, not one. The Whiterun alchemist has ochre-gold
  fumes shading to olive, a pale blue mortar with darker blue moons, a copper band, and a dark outline round every
  shape. The general goods scales are olive-green with a darker green shadow edge and a pale highlight.
- **Saturation.** It is low: the strongest painted colours sit at 0.33 to 0.52, where ours sit at 0.62 to 0.84. Skyrim's
  greens are olive, its blues are grey-blue, and its reds are brick.
- **Shading inside a shape.** The brightness inside a painted shape varies about one and a half to two times as much
  as in ours (std 0.10 to 0.14 against 0.06 to 0.08). Each shape is painted with a light side and a dark side and a
  thin dark outline, so it reads as painted relief rather than a stencil.
- **Wear.** The paint is scratched along the grain, thinner at the board's edges, and the pale ground of the panel is
  itself stained and darker towards the frame. Our first pass wore the paint, but in one flat colour on a clean panel.
- **The board.** Each city has its own board: Whiterun and Riften a carved shield-shaped panel in a moulded frame on a
  beam (about 79 by 113 cm, 438 triangles); Solitude a shield on an iron bracket (about 107 by 129 cm); Markarth a
  stone-coloured plaque of Dwemer pattern; the East Empire Company a flat painted plank sign 274 cm across. The normal
  map carries the carving of the frame, the grain and the raised paint edge.
- **Size of the design.** The painted design fills a quarter to a half of the panel and stands clear of the frame.
- **The hanger.** A beam or iron bracket from the wall, with two short chains or rings; the sign swings.

## 3. How Skyrim colours a banner (measured)

Measured on the hanging-banner textures. The field and the emblem are separated by brightness inside the middle of the
cloth.

| Banner | Field brightness | Emblem brightness | Emblem to field | Field saturation | Spread in the field (std) |
|---|---|---|---|---|---|
| Imperial (`CivilWarBanners01`, left) | 0.12 | 0.25 | 2.0 | 0.17 | 0.030 |
| Stormcloak (same texture, right) | 0.14 | 0.38 | 2.7 | 0.34 | 0.051 |
| Mythic Dawn | 0.13 | 0.36 | 2.9 | 0.75 | 0.065 |
| Stormcloak hall banner (`SonsofSkyrimFancyBanner`) | 0.28 | 0.57 | 2.1 | 0.43 | 0.078 |
| Ours, first pass: Archwardens | 0.15 | 0.69 | 4.5 | 0.65 | 0.094 |
| Ours, first pass: House Cardruhn | 0.14 | 0.67 | 4.8 | 0.53 | 0.079 |
| Ours, first pass: the Eelskins' mark | 0.07 | 0.83 | 11.7 | 0.86 | 0.050 |

- **The emblem is dyed into the cloth, not printed on it.** Skyrim's emblem is two to three times as bright as its
  field. Ours are four and a half to twelve times. The Imperial dragon is a dark brick red on near black; the
  Stormcloak bear is a dull grey on slate blue. The emblem takes the fold shading of the cloth, and the weave shows
  through it.
- **Folds are painted into the colour texture.** Each vanilla banner carries its own light and dark folds in the
  diffuse, so the cloth looks hung even under flat light. Our first pass painted the emblem onto the held cloth, which
  keeps the cloth's folds, but its fields are far more saturated than Skyrim's (0.53 to 0.86 against 0.17 to 0.43;
  the Mythic Dawn's red is the one bright field in the game, and it is meant to look fanatical).
- **Wear.** The dye fades unevenly towards the foot and the edges, and the weave is visible everywhere. The pale
  emblem colour is never pure white: it is cream, bone or grey, tinted by the field.

## 4. The table: our building styles against the trades

**Rows** are the building styles our places are really built from: the source place each one carries (its rank-0
source, `place_source`), grouped by the mod that built it and the kind of place. **Columns** are the trades the place
records give (`place_give`: `trader-*`, `boat-stop`, `coach-stop`, `fence`). The numbers in the cells are places.

Places per style: Argonian stilt, thatch and mud (King of the Murkmire, Curse of Cipactli, Here There Be Monsters) 49;
BM&V's mixed towns (Phitt's huts, Dunmer and Nordic pieces) 22; Nordic and Imperial timber (vanilla through Tropical
Skyrim, Wyrmstooth, Nyhus, Skyrim Trading Posts) 74; Imperial stone (forts, keeps, stations, lighthouses, Imperial
ruins) 32; Dunmer (Journey to Baan Malur, the Solstheim mods) 23; camps and tents 48; ships and wrecks 11.

Trades with places: general trader 66, inn 50, boatman 32, hunter 27, smith 25, spell seller 20, alchemist (sap and
herb sellers among them) 19, fence 11, jeweller 7, clothier 6, bookseller 5, carter 4, fletcher 1, the Company's
factor 1. Healers are recorded as spell sellers or alchemists, so they share those columns.

**Trades that get no sign anywhere**, as Bethesda does: boatman (Skyrim's ferrymen have none), carter (the carriage
drivers have none), fence (a fence is hidden), hunter (all 27 are camp or outpost traders), jeweller (Skyrim has no
jeweller's sign). That leaves smith, alchemist, inn, general trader, spell seller, clothier, bookseller, fletcher and
the Company's factor.

**Styles that get no sign at all**, as Bethesda does: camps and tents (27 places with a trade), ships, and the forts and
keeps (the eight fort smiths: Skyrim's castle and fort smiths hang nothing). Inside the Argonian rows, villages,
hamlets and outposts get none: only the towns and cities do (a call for the owner, below).

| Style (places with a signed trade) | Smith | Alchemist | Inn | General trader | Spell seller | Clothier, bookseller, fletcher | The Company's factor |
|---|---|---|---|---|---|---|---|
| Argonian stilt, thatch and mud: towns and cities (Lilmoth, Korydon, Inoja, Jal-Veesa, Toklea) | 1, **to be made** | 2, **to be made** | 5, **to be made** | 5, **to be made** | 3, **to be made** | clothier 1, **to be made** | none |
| BM&V towns and cities (Helstrom, Blackrose, Thorn, Kharaxos, Alten Corimont) | 4, **to be made** (as above) | 3, **to be made** (as above) | 4, **to be made** (as above) | 5, **to be made** (as above) | 4, **to be made** (as above) | bookseller 1, **held** (Dawn of Skyrim's SignBookstore) | none |
| Nordic and Imperial timber towns, villages and farms | 8, **held** | 9, **held** | 26, **held** (Jokerine's inn board, by the place's culture) | 26, **held** | 9, **held** (sourced resource already in our stack) | clothier 4 **held**; bookseller 2 **held** | none |
| Imperial stone stations and outposts (Bell Station, Uzu-Tegh, Teth-Kasa Station) | forts: none | none | 2, **held** (as the timber inns) | 3, **held** | none | none | none |
| Dunmer (Archon, and Dunmer villages) | Archon 1, **held** (Morrowind banner) | Archon 1, **held** | Archon 1, **held** (Morrowind banner); village inns none | Archon 1, **held**; villages none | Archon 1, **nearest held, seen hung first** | Archon: clothier and bookseller **held**; fletcher **nearest held, seen hung first** | none (the factor is at Gideon) |
| Camps, tents, ships, forts | none | none | none | none | none | none | none |

What each verdict is, cell by cell:

- **Argonian and BM&V towns: to be made, as a picture on a held model.** We hold an Argonian woven hanging: the round
  woven disc on a stick frame in Mud Mother Grove (`GV_Meshes/ArgonianNest/WallHanging01.nif` and `02`, 47 cm across,
  94 triangles, with its own colour and normal textures: a spiral and a red mark painted on the weave). It is the
  right object for an Argonian door, and Bethesda's Raven Rock banners are the same idea in Dunmer cloth. No sign is
  held in an Argonian style: King of the Murkmire hangs vanilla's Riverwood blacksmith sign (`SignMurkmireBlacksmith01`),
  Cipactli's road signs are Xanmeer stone way-markers, and the BM&V sign post is Phitt's Aldredanyia (Bosmer) post.
  Two searches (below) found no Argonian, tribal or woven shop sign, held or on Nexus. So the six trade marks are made,
  in two accepted kinds that the drafter chooses between case by case: a mark on the woven disc's colour texture, made
  by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials.
  No new model is made. Helstrom, of the grown-root kit, hangs the same disc with the chimes the lore puts at
  every threshold (Mud Mother Grove's `ArgonianBoneChime01` and `02`, held). Comparator: the Raven Rock banner for the
  idea, the Whiterun alchemist's sign for the paint.
- **Nordic and Imperial timber: held, used as they are.** These places are carried from Nordic and Imperial timber
  buildings, and the vanilla boards fit the walls they hang on. Smith: the Whiterun or Riften blacksmith's iron
  horseshoe sign. Alchemist: the Whiterun or Riften alchemist (mortar and fumes, no Nordic motif). General trader:
  Whiterun or Windhelm general goods (the scales). Clothier: Solitude's Radiant Raiment (thread and needle). Spell
  seller: `Valenwood.esp:0B60D8` (`01magicsign`, the BM&V mod's static of Jokerine's `SignMagic1` model). Bookseller: Dawn of
  Skyrim's `SignBookstore` (in `dawn-of-skyrim`, already a row). Only the **inn** has no vanilla board of its own: every vanilla inn
  sign carries the name and picture of one particular Skyrim inn. Jokerine's held inn board (a tankard, a loaf and wheat,
  no name) is held for any inn where the drafter judges it fits the place's culture.
- **Imperial stone stations: held for the general trader** (Solitude's `SignSBitsandPieces` on its iron bracket);
  **the inn held**: Jokerine's inn board, as for the timber inns.
- **Dunmer: held.** Journey to Baan Malur's own Morrowind shop banners, which the mod already places as records of its
  own (section 7): smith, inn, clothier, bookseller, alchemist and general trader. The spell seller and the fletcher
  take the nearest banner, which the owner sees hung before it is settled. Dunmer villages, like Skyrim's small places, hang none.
- **The Company's factor** at the Company house in Gideon: **to be made** as the Topal Bay Company's ship on a blank
  Imperial and timber board sign (Jokerine's blank board or the vanilla board shape), as the owner ruled; another lane
  makes the picture.

**Counts.** Corrected after the second search; section 7 gives them cell by cell.

### Sourcing, searched twice (2026-12-01)

The first search looked only for whole sign packs on Nexus and missed the art in mods we already hold. The second search
ran 83 Nexus queries in both games and four web searches, read about 30 mods' records, and walked the file names of all
220 laid mod folders we hold, opening the textures that matched. It found Journey to Baan Malur's ten Morrowind shop
banners (with their records, section 7), Jokerine's ready inn board, and cloth and woven patterns that may serve as the
ground for the Argonian marks (Incaendo's woven banners 32 to 43, Dawn of Skyrim's trade banners, Mud Mother Grove's
three painted discs). It found no Argonian, Black Marsh or tribal shop marker anywhere, and nothing for the Company's
factor.

Not held, worth a look. No pictures were seen, and mod permissions are parked on issue #110, so these are recorded, not
ruled on:

| Mod | What it holds | Permission as its page states it |
|---|---|---|
| [Dunmer Banners](https://www.nexusmods.com/skyrimspecialedition/mods/79633) (PaleNoise) | banners for each Dunmer house and tribe, with source files | "This is not a mod, they're resources to use in your mod projects" |
| [Incaendo's Banner Resource 2](https://www.nexusmods.com/skyrimspecialedition/mods/94919) (Incaendo) | 163 banners, thin static ones | not stated in the description |
| [Assorted Resources for Skyrim SE](https://www.nexusmods.com/skyrimspecialedition/mods/4491) (Tamira) | wall hangings, wind chimes, a bison skull with a shield, rugs | "You may use these resources in your mods as long as you give credit and you do not charge money for it... Do not upload to other sites." |
| [Phitt's Sheogorad Resource, Part Two](https://www.nexusmods.com/skyrim/mods/60125) (Phitt and Tamira) | awnings, a fishing net with herrings, tapestries | "use the files for your own mods as long as you give credit... Do not upload to other sites." |
| [Tapestries](https://www.nexusmods.com/skyrim/mods/94826) (RoboBirdie) | about 170 tapestries, Morrowind and Ashlander ones among them | "Feel free to use what you want just remember to give credit." |
| [Khajiit Has Wares](https://www.nexusmods.com/skyrimspecialedition/mods/73500) (SassiestAssassin) | rugs, cloth and tents round Khajiit caravans | "If you want to use a resource from this mod please seek out the original mod author's permissions" |

Replacers of the Nordic boards are candidates like any other sign art. Thirty-seven sign mods were looked at by eye
(2026-12-01), each from its header and description pictures, since Nexus shows no more without a browser sign-in.
Three are worth using or asking about:

- **Project AHO's boards (held).** Eight vanilla-shaped boards on grey plank with one black stencilled picture each,
  at `meshes/dwarfsphere/channels/clutter/dwaspchcluttersign01-08.nif`: 02 a cauldron (alchemist), 03 an anvil with
  hammer and tongs (smith), 04 a stag over crossed arrows (fletcher or hunter), 05 a quill and ink (bookseller or
  scribe). Board 01 is lettered and 06 to 08 are that mod's own glyphs. Timber and Imperial places only.
- **[Rustic East Empire Company Signage](https://www.nexusmods.com/skyrim/mods/68196)** (Gamwich, Skyrim LE, not
  held): a carved three-masted ship on a plank with two lettered bands; its files list blank-band sources. A candidate
  for the Topal Bay Company's sign. It replaces vanilla files by path, so our own record would point at it under a
  new path. No permission line in its description.
- **[Lordbound: Highreach Shop Signs](https://www.nexusmods.com/skyrimspecialedition/mods/162343)** (Kelretu, not
  held): new models that are not boards: an iron ring with an orb and hanging crystals (a spell seller, with no
  lettering), a green bottle plate, basket scales under an arch, an anvil under a forge arch; the last two carry
  English shop names. No permission line in its description.

The rest are Nordic boards that keep Skyrim's shop names in English, and none serves a marsh town.

## 5. The calls for the owner

1. **Small Argonian places hang nothing.** Villages, hamlets, outposts and tribal camps of the marsh hang no trade sign,
   as Skyrim's strongholds and camps hang none; only the towns and cities that trade with outsiders do. The leaning is
   yes, by Bethesda's practice and the lore of Jel.
2. **The Argonian marker is a woven painted disc, not a board.** The leaning is yes: it is held, it is Argonian, and it
   is the same idea as Raven Rock's banners.
3. **Nordic and Imperial timber places keep the vanilla boards.** They are carried from Nordic buildings, so the vanilla
   board matches the wall; only the inn's picture is ours.

## 6. What the made pieces must meet

From sections 2 and 3, for every picture painted:

- three to five colours per design, each with a light and a dark tone and a thin dark outline;
- the strongest colour at a saturation of 0.35 to 0.5, not above;
- brightness spread inside the design of at least 0.10 (std), as Skyrim's 0.10 to 0.14;
- worn along the grain or the weave, thinner at the edges, on a ground that is itself stained;
- for a banner: the emblem two to three times the brightness of the field, never pure white, the field's saturation
  under 0.45, the weave and the folds showing through the dye;
- set beside its comparator in the same light at 2 m, 8 m and at an angle, and worked until an independent reader,
  not told which is ours, cannot pick ours as the worse one for flatness, contrast or finish.

## 7. The list: each cell, and what it hangs (2026-12-01)

The design of the marks that must be made is in [sign-design-brief](sign-design-brief.md). The first generated
pictures and the brush-drawn glyphs were tried and dropped. The marks are now made with Fal, with the held piece's own
painted mark as the style reference.

One line per style and trade that has a place, with the places by name:

- **Argonian towns, smith** (Lilmoth): make, in either of two accepted kinds the drafter chooses case by case: the smith mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **Argonian towns, alchemist** (Korydon, Lilmoth): make, in either of two accepted kinds the drafter chooses case by case: the alchemist mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **Argonian towns, inn** (Inoja, Jal-Veesa, Korydon, Lilmoth, Toklea): make, in either of two accepted kinds the drafter chooses case by case: the inn mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **Argonian towns, general** (Inoja, Jal-Veesa, Korydon, Lilmoth, Toklea): make, in either of two accepted kinds the drafter chooses case by case: the general mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **Argonian towns, spells** (Jal-Veesa, Korydon, Lilmoth): make, in either of two accepted kinds the drafter chooses case by case: the spells mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **Argonian towns, clothier** (Lilmoth): make, in either of two accepted kinds the drafter chooses case by case: the clothier mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **BM&V towns, smith** (Blackrose, Helstrom, Kharaxos, Thorn): make, in either of two accepted kinds the drafter chooses case by case: the smith mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **BM&V towns, alchemist** (Blackrose, Helstrom, Thorn): make, in either of two accepted kinds the drafter chooses case by case: the alchemist mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **BM&V towns, inn** (Alten Corimont, Blackrose, Helstrom, Thorn): make, in either of two accepted kinds the drafter chooses case by case: the inn mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **BM&V towns, general** (Alten Corimont, Blackrose, Helstrom, Kharaxos, Thorn): make, in either of two accepted kinds the drafter chooses case by case: the general mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **BM&V towns, spells** (Alten Corimont, Blackrose, Helstrom, Thorn): make, in either of two accepted kinds the drafter chooses case by case: the spells mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner of the faction-banner kind in Argonian materials (both made by the Argonian marks lane).
- **BM&V towns, books** (Alten Corimont): held: dawn-of-skyrim SignBookstore (the bookshop board we hold; Jel has no written tradition, so the one bookseller of these towns is a foreign trade).
- **Nordic and Imperial timber places, smith** (Gideon, Gul-Tej, Jarecai, Mir-Xal, Soulrest, Stormhold, Truowa, Tsonac): held: Skyrim.esm SignWRBlacksmith01 / DLC2SignRRBlacksmith01.
- **Nordic and Imperial timber places, alchemist** (Gideon, Gul-Tej, Myroleon, Slough Point, Soulrest, Stormhold, Truowa, Tsonac, Uluo): held: Skyrim.esm SignWRAlchemyShop01 / SignRTAlchemyShop01.
- **Nordic and Imperial timber places, inn** (Amalaja, Gaweja, Gideon, Gul-Tej, Hixinoag, Ixa-Ruu Farm, Mereweather Estate, Mir-Xal, Olvani, Reedfall Farm, Renhu, Sal-Axan, Slough Point, Soulrest, Stormhold, Surkina, Tal-Neesh Farm, Tapauo, Tenmal, Truowa, Tsonac, Uluo, Urvyn Farm, Wattle-Pool Farm, Xi-Inou, Yalugo): held: Jokerine's inn board (our static `ArgoniaOwn.esp:00C3DD`, found by "inn sign": a tankard, a loaf and wheat on a vanilla-style board on its own post), where the drafter judges it fits the place's culture.
- **Nordic and Imperial timber places, general** (Aroxhu, Badal, Gideon, Gul-Tej, Jarecai, Ka-Asei, Karketa, Khiar, Marzai, Mir-Xal, Naxan, Nemeon, Oxayo, Sal-Axan, Shalaia, Slough Point, Soulrest, Stonecut Quarry, Stormhold, Tapauo, Tidewatch Homestead, Truowa, Tsonac, Uluo, Xi-Inou, Yuva-Goli): held: Skyrim.esm SignWRGeneralGoods / SignWHGeneralGoods.
- **Nordic and Imperial timber places, spells** (Aroxhu, Gideon, Hirecan, Jarecai, Soulrest, Stormhold, Tsonac, Uluo, Xibcan): held: `Valenwood.esp:0B60D8` (`01magicsign`, the BM&V mod's own static of Jokerine's `SignMagic1` model).
- **Nordic and Imperial timber places, clothier** (Aroxhu, Badal, Soulrest, Truowa): held: Skyrim.esm SignSRadiantRaiments.
- **Nordic and Imperial timber places, books** (Hirecan, Xibcan): held: dawn-of-skyrim SignBookstore.
- **Imperial stations, inn** (Bell Station, Uzu-Tegh): held: Jokerine's inn board (our static `ArgoniaOwn.esp:00C3DD`, found by "inn sign": a tankard, a loaf and wheat on a vanilla-style board on its own post), where the drafter judges it fits the place's culture.
- **Imperial stations, general** (Teth-Kasa Station): held: Skyrim.esm SignSbitsandPieces.
- **Dunmer city, alchemist** (Archon): held: Journey to Baan Malur's Morrowind shop banner `tx_bannerd_alchemy_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindAlchemyBanner` (Journey to Baan Malur.esp:0529C8).
- **Dunmer city, general** (Archon): held: Journey to Baan Malur's Morrowind shop banner `tx_bannerd_goods_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindGoodsBanner` (:00AC74).
- **Dunmer city, smith** (Archon): held: Journey to Baan Malur's Morrowind shop banner `tx_bannerd_w_a_shop_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindSmithBanner` (:0529C9).
- **Dunmer city, inn** (Archon): held: Journey to Baan Malur's Morrowind shop banner `tx_bannerd_tavern_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindCornerclubBanner` (:226D3C).
- **Dunmer city, spells** (Archon): nearest held, which the owner sees hung before it is settled: Journey to Baan Malur's Morrowind shop banner `tx_de_banner_telvani_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindTelvanniBanner` (:10C88C). No spell seller's banner exists, and the Telvanni banner is the nearest.
- **Dunmer city, clothier** (Archon): held: Journey to Baan Malur's Morrowind shop banner `tx_bannerd_clothing_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindClothierBanner` (:0529BD).
- **Dunmer city, books** (Archon): held: Journey to Baan Malur's Morrowind shop banner `tx_de_banner_book_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindBooksBanner` (:014EDC).
- **Dunmer city, fletcher** (Archon): nearest held, which the owner sees hung before it is settled: Journey to Baan Malur's Morrowind shop banner `tx_bannerd_w_a_shop_01` on the vanilla Whiterun hall banner (`citybannerwhiterun01inside.nif`), placed as the mod's own movable static `MorrowindSmithBanner` (:0529C9). No fletcher's banner exists, and the weapons and armour banner is the nearest.
- **Nordic and Imperial timber places, factor** (Gideon): make: the Topal Bay Company's ship on a blank Imperial and timber board sign on Jokerine's blank board (`SignInnBlank.nif`), centred on its panel, at the Company house on Blackwood Way: made (`newworld/sources/art/trade-marks.json`).

That comes to 30 cells: 16 held, 2 nearest held that the owner sees hung before they are settled (Archon's spell
seller and fletcher), none sourced from a mod we do not hold, and 12 to make. The 12 cells to make come down to
**7 distinct things**:

1. Six trade marks for the Argonian and BM&V towns (the alchemist and sap seller, the smith, the lodge, the general
   trader, the spell seller and the clothier). Each comes in two accepted kinds, and the drafter chooses between them
   case by case: a mark on the held woven disc, made by Fal from the held disc and finished by hand, or a trade banner
   of the faction-banner kind in leather, a woven reed mat, crocodile hide or snakeskin. Made: `newworld/sources/art/trade-marks.json` names each
   mark, its subject, its carrier and the instruction that made it.
2. One factor's sign: the Topal Bay Company's ship on Jokerine's blank board, painted as the game paints a board
   (made; `trade-marks.json`).

If the owner refuses the nearest banners once he sees them hung, two more are made: a spell seller's and a fletcher's
mark dyed into a Morrowind shop banner.

**How a drafter places them.** At Archon, the mod's own banner records by form id (below). At an Imperial or timber
inn, Jokerine's inn board where the drafter judges it fits the place's culture, and no board or another held one where
it does not; the inn board is the drafter's choice for each place, not a rule for every inn.

**Archon's banners are held records, not new art.** Journey to Baan Malur already holds every one of these banners as a
movable static of its own: the vanilla Whiterun hall banner with an alternate texture pointing at one of the mod's
texture sets (`MorrowindSmithBanner` and the rest), each with Dragonborn's banner normal map. The mod hangs them in its
own towns (11 cornerclub, 9 pawn, 7 goods, 7 welcome, 4 clothier, and 3 each of the alchemy, book and smith banners).
So a drafter places the mod's own record by its form id, as any held static, and no record of ours is needed. The cloth
is 1.27 m wide and 2.21 m long, the same as Raven Rock's (1.32 by 2.21), and the picture sits on it whole and the right
way up (`out/newart/trade-signs/held/archon-sheet.png`). The model leans 37 degrees in its rest pose, so the placed
reference is turned to hang it straight against the wall.

**The owner accepted these banners where they are appropriate**, so Archon's eight shop cells hang in one hand,
Morrowind's own marker language on pale hide, in place of Raven Rock's two dark brown banners (both are shown on the
sheet). Archon's fence hangs nothing (a fence is hidden), so the pawn banner is not
used.

**Checked against the records (2026-12-01).** The Topal Bay Company is Imperial. Its house is in Gideon, on Blackwood
Way (`story/design/quests/lines/merchants.md`), so the factor's sign is in the timber row at Gideon and no longer in the
Dunmer row: Archon has only the old Company yard, where its wharf smith works. The Company also has a trader in Fort
Wrackmoth's yard; forts hang no sign. Two records disagree, and this is not yet settled: Archon's pinned-source note
still says that the city's halls "hold the Company house". Archon's own traders are the Argonian harbour folk's, but
they work in the Dunmer halls carried from Journey to Baan Malur, and the marker follows the building it hangs on, so
Archon's cells stay Raven Rock banners.
