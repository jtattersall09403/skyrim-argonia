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
| BM&V towns and cities (Helstrom, Blackrose, Thorn, Kharaxos, Alten Corimont) | 4, **to be made** (as above) | 3, **to be made** (as above) | 4, **to be made** (as above) | 5, **to be made** (as above) | 4, **to be made** (as above) | bookseller 1, **to be made** | none |
| Nordic and Imperial timber towns, villages and farms | 8, **held** | 9, **held** | 26, **to be made** (picture only) | 26, **held** | 9, **held** (sourced resource already in our stack) | clothier 4 **held**; bookseller 2 **held** | none |
| Imperial stone stations and outposts (Bell Station, Uzu-Tegh, Teth-Kasa Station) | forts: none | none | 2, **to be made** (picture only) | 3, **held** | none | none | none |
| Dunmer (Archon, and Dunmer villages) | Archon 1, **to be made** (banner picture) | Archon 1, **held** | Archon 1, **to be made** (banner picture); village inns none | Archon 1, **held**; villages none | Archon 1, **to be made** (banner picture) | Archon: clothier, bookseller, fletcher, **to be made** (banner picture) | Archon 1, **to be made** (picture on a held board) |
| Camps, tents, ships, forts | none | none | none | none | none | none | none |

What each verdict is, cell by cell:

