# People's looks: the plan (owner #108, C2)

The owner asked for people's appearances to be made from a configuration, not by hand one by one: bodies and faces
that always match, Argonian looks that differ by tribe and region with variation person to person, built as a
hierarchy, and remembering that not everyone who lives in a region comes from it. This is the plan and how it is built:
each person's own look written into their record and baked by the build (sections 3 and 5).

## What changed in this pass (2026-11-29)

The first search for this document was thin, and its conclusion (colour, markings and weight only) is withdrawn.
Searching the Nexus API properly found about forty real Argonian shape, skin, eye and face mods and race mods for
Sarpa, Kothringi and Lilmothiit; section 4 now lists them with what each adds, whether our faces must be baked again,
what each needs and the author's own permission words, counts what our source mods hold (no Argonian head part at all,
one Naga race that is a relabelled Argonian), names a real part for every culture in the ten-metre table, answers the
three unplaced peoples and rewrites the owner's calls. Permission panels on Nexus cannot be read by a tool: those are
the owner's to read, link by link.


## 1. How Skyrim does it, and why heads stop matching bodies

- **What draws a face.** A person's record names a race, a sex, head parts (head, eyes, brows, hair, horns or
  frills for beast races), face morphs, a face texture set and tint layers (skin tone, markings, war paint), and a
  weight (thin to heavy). The Creation Kit bakes those into two files per person: a head mesh
  (`facegeom/<plugin>/<form id>.nif`) and a tint texture (`facetint/...dds`). The game draws the head from the baked
  files and the body from the race's (or the person's own) skin.
- **The dark or grey face, and the wrong head.** When the baked files are missing, or no longer agree with the
  record (a head part, a tint, the race, the skin or the weight changed after the bake), the head is drawn dark, grey
  or in the wrong colour against the body, or the neck shows a seam. Agents before have changed records after the
  bake, or given a head of one look a body of another; decision 0014 records the dark-face rule.
- **The rules that guarantee a match.** (1) Everything that reaches the head is fixed before the bake and never
  changed after without a new bake. (2) The skin-tone tint and the body skin come from one race and one complexion.
  (3) A person templated with Use Traits takes the template's race, head, body, weight and baked face whole: there
  is nothing left to disagree.
- **Crowds.** Skyrim makes crowds from templates: its guards, bandits and townsfolk are a handful of trait templates
  reused many times (GuardWhiterunSonsTemplate behind every Whiterun guard), varied by levelled character lists. We
  use no levelled lists (decision 0035) and choose by a person's seed instead.

## 2. The hierarchy and how one person resolves

`newworld/sources/looks/profiles.json`: province > race > people or culture > household > person. Each level names
only what it changes: head sets, markings, scale palette, complexion range, weight range, age mix, skin.

- **Origin, not residence.** A person resolves from their own `culture_id` (their origin) and, for the lore's
  peoples, `people` (Naga, Paatru), never from the place or region they live in. A Naga trader living in Helstrom
  looks Naga; only her clothes follow where she lives (place-stock). Other races (Dunmer, Imperials, Khajiit,
  Bretons, Bosmer and the rest the region records name) go through the same hierarchy with simpler race profiles; a
  culture's Argonian looks never reach a person of another race.
- **The household** shares the family's culture and so its palette, but never a face.
- **The person** gets their own look, drawn from the merged profile by their own id (`tools/places/looks.py`
  `person_look`, section 3); no two people of one place share one.

Worked example: a Naga woman living in Helstrom resolves through the Naga profile, which gives
her the heaviest build (weight 80 to 100), the darkest palette and a horned head; Helstrom's Root-Folk profile is
never read for her.

## 3. A look and a baked face for everyone

The numbers: 258 places hold 2,129 people; the seven built places hold 165 (Helstrom 110 Root-Folk, Jal-Veesa 22
Sedge-Wardens). The place builder makes each person by copying a source mod's person, and our source mods hold only a
handful of Argonians (Helstrom's 110 stand on four source people), so a copy's own face would repeat a face thirty
times in one city, and most of those source people have no baked face at all.

- **Each person has their own look.** `tools/places/looks.py` `person_look` draws every choice from the merged profile
  by the person's own id: head set, markings, palette, weight, the eighteen face morphs, nose, eyes and mouth. Every
  choice is a part the race itself allows, measured from the load order (`newworld/sources/looks/race_parts.json`,
  made by `ArgoniaPlacesBuild racelooks`): the race's playable head parts by type, its tint masks and their preset
  colours, and the span of each morph over the load order's own people of that race and sex (Skyrim's 69 Argonians
  span nearly the whole range; a look is drawn from the middle three-fifths of it). A palette is the race's own
  skin-tone preset nearest the palette's colour (`palettes` in `profiles.json`), and height is within 0.95 to 1.05. A
  look is drawn once: a person whose face is made keeps it (section 5). A place's new looks are drawn together, clear of
  the made ones (`place_looks`, in id order): one that
  reads like a face already given at walking distance is drawn again with a salt. Distance (`face_distance`) counts
  what reads at a glance first (crest or horns 3, skin tone 2, markings 1.5, eyes 1) and the face's shape and build
  only on top of a glance difference; two faces of one place nearer than 2.0 fail `faces` (`near_face`).