- **Argonian and BM&V towns: to be made, as a picture on a held model.** We hold an Argonian woven hanging: the round
  woven disc on a stick frame in Mud Mother Grove (`GV_Meshes/ArgonianNest/WallHanging01.nif` and `02`, 47 cm across,
  94 triangles, with its own colour and normal textures: a spiral and a red mark painted on the weave). It is the
  right object for an Argonian door, and Bethesda's Raven Rock banners are the same idea in Dunmer cloth. No sign is
  held in an Argonian style: King of the Murkmire hangs vanilla's Riverwood blacksmith sign (`SignMurkmireBlacksmith01`),
  Cipactli's road signs are Xanmeer stone way-markers, and the BM&V sign post is Phitt's Aldredanyia (Bosmer) post.
  Nexus was searched (below) and holds no Argonian, tribal or woven shop sign. So the six trade pictures (smith,
  alchemist, inn, general trader, spell seller, clothier or bookseller) are painted onto the woven disc's colour
  texture; no new model is made. Helstrom, of the grown-root kit, hangs the same disc with the chimes the lore puts at
  every threshold (Mud Mother Grove's `ArgonianBoneChime01` and `02`, held). Comparator: the Raven Rock banner for the
  idea, the Whiterun alchemist's sign for the paint.
- **Nordic and Imperial timber: held, used as they are.** These places are carried from Nordic and Imperial timber
  buildings, and the vanilla boards fit the walls they hang on. Smith: the Whiterun or Riften blacksmith's iron
  horseshoe sign. Alchemist: the Whiterun or Riften alchemist (mortar and fumes, no Nordic motif). General trader:
  Whiterun or Windhelm general goods (the scales). Clothier: Solitude's Radiant Raiment (thread and needle). Spell
  seller: Jokerine's `SignMagic1` (in `jokerine-misc-resources`, already a row in our stack). Bookseller: Dawn of
  Skyrim's `SignBookstore` (in `dawn-of-skyrim`, already a row). Only the **inn** needs a picture: every vanilla inn
  sign carries the name and picture of one particular Skyrim inn, so our inns get our own inn picture painted on
  Jokerine's blank inn board (`SignInnBlank`, held), which is the vanilla inn board with its panel left blank.
- **Imperial stone stations: held for the general trader** (Solitude's `SignSBitsandPieces` on its iron bracket);
  **the inn picture to be made** on Solitude's Winking Skeever board, the same picture as the timber inns.
- **Dunmer: held for the alchemist and the general trader** (Raven Rock's two trade banners and their post, used as they
  are); the smith, inn, spell seller, clothier, bookseller and fletcher of Archon **to be made** as banner pictures on
  the same held banner and post, in the Raven Rock manner. Dunmer villages, like Skyrim's small places, hang none.
- **The Company's factor** at Archon: **to be made** as the Topal Bay Company's ship design painted on the East Empire
  Company's held sign (`seastempiresign.nif`, the 274 cm painted plank sign in Solitude's docks), whose painted ship on
  weathered planks is the nearest thing in the game. The design the owner liked is kept; its colour and flatness are
  mended to match the East Empire Company's paint.

**Counts.** Cells with a place and a sign: 30. Held, used as they are: 9. Sourced from a mod not yet held: 0 (Nexus
offers nothing that fits a cell better than what we hold; the replacers below are all Nordic). To be made: 21 cells,
which come down to **15 pictures painted on held models, and no new model**: seven trade pictures on the woven disc
(smith, alchemist, inn, general trader, spell seller, clothier, bookseller), shared by the Argonian and the BM&V towns;
one inn picture, used on two held boards; six Dunmer banner pictures (smith, inn, spell seller, clothier, bookseller,
fletcher); and the factor's board. In the timber row the counts include villages and farms; a farm hangs a sign only
where its record makes it an inn for travellers.

### Nexus, searched 2026-12-01

Searched with `tooling/nexus_search.py` in both Nexus games, by mod name and description: "shop signs", "signs
resource", "tavern sign", "merchant sign", "signboard", "hanging sign", "store signs", "shop banners", "dunmer signs",
"morrowind signs", "Argonian sign", "trade banners", "guild banners", "sign pack". What came back that holds signs:

| Mod | What it holds | Fits a cell? | Permission as its page states it |
|---|---|---|---|
| [Skyking Signs](https://www.nexusmods.com/skyrimspecialedition/mods/112902) (Skyking2020) | New meshes and textures for the vanilla shop signs | No: Nordic, replaces vanilla | Not read (mod permissions are parked on #110) |
| [Skyrim 3D Signs](https://www.nexusmods.com/skyrimspecialedition/mods/21338) (mathy79) | 3D replacers of the vanilla inn and shop signs | No: Nordic | Not read |
| [Signs of Skyrim SE](https://www.nexusmods.com/skyrimspecialedition/mods/22292) (Autan Waspeez) | Replacements for the shop and inn signs | No: Nordic | Not read |
| [Lordbound - Highreach Shop Signs](https://www.nexusmods.com/skyrimspecialedition/mods/162343) (Kelretu) | Unique signs for one mod's town | No: Nordic, tied to its town | Not read |
| [Signs - A Resource Pack](https://www.nexusmods.com/skyrimspecialedition/mods/124315) | Ten signs for modders | No: Nordic boards | Not read |
| [Willybach's Generic Signs Resource](https://www.nexusmods.com/skyrim/mods/98360), [Liam's Blank Signs](https://www.nexusmods.com/skyrim/mods/93613), [Hanas Blank Roadsigns](https://www.nexusmods.com/skyrim/mods/33392) | Blank and generic boards from Jokerine's template, for the 2011 game | No: the same board we hold | Not read |

Nothing Argonian, tribal, woven or Dunmer came back. The held pieces above are therefore the reuse.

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

- **Argonian towns, smith** (Lilmoth): make: smith mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **Argonian towns, alchemist** (Korydon, Lilmoth): make: alchemist mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **Argonian towns, inn** (Inoja, Jal-Veesa, Korydon, Lilmoth, Toklea): make: inn mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **Argonian towns, general** (Inoja, Jal-Veesa, Korydon, Lilmoth, Toklea): make: general mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **Argonian towns, spells** (Jal-Veesa, Korydon, Lilmoth): make: spells mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **Argonian towns, clothier** (Lilmoth): make: clothier mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **BM&V towns, smith** (Blackrose, Helstrom, Kharaxos, Thorn): make: smith mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **BM&V towns, alchemist** (Blackrose, Helstrom, Thorn): make: alchemist mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **BM&V towns, inn** (Alten Corimont, Blackrose, Helstrom, Thorn): make: inn mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **BM&V towns, general** (Alten Corimont, Blackrose, Helstrom, Kharaxos, Thorn): make: general mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **BM&V towns, spells** (Alten Corimont, Blackrose, Helstrom, Thorn): make: spells mark on the held woven disc (Mud Mother Grove WallHanging01), by Fal with the disc's own spiral as the style reference.
- **BM&V towns, books** (Alten Corimont): held: dawn-of-skyrim SignBookstore (the bookshop board we hold; Jel has no written tradition, so the one bookseller of these towns is a foreign trade).
- **Nordic and Imperial timber places, smith** (Gideon, Gul-Tej, Jarecai, Mir-Xal, Soulrest, Stormhold, Truowa, Tsonac): held: Skyrim.esm SignWRBlacksmith01 / DLC2SignRRBlacksmith01.
- **Nordic and Imperial timber places, alchemist** (Gideon, Gul-Tej, Myroleon, Slough Point, Soulrest, Stormhold, Truowa, Tsonac, Uluo): held: Skyrim.esm SignWRAlchemyShop01 / SignRTAlchemyShop01.
- **Nordic and Imperial timber places, inn** (Amalaja, Gaweja, Gideon, Gul-Tej, Hixinoag, Ixa-Ruu Farm, Mereweather Estate, Mir-Xal, Olvani, Reedfall Farm, Renhu, Sal-Axan, Slough Point, Soulrest, Stormhold, Surkina, Tal-Neesh Farm, Tapauo, Tenmal, Truowa, Tsonac, Uluo, Urvyn Farm, Wattle-Pool Farm, Xi-Inou, Yalugo): make: a fish over a cup on Jokerine's held blank inn board, by Fal with a vanilla inn board as the style reference.
- **Nordic and Imperial timber places, general** (Aroxhu, Badal, Gideon, Gul-Tej, Jarecai, Ka-Asei, Karketa, Khiar, Marzai, Mir-Xal, Naxan, Nemeon, Oxayo, Sal-Axan, Shalaia, Slough Point, Soulrest, Stonecut Quarry, Stormhold, Tapauo, Tidewatch Homestead, Truowa, Tsonac, Uluo, Xi-Inou, Yuva-Goli): held: Skyrim.esm SignWRGeneralGoods / SignWHGeneralGoods.
- **Nordic and Imperial timber places, spells** (Aroxhu, Gideon, Hirecan, Jarecai, Soulrest, Stormhold, Tsonac, Uluo, Xibcan): held: jokerine-misc-resources SignMagic1.
- **Nordic and Imperial timber places, clothier** (Aroxhu, Badal, Soulrest, Truowa): held: Skyrim.esm SignSRadiantRaiments.
- **Nordic and Imperial timber places, books** (Hirecan, Xibcan): held: dawn-of-skyrim SignBookstore.
- **Imperial stations, inn** (Bell Station, Uzu-Tegh): make: a fish over a cup on Jokerine's held blank inn board, by Fal with a vanilla inn board as the style reference.
- **Imperial stations, general** (Teth-Kasa Station): held: Skyrim.esm SignSbitsandPieces.
- **Dunmer city, alchemist** (Archon): held: Dragonborn.esm DLC2BannerAlchemy01 on DLC2RRBannerPost01.
- **Dunmer city, general** (Archon): held: Dragonborn.esm DLC2BannerGeneralGoods01 on DLC2RRBannerPost01.
- **Dunmer city, smith** (Archon): make: smith mark dyed on Raven Rock's held trade banner, by Fal with that banner as the style reference.
- **Dunmer city, inn** (Archon): make: inn mark dyed on Raven Rock's held trade banner, by Fal with that banner as the style reference.
- **Dunmer city, spells** (Archon): make: spells mark dyed on Raven Rock's held trade banner, by Fal with that banner as the style reference.
- **Dunmer city, clothier** (Archon): make: clothier mark dyed on Raven Rock's held trade banner, by Fal with that banner as the style reference.
- **Dunmer city, books** (Archon): make: books mark dyed on Raven Rock's held trade banner, by Fal with that banner as the style reference.
- **Dunmer city, fletcher** (Archon): make: fletcher mark dyed on Raven Rock's held trade banner, by Fal with that banner as the style reference.
- **Nordic and Imperial timber places, factor** (Gideon): make: the Topal Bay Company's ship painted on the East Empire Company's held plank sign (seastempiresign.nif), at the Company house on Blackwood Way; that sign as the style reference.

That comes to 30 cells: 10 held, none sourced, and 20 to make. The 20 cells to make come down to **14 distinct things**:

1. Six marks on the held woven disc, one each for the alchemist and sap seller, the smith, the lodge, the general
   trader, the spell seller and the clothier.
2. Six marks dyed on Raven Rock's held trade banner, one each for the smith, the inn (a cornerclub cup and a saltrice
   stalk), the spell seller, the clothier, the bookseller and the fletcher.
3. One inn board: a fish over a cup on Jokerine's held blank board.
4. One factor's plank: the Topal Bay Company's ship on the East Empire Company's held plank sign.

**Checked against the records (2026-12-01).** The Topal Bay Company is Imperial. Its house is in Gideon, on Blackwood
Way (`story/design/quests/lines/merchants.md`), so the factor's sign is in the timber row at Gideon and no longer in the
Dunmer row: Archon has only the old Company yard, where its wharf smith works. The Company also has a trader in Fort
Wrackmoth's yard; forts hang no sign. Two records disagree, and this is not yet settled: Archon's pinned-source note
still says that the city's halls "hold the Company house". Archon's own traders are the Argonian harbour folk's, but
they work in the Dunmer halls carried from Journey to Baan Malur, and the marker follows the building it hangs on, so
Archon's cells stay Raven Rock banners.