- **Named and quest people** keep an authored look: a `look` object in their row of the people source
  (`newworld/sources/people/<place>.json`) names any of `heads`, `markings`, `palette`, `weight`, and each one it
  names wins over the drawn choice.
- **Everyone with a look is baked.** The Creation Kit exports any number of faces in one run, so the cost of a face
  for everyone is play-machine minutes, not a design. Only a person kept on the source's own look (no row in the
  people source) wears the source person's baked face, copied (section 5).
- **Other races** go through the same rules with their own race profile (hair long, short or bald by the hair part's
  name).

## 4. What the cultures look like at ten metres, and what delivers each

From the culture records (newworld/story/data/db/culture.jsonl) and the lore (story/lore). Each line is in the
profiles file as a culture's `why`. Every Nexus link below was found by searching the Nexus API (names and
descriptions, Skyrim SE and Skyrim LE, by Argonian, horns, frills, crests, feathers, fins, tails, eyes, warpaint,
race, Saxhleel, Naga, Sarpa, Kothringi and Lilmothiit, then by the authors of the best-known Argonian mods and of
King of the Murkmire) and each description was read through the API. Nexus's own pages refuse automated reads, so
the permissions panel of each page (the licence checkboxes) has not been read: "panel: owner to read". What is
quoted is the permission wording the author wrote in the description. Links are `nexusmods.com/skyrimspecialedition/mods/<id>`
unless the entry says LE (`nexusmods.com/skyrim/mods/<id>`).

### 4.1 What our source mods already hold for Argonians and other races (counted)

Read from the plugins on the build machine with a record reader (all records, groups and compressed records walked).

| Source | Head parts added (HDPT) | Races added | Tint layers | Argonian people (NPC records) |
|---|---|---|---|---|
| Black Marsh & Valenwood: `Black Marsh.esm` (141,556 records) | 0 | 20 races, of which one Argonian copy (`ArgonianRaceDUPLICATE001`, a copy of the vanilla race) and `LoathialTribe` (a creature) | Argonian copy: 19 male, 18 female (skin tone, forehead, eye sockets, eye liner, nostrils, laugh lines, cheeks, lips, chin, neck, six stripe sets, dirt) | 27 on the vanilla Argonian race (head parts and face come from vanilla), none with a custom head part |
| `Black Marsh North.esp` (71,379 records) | 0 | 3: the same Argonian copy and `BMNagaRace`, a Naga race (copy of the Argonian race, 4 head part slots per sex, 19 male and 18 female tint layers, no head part of its own) and `MegaRace` | as above, twice | 22 on the vanilla Argonian race, plus 4 Naga (`BMNaga1Green`, `BMNaga1brown`, `BMNaga1blueLeader`, `BMNaga1blue`) |
| `Valenwood.esp` (69,244 records) | 0 | 5: spider, zombie, centaur, griffin and `Succubusrace` (67 tint layers) | Succubus only | no Argonians (Bosmer, Imperials and creatures) |
| King of the Murkmire (pancake0723) | its plugin is not kept on this machine, so its records cannot be counted here; its assets are: 183 baked face meshes and 186 baked face tints (one per person it adds or re-faces), an `argonianfins` folder (9 meshes plus 32 in `extras`: fins, ridges, cheek, brow and jawline pieces, left and right), a `hair` folder of 92 meshes (feather brows, feather punk and more) and Argonian cheek, brow and jawline textures | not readable | not readable | not readable |
| Skyrim.esm, Update.esm, Dawnguard, Dragonborn, Tropical Skyrim | not readable: the game and Tropical Skyrim plugin are not on this machine (they live on the play machine). The Argonian copy in Black Marsh.esm is the vanilla race, so the vanilla race has the same 19 and 18 tint layers | not readable | the same | not readable |

So: our source mods add no Argonian head part at all, and one Naga race that is only a re-labelled Argonian (same head
parts, same tint layers, its look comes from four hand-set NPC records). The tribe-and-person variety has to come from
a part pool we bring in. The counts for Skyrim.esm, Tropical Skyrim and the King of the Murkmire plugin can be taken on
the play machine with xEdit (it holds those plugins); that is the only reading not made here.

### 4.2 The parts that exist (what each adds, bake, requirements, permission words)

"Bake" means our look templates (section 3) must be baked with the part chosen; any part that adds a head part, a tint
mask or a skin texture the face is baked from needs it, and it is one batch for all templates. "Runtime" is what the
page says; our runtime is the one pinned in decision 0002, and every ESL-flagged plugin below needs a game of 1.6.1130
or later (or the Backported Extended ESL Support mod) as the pages themselves say.

**Head shapes: horns, fins, crests, feathers, whiskers, spines (the tribal shape)**

| Mod (author, link, size) | What it adds | Bake / requirements / runtime | Permission words in its description | Adopt |
|---|---|---|---|---|
| [BeastHHBB](https://www.nexusmods.com/skyrimspecialedition/mods/38480) (Mharlek1, mod 38480, main file 197 MB, updated 2026-11-28) | A vanilla-style expansion of Khajiit and Argonian creation: many new hairs, beards, brows, horns, feathers; an NPC replacer; presets; the same author's [Argonian HDT-SMP feathers](https://www.nexusmods.com/skyrimspecialedition/mods/168030) | Bake needed. Requires USSEP for the NPC part; the player-only file has none. Current SE | no permission text in the description beyond "No support for this"; panel: owner to read | yes |
| [Children of the Hist, an Argonian NPC overhaul](https://www.nexusmods.com/skyrimspecialedition/mods/98103) (SassiestAssassin, 98103, updated 2026-09-06) | Every Argonian NPC re-made with new "hairs" from other Elder Scrolls games, feathers, eyes, body scales, custom tails and tongue colours; its description says it aims to show the lore's tribes ("the colorful Bright Throats, the mysterious Naga, the feathered Sarpa"). Its texture files are the tribal scale palette | Ships baked faces for the vanilla NPCs; for our people the parts are used, the faces re-baked. Requirements: none; 2k textures included, 4k and 1k in options; ESPFE; SkyPatcher version. Current SE (BEES for older) | "Not strictly compatible with mods that edit the same NPC records"; patches by others: see the author's open-patching line under Argonian Crests; panel: owner to read | second source |
| [Argonian Crests](https://www.nexusmods.com/skyrimspecialedition/mods/102860) (SassiestAssassin, 102860, 28 MB) | 9 new head-crest and frill choices for both sexes (parasaur and others), tinted by hair colour | Bake needed; ESPFE; textures untouched; built for High Poly Head, probably works on vanilla heads | "Patching and translation permissions are 100% open as long as they require this original file. Use of assets in mods NOT accepting any money is fine with appropriate credit" | yes |
| [Better Argonian Horns](https://www.nexusmods.com/skyrimspecialedition/mods/80568) (SassiestAssassin, 80568, v2.4, 2 MB) | Colour-corrected, higher-poly horns that keep the skin tone only on the base, no longer hidden by most helmets | Bake needed; ESPFE; options for High Poly Head and Hott Argonians | "NPCs - will need a patch to be effected"; patches page lists open options; panel: owner to read | yes |
| [Kabu's Argonian Fins](https://www.nexusmods.com/skyrimspecialedition/mods/65428) (Kabunouveau, 65428, v2.0, 2 MB) | New high-poly fins, alone and combined with the vanilla hairstyles; scale lighting matches the body | Bake needed. Requires Argonian Head Specular Fix unless a head replacer is used; Backported Extended ESL Support only below 1.6.1130; patches for FVAR and Better Argonian Horns | description lists patch cases only; panel: owner to read | yes |
| [Argonian Face Horns](https://www.nexusmods.com/skyrimspecialedition/mods/115265) (Whiskers, 115265, 803 KB) | 37 snout-horn options on a RaceMenu slider; uses the vanilla horn meshes | Bake needed. Requires RaceMenu. Current SE | "If you wanna make a patch or addon for this, go ahead"; panel: owner to read | yes |
| [Argonian Creation Extended](https://www.nexusmods.com/skyrimspecialedition/mods/114579) (Whiskers, 114579, v1.2, 3.8 MB) | About 20 face-shape sliders for the snout and jaw from real reptiles: this is the one that changes shape (Naga snouts) | Bake needed (morphs are baked into the face). RaceMenu; High Poly Head compatible; ESPFE | permission words not in the description; panel: owner to read | yes |
| [Hana's Basic Beards, Argonian](https://www.nexusmods.com/skyrimspecialedition/mods/71274) (Hanaisse, 71274, 3.5 MB) | 21 spine-style "beards" in the facial hair slot, skin-tinted | Bake needed; ESL | "Open permission is granted for the use in Follower or NPC overhaul mods" | yes |
| [Aquatic Elegance, koi whiskers](https://www.nexusmods.com/skyrimspecialedition/mods/97363) (RVX, 97363, 1.4 MB) | 4 whisker styles per sex (with or without physics) | Bake needed; scars slot | "Since permissions are open, anyone can do it, if they want to" | yes |
| [Dread Tentacles, HDT hair for Argonians](https://www.nexusmods.com/skyrimspecialedition/mods/39112) (CthulhuFatagn, port of ClarkWasHere, 39112) | 10 tentacle-like head appendages (the Naga and Paatru look) | Bake needed; HDT physics | description says the original author permitted the port; no further terms; panel: owner to read | no |
| [Hott Argonians with Argonian Feather Hair](https://www.nexusmods.com/skyrimspecialedition/mods/51501) (KrittaKitty and nerdofprey, port by Mords, 51501) | Feather hair set and an NPC overhaul of the vanilla Argonians | Bake needed | "I do not claim ownership of any of these assets"; panel: owner to read | no |
| [Horns Aplenty](https://www.nexusmods.com/skyrimspecialedition/mods/41022) (NerevarineKhajiit, 41022, 16 MB) | A RaceMenu horn slider with models from TDN Equipable Horns, Billyro's Ornate Dremora Horns and Faelrin's Wearable Dragon Horns | Bake needed; RaceMenu. Last updated 2020 | "(with permissions to redistribute their models...)" | no |
| [Argonian Fins](https://www.nexusmods.com/skyrimspecialedition/mods/2504) (Chilean Wolf, 2504, 1.6 MB; its LE twin [here](https://www.nexusmods.com/skyrim/mods/55707)) | Fins and ridges for both sexes (the set King of the Murkmire already carries) | Bake needed; 2016 SE port | no terms in description | yes |
| [Horns Are Forever](https://www.nexusmods.com/skyrimspecialedition/mods/1139) (Chilean Wolf, 1139) | Horns stay on with headgear, works on NPCs | no bake of its own | no terms in description | yes |

**Skin, scale, eye and paint (the colour palette of each tribe)**

| Mod | What it adds | Bake / requirements | Permission words | Adopt |
|---|---|---|---|---|
| [Flawn's Vanilla Argonians Redux](https://www.nexusmods.com/skyrimspecialedition/mods/43389) (Lordflawn, 43389, v2.0 2025) | 4k/2k vanilla-style retexture with body options (CBBE, UNP, SOS, muscle) and a feathers fix; optional spikeless-heads file | Body and face textures: re-bake | "You may not reupload this mod as is onto any other website. You may use my textures as a base for your own mod, so long as you give credit. You may make compatibility patches... You may port this mod" | yes |
| [Flawn's Argonian Overlays](https://www.nexusmods.com/skyrimspecialedition/mods/33883) (Lordflawn, 33883) | Two-tone neck and torso overlays (RaceMenu overlays, needs face overlays enabled) | Overlays are separate from the baked face | permission words not in description | yes |
| [Forgotten Argonian Roots (FAR)](https://www.nexusmods.com/skyrimspecialedition/mods/1704) (FafnyB, 1704) | Males crocodile-like, females snake-like skin with three female pattern variants | Re-bake | credits only; panel: owner to read | second source |
| [Riverborn Argonian Skin](https://www.nexusmods.com/skyrimspecialedition/mods/84819) (Riverbord, 84819) | A more draconic face and body mix | Re-bake | "Drachis has open permissions on their textures"; the SSEUT upscale used "with permission" | second source |
| [Feminine Argonian Textures](https://www.nexusmods.com/skyrimspecialedition/mods/184) and [Masculine Argonian Textures](https://www.nexusmods.com/skyrimspecialedition/mods/185) (MONSTERaider, chameleon and lizard variants) | Two scale looks, chameleon and lizard, per sex, 15,000 to 35,000 endorsements | Re-bake | no terms in the first line of the description; panel: owner to read | second source |
| [Argonians Enhanced Remade](https://www.nexusmods.com/skyrimspecialedition/mods/93212) (ChriB0ckN0ck, 93212) | 2K HD tint masks, 512 eyes, mouth and scar textures | Tint masks change the baked face tint: re-bake | "If you want a patch... you can suggest it in the comments" | no |
| [Beast Race Bodypaints](https://www.nexusmods.com/skyrimspecialedition/mods/20446) (DomainWolf, 20446) and [Vanilla Makeup HD, beast races](https://www.nexusmods.com/skyrimspecialedition/mods/24482) (DomainWolf, 24482) and [Vanilla Warpaints Absolution](https://www.nexusmods.com/skyrimspecialedition/mods/20751) | Argonian-themed body and face paints (RaceMenu overlays) and HD racial tint masks for all races | Overlays: not baked into the face; tint masks: re-bake | permission words not in the description; panel: owner to read | second source |
| [Kala's Eyes, beast race edition](https://www.nexusmods.com/skyrimspecialedition/mods/42298) (Kala, 42298) and [Drachis Argonian Eyes](https://www.nexusmods.com/skyrimspecialedition/mods/5440) | Lore-friendly Argonian eye colours (Kala's adds the ESO variants) | Bake needed (eyes are head parts) | Kala's: "This mod is a modder's resource now. You are free to use them for your own mods, the only thing I ask - please mention that you used my assets and provide the links" | yes |
| [An Argonian Eye Fix](https://www.nexusmods.com/skyrimspecialedition/mods/127795) (WhiskersIsTheCat, 127795, 2026) | Fixes vanilla Argonian eye morphs so eyes turn; patches for Kala's, LM's and CNPCO | none | patches welcome; panel: owner to read | yes |
| [Argonian Retexture SE](https://www.nexusmods.com/skyrimspecialedition/mods/126279) (Kript and DelutedOreo64, 126279) | 4K upscale of the vanilla Argonian | Re-bake | the uploader states the original author never replied: "I decided it would be better to ask for forgiveness than wait". Do not adopt: no permission | no |

**NPC and face overhauls (whole-face looks)**

| Mod | What it adds | Notes | Adopt |
|---|---|---|---|
| [Complete NPC Overhaul, Argonians, High Poly Head](https://www.nexusmods.com/skyrimspecialedition/mods/57701) (Kittierae, 57701, 2023) | Every Argonian NPC on High Poly Head with custom faces, new horns and feathers, skin and eye colours, markings; Fins addon | Requires Argonian Fins (Chilean Wolf) for the fins addon; standalone version without USSEP; patch list; permission words not in description; panel: owner to read | second source |
| [Not Quite Vanilla NPC Overhaul, Argonians](https://www.nexusmods.com/skyrimspecialedition/mods/44173) (Kittierae, 44173) | The author's earlier Argonian overhaul in the classic style | "I give full permission to anyone to create patches as they see fit!" | no |
| [More Argonians of Skyrim](https://www.nexusmods.com/skyrimspecialedition/mods/33436) (doomguy01, 33436) | New Argonian followers and NPCs with RaceMenu presets for females | presets only; panel: owner to read | no |
| [Snix, Argonian female preset](https://www.nexusmods.com/skyrimspecialedition/mods/72866) (Loveinsilk) and [Argonian Naga breeding male preset](https://www.nexusmods.com/skyrimspecialedition/mods/98741) (katiexmongo, needs Beast Race Bodypaints) | Single RaceMenu presets | Presets show a look can be a few kilobytes, no plugin | no |

**Tool for variety at scale**: [EBD, Everybody's Different Redone](https://www.nexusmods.com/skyrimspecialedition/mods/15257) (MongoMonk, 15257, 2021) distributes textures, hair and eye choices by race to NPCs; it is a SkyProc patcher, old, and we have no need of it: our resolver (section 2) is the distributor. SynthEBD (the successor, a Mutagen patcher on GitHub, not Nexus) does the same with rules by race, faction or NPC; no Argonian ruleset was found for it, and it would only duplicate the resolver. Not adopted.

**The skeleton, the feet and the body** (head to body match): [Argonians are not Mammals](https://www.nexusmods.com/skyrim/mods/51232) (LE, Lightningo) and [FK's Diverse Racial Skeletons, female Argonian edit](https://www.nexusmods.com/skyrimspecialedition/mods/99143) (inside Sassy's Assorted Argonian Adjustments, 99143, whose permission words are "Patching and translation permissions are 100% open as long as they require this original file. Use of assets in mods NOT accepting any money is fine with appropriate credit") adjust the body; Racial Body Morphs ([20684](https://www.nexusmods.com/skyrimspecialedition/mods/20684)) gives each race its own height and build, a way to make Naga larger. The raptor and digitigrade feet ([Digitigrade Beast Races](https://www.nexusmods.com/skyrimspecialedition/mods/1975), a 2016 port) change the body skeleton and are not adopted: they alter every Argonian's stance and no head-to-body match is promised.

### 4.3 What delivers each culture at ten metres (a real part for each)

Head-part and tint changes go in our look templates; the colour palette is the skin tone tint layer and a skin retexture. The
parts named are from section 4.2 and are chosen so a person's body (our one Argonian skin set) and head always agree;
"base" means the vanilla Argonian head the race already has.

| Culture or people | Told apart at ten metres by | Delivered by (real part) |
|---|---|---|
| Root-Folk of Helstrom | deep green, horned crowns | skin tone tint moss/leaf; horns: Better Argonian Horns (80568) with Argonian Face Horns (115265) |
| Sedge-Wardens (Jal-Veesa) | pale jade, frills, slight | tint jade; frills and crests: Argonian Crests (102860); light weight |
| Shadowfen border (Stormhold) | grey-brown, plain, heavier | tint slate/mud; plain base head; heavy weight; Flawn's Vanilla Argonians Redux (43389) muscle option |
| Warden Marches | red-brown, brow marks | tint rust; brow markings: the vanilla brow tint layer, plus BeastHHBB brows (38480) |
| Archon harbour folk | amber, fins | tint amber; fins: Kabu's Argonian Fins (65428) |
| Naka-Desh | blue-black, striped | tint ink; the six vanilla stripe layers; Flawn's overlays (33883) for two-tone |
| Agaceph | small, slight, pale yellow-green | tint lime; lightest weight; scale texture: Masculine/Feminine Argonian Textures chameleon variant (185, 184) |
| Hutan-Tzel | dark plum, neck marks | tint plum; the vanilla neck tint layer; Flawn's neck overlay (33883) |
| Blackrose islanders | olive, many not Argonian | tint olive; other races' profiles |
| Chime-Keepers | oxblood red, ridged | tint oxblood; ridges: Argonian Fins (2504) ridge set (carried in King of the Murkmire) |
| Gideon frontier Lukiul | muted sage, plain, unmarked | tint sage; plain base head; Riverborn skin (84819) |
| Spray-Folk of Seafalls | pearl grey, frilled | tint pearl; frills: Argonian Crests (102860) |
| Three Waters Tribe | purple-brown, striped | tint plum; stripe layers; koi whiskers: Aquatic Elegance (97363) |
| Lilmoth coast | reddish | tint rose; FAR skin (1704) crocodile males |
| Clay-Mound People | rust orange, heavy | tint rust; heavy weight; Flawn's Redux (43389) |
| Stone-Sleepers of Tsonac | blue-grey, horned | tint sky; horns: Better Argonian Horns (80568) |
| Mine-Burners of the Banujha | soot steel-blue, brow marks | tint steel; BeastHHBB brows (38480) |
| Soulrest and the Topal coast | umber, plain | tint bark/mud; base head |
| Naga (a people) | the biggest and darkest, long snout, heavy dread-like crest | heaviest weight; tint ink; snout shape: Argonian Creation Extended (114579); crest: spines: Hana's Basic Beards (71274); size: Racial Body Morphs (20684); wide jaw and snout: Argonian Creation Extended (114579); see 4.4 for how they combine |
| Paatru (a people) | pale, wet, frilled | tint lime/pearl; frills: Argonian Crests (102860); koi whiskers (97363) |
| Sarpa (winged) | feathers, wings | see 4.4 |
| Kothringi (silver-skinned men) | silver skin | see 4.4 |
| Lilmothiit (fox-folk) | fox shape | see 4.4 |

Nothing in the table needs a mod we cannot name; what the owner must still do is read each page's permission panel.

### 4.4 The three peoples with no race of ours

- **Sarpa: needs the author's word.** [SC - Sarpa Race](https://www.nexusmods.com/skyrimspecialedition/mods/101723) (ShinglesCat, 101723, v1.3, 243 MB; the LE original is [116604](https://www.nexusmods.com/skyrim/mods/116604)) is "made for Beyond Skyrim: Argonia": a bi-gender Argonian species with scratch-made body, head and hair models, working chargen and facial animation, several Sarpa variants in RaceMenu. Its words: "DO NOT REUPLOAD THIS MOD TO OTHER SITES WITHOUT MY PERMISSION. IF YOU WANT TO SHARE OR USE MY FILES, CONTACT ME FIRST!", "You are not allowed to reupload this mod anywhere" and "There is no weight support". We would never ship its files, only point our people at its race, but "use my files, contact me first" is explicit and ours is a use the page does not name, so we wait for the author. Until the answer, Sarpa people are not placed as Sarpa; the feathered Argonian look (Children of the Hist 98103, BeastHHBB 38480) stands in and needs no permission. Its race has its own body and head, so Sarpa people get their own look templates.
- **Kothringi: usable as a dependency as it stands.** [Nedic Legends, Kothringi Race](https://www.nexusmods.com/skyrimspecialedition/mods/127831) (Vario, 127831, 60 MB, ESL, 2025) puts a silver, metallic-looking skin on a human: "They use whatever body you have and share Human head parts"; its description has credits to the texture authors it uses and states no restriction. The [High Poly Head patch](https://www.nexusmods.com/skyrimspecialedition/mods/154699) (Lord Penn, 154699) lists the race mod as a hard requirement and is also used as a dependency. Panel: owner to read. Lore has them nearly gone after the Knahaten Flu, so place a handful of survivors only. Also LE ([12125](https://www.nexusmods.com/skyrim/mods/12125), [10195](https://www.nexusmods.com/skyrim/mods/10195)): need conversion, not used.
- **Lilmothiit: usable as a dependency as it stands.** [The Lilmothiit](https://www.nexusmods.com/skyrimspecialedition/mods/40049) (FoxinTale, 40049, several fur colours) states no restriction on use and says the tail textures come from the Fallout 4 Vulpine Race "(used with permission)" and the Inari HDT tails with permission, so the permission chain belongs to the author, not to us as a dependency. [Lilmothiit Race, lore friendly vulpine race](https://www.nexusmods.com/skyrimspecialedition/mods/68786) (giggityninja, 68786) is the second source (it "Requires RaceCompatibility", 2853); two more exist, [180828](https://www.nexusmods.com/skyrimspecialedition/mods/180828) and [69873](https://www.nexusmods.com/skyrimspecialedition/mods/69873) (needs Aetherius). Panel: owner to read. Lore has them extinct, so place only hidden nomads, never a town.
- **Naga: no race mod exists, and we do not need one.** Mihail's Naga Bandits ([29655](https://www.nexusmods.com/skyrimspecialedition/mods/29655), with the [Playable Naga add-on](https://www.nexusmods.com/skyrimspecialedition/mods/30893)) is a creature-style Naga of Mihail's, not the lore's Argonian Naga; not used. The lore (story/lore/tribes.md) holds the Naga as "taller, wider-faced, 7-8 ft, beady-eyed, needle-fanged", and the Argonian Account calls them "puff adders with legs and arms" (story/lore/topics/loading-facts.md, `fact.naga-puff-adders`). The lore says puff adder, not crocodile (the crocodiles belong to the Dead-Water tribe's pets), so the look is a broad, flat, heavy head, not a long snout. What reads as Naga at ten metres, from the parts we found: (1) size first: the biggest build of any people and the heaviest weight, with Racial Body Morphs ([20684](https://www.nexusmods.com/skyrimspecialedition/mods/20684)) giving the Naga a taller skeleton (this is a body-wide change, so it is in the plan as a second source until proven in a check); (2) a wide, deep jaw and snout from the Argonian Creation Extended sliders (114579), set on the broad side; (3) the darkest tint (ink) with Flawn's overlays (33883) for a two-tone back and neck; (4) spines along the jaw and neck from Hana's Basic Beards (71274), the puff-adder ruff; (5) small snout horns from Argonian Face Horns (115265); (6) no crest and no frills, which belong to other peoples. Fangs are not delivered by any part found: the Creation Extended page names an "Overly detailed Argonian Maws" patch mod, which was not looked up. Dread Tentacles (39112) is not adopted.

## 5. How a person gets a face in the game

Every step runs by itself from the place build to the places deploy; nobody bakes, copies or lays a face by hand.

1. **The look.** The place build (`tools/places/people.py`) puts each person's `look` (section 3) into the plan, and
   `tools/ArgoniaPlaces/Build/People.cs` writes it into the person's record: head parts (the race's defaults with the
   drawn eyes and crest or hair), face morphs and face parts, the skin-tone and marking tint layers, the skin colour
   and the weight, with Use Traits off so the person draws their own face. A person with no look keeps the source
   person's face exactly: the build refuses a copy that changes its race, sex, head parts, weight, morphs or tints.
2. **Who needs a face.** A face is made once: when its person is made, or when an edit changes what shapes their face,
   which is the race, sex, culture, people, base or `look` of their people row (`ROW_SHAPES`). `accepted.json` in
   `~/.argonia/derived/argonia-faces/` records each made face: the look or source it was made from, the face fields of
   the built record, when and why, and the digest of its two files. A recorded face is used as it is, and the place's
   plan gives that person their recorded look again, whatever the code, the profiles, the source mod, the world file or
   another person has become since. `python -m tools.places.faces plan` lists every person and the face they get:
   `bake` (their own look), `copy` (a source person's baked pair) or `template` (Use Traits on a template whose pair
   the source mod ships).
3. **The copies.** `python -m tools.places.faces build` makes each new or edited copy's pair from the source person's
   own pair, read from the player's copy of the mod (loose or in its archive), with the tint path inside the head mesh
   made ours, and writes `bake.json`, the new and edited people still to bake. An edited person's old face stands until
   the new one is there.
4. **The bake.** `infra/gpu-box/records_jobs.sh facegen` sends the bake list to the play machine and runs the Creation
   Kit's FaceGen export (`CreationKit.exe -ExportFaceGenData:ArgoniaNWPlaces.esp`, started in the desktop session
   with that exact command line) on a faces-only copy of the places plugin (`ArgoniaPlacesBuild faces`: the same name
   and form ids, the people's face fields and the head parts, texture sets, colours, race and classes they use, with
   Skyrim.esm alone as master). The full plugin needs ArgoniaNewWorld.esm, whose references overflow the kit's handle
   table and stall it while loading. The laid plugin is set aside for the run and put back after. The kit bakes every
   person of the plugin, in about 15 minutes for 169, but never a person flagged as a character-creation preset, so our
   people never carry that flag. The kit's .tga tints become .dds files laid out like Skyrim's own: 512 by 512,
   uncompressed 32-bit RGBA, no mipmaps. Only the listed people's pairs are taken; each is recorded as it is taken, so
   a stopped run goes on from there. `--one` limits what comes back to the first listed person.
5. **The check and the store.** `python -m tools.places.faces check` fails, by person and file, on a made face whose
   files are not the ones recorded (`altered`, `lost`), a face file with no record (`unrecorded`), a person whose
   record or look moved though nobody edited them (`moved`: put back what moved it), and a face still to make
   (`not_built`, `not_baked`). `store` puts every made file into the private bucket under its digest and `restore` puts
   a lost or altered one back, byte for byte. `infra/gpu-box/places_deploy.sh` runs build, check and store before it
   sends anything, then sends `argonia-faces` to `ours\derived-NewWorld\argonia-faces`, which `stack.ps1` lays over
   every mod. The people's own findings (`no_face`, `same_look`, `outside_race`, `twin`, `near_face`, `levelled`,
   `row_mismatch`) are the place's check `faces`. The made files are derived files (decision 0014): never committed.
6. **The look in game** is the owner's to judge; a face he rejects is changed in its `look` row and made
   again, never fixed by hand; one to be made again from the same row (a new horn mesh) is ordered by
   `python -m tools.places.faces edit <person id> --why "<reason>"`.

## 6. The owner's calls (with recommendations)

1. **A pool of faces or a face for everyone.** Settled: each person has their own look and baked face (section 3).
2. **Adopt a set of Argonian shape and look mods so that the tribes differ in shape as well as colour.** Earlier this
   document said our stack could only vary colour, markings and weight; that was wrong, because the first search was
   thin. The part pool in section 4.2 delivers horns, fins, crests, frills, feathers, whiskers, spines, snout shape,
   eye colours and scale looks. Recommended set: Better Argonian Horns, Argonian Crests, Kabu's Argonian Fins, Argonian
   Face Horns, Argonian Creation Extended, Hana's Basic Beards (Argonian), Aquatic Elegance and Dread Tentacles for
   shape; BeastHHBB for feathers and brows; Flawn's Vanilla Argonians Redux for the skin; Kala's Eyes (beast edition)
   and An Argonian Eye Fix for eyes; Children of the Hist's feathers and scale textures as a second source. We would
   adopt each as a player-downloaded dependency and never redistribute it, so the permission to check is "may this be
   a dependency of another mod's load order", which is the usual Nexus default; only the panel on each page can tell
   it, and reading all of them is yours to do on each link in section 4.2. The three whose description words already
   grant what we need are Argonian Crests, Hana's Basic Beards and Flawn's Vanilla Argonians Redux. Do not adopt
   Argonian Retexture SE (126279): its uploader had no permission.
3. **Sarpa, Kothringi and Lilmothiit.** Kothringi (Nedic Legends, 127831, with the High Poly Head patch 154699) and
   Lilmothiit (The Lilmothiit, 40049) are usable as they stand, once you have read their permission panels; place
   Kothringi as a handful of survivors and Lilmothiit as hidden nomads. Sarpa (SC - Sarpa Race, 101723) needs the
   author's word, and only you can ask. Your call, with the exact question to send the author, ShinglesCat, on the
   mod's Nexus page: "May a mod that needs your Sarpa Race installed by the player (we never include or upload any of
   your files) place Sarpa people in the world, with our own NPC records pointing at your race and your hair and body
   parts?" Until he answers, Sarpa people are not placed as Sarpa. If you would rather keep these three out, nothing
   else in the plan changes.
