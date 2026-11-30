# The assets audit's 87 unsettled paths, 2026-11-30

`python -m tools.newworld.assets_audit` on the rebuilt world file (#108, #111) reported 9 meshes, 73 textures and
5 sounds that the NewWorld profile does not hold and the allow-list does not cover. Below is each path's cause and
how it was settled.

**How each cause was found.**
- Each path was looked up by file name in all 422 staged records (`~/.argonia/stack/staged/*.files.json`).
- The archives of the mods concerned were listed (`~/.argonia/mods`).
- Every mesh that names one of the paths was read shape by shape with nifdump, to see whether a drawn shape's
  texture slot (0 diffuse, 1 normal) really uses the path. Strings elsewhere in a mesh are not slots.
- Each item was traced back to its source key through the world file's links (WEAP or ARMO to ARMA, STAT and TXST)
  and `smithing/copies.json`.
- None of the paths was cut by the pack: none is on any row's staged record at the path named.

**The engine draws without a missing secondary map.** This was measured on Skyrim.esm. Of the 1,677 texture-set
slots it names, 6 normal maps and 3 detail maps are not in the game. Examples: WolfBlack names
`actors\wolf\wolftest2_n.dds`, and the werewolf head sets name `malehead_msn.dds`. Those wolves and werewolves
draw in the shipped game.

## Settled by dropping the item

Each of these items was removed from the gear rows (`newworld/sources/stock/item_material.json`). After that,
`recipes.json`, `items.json` and the database's item, recipe and item_material tables were generated again. No
place's stock and no person names any of them (checked by grep).

| Item (source key) | Missing | Cause |
|---|---|---|
| Prvti_MoonstoneArmory.esp 000809 to 000811: the 9 PI_Moonstone weapons (glaive, halberd, hammer, hatchet, long mace, shortspear, short sword, spear, staff) | `meshes\aries\moonstoneweapons\warhammer.nif` and every diffuse and normal under `textures\aries\moonstoneweapons\` | A dependency we do not hold. The mod ships meshes only and uses the textures of Dunmeri Moonstone Weaponry by PrincessAries (nexusmods.com/skyrimspecialedition/mods/179193). |
| Black Marsh North.esp 03E3E0, BMArgBodyMetal1 | `meshes\armor\jzbai_lamellar\` (4 meshes) | A dependency BM&V does not ship: JZBai's Generic Lamellar Armor SE (nexusmods.com/skyrimspecialedition/mods/68393). |
| WarSickles of the East.esp 000B6A, UWU_EbonyWarSickle_WSL | `textures\creationclub\bgssse066\...\ebonystaff*.dds` (diffuse) | Creation Club content we do not own: bgssse066 is not in Data. |
| Obsidian Weapons Update 4.esp 002310, ObsidianWarAxe_holz | `obsidianwaraxe.dds`, the diffuse of its first-person texture set | Shipped by nobody: Obsidian Weapons ships seven diffuses and no war axe. |

## Settled by an alias (`mods/texture-aliases.json`, laid when the stack is staged)

Each of these items is broken in the same way in the mod as its author ships it. So each alias must reach the play
machine; it is pushed with the stack at deploy. The meshes are aliased rather than repaired in the copied ARMA
records: the alias step already lays meshes (the giant snake), and the copied item has no repair step.

| Wanted path | Laid from | Used by |
|---|---|---|
| `meshes\here there be monsters - curse of cipactli\armor\{f,m}\greekhoplonwhiteblue*.nif`, `corinthianhelmetwhitebluecrested_khajit.nif`, `jatticgalea_1.nif` | the same mod's `armor\legion light\` and `armor\legion heavy\` | the legion light shield and helmet, the legion heavy helmet 2 (Curse of Cipactli) |
| `textures\obsidian weapons textures\obsidian weapons\obsidian{battleaxe,bow,greatsword,sword2,warhammer}.dds` | Obsidian Weapons' `textures\obsidian weapons\` | Obsidian Weapons Update's first-person texture sets |
| `...\obsidiandagger.dds` | Obsidian Weapons' `obsidiandagger2.dds` (its one dagger texture) | the first-person obsidian dagger |
| `textures\architecture\shivering_buildings\texture\interior\indoorstonewall{,_n}.dds` | BM&V `textures\interior\indoorstonewall{,_n}.dds` | King of the Murkmire's Shivering house interior (MurkmireHouse07OrangeInt02, 1 placed) |
| `textures\commoncothes\femaleunderwear{,_n}.dds` | BM&V `textures\actors\draugr\femaleunderwear{,_n}.dds` (a stand-in) | King of the Murkmire's An-Wamasu robe, worn by the two levy wardens of outpost-m6-m66. The folder name is a typo no mod ships, and Skyrim's own underwear texture is in a BSA, which the alias step cannot lay from. |
| `textures\_resourcepack\landscape\trees\cypressbark01{,_n}.dds` | BM&V `textures\landscape\trees\cypressbark1{,_n}.dds` (a stand-in) | the first-person model of King of the Murkmire's Saxhleel war club 02. The game's `_ResourcePack.bsa` does not hold this file. |

## Settled on the allow-list (`newworld/sources/assets_missing_allowed.json`)

**Names no drawn shape uses.** nifdump shows that these are not in any drawn shape's slots: a shape's name, or a
leftover texture block. Nothing is drawn with them.
- `dv02hotm_chompy.dds`: the Xanmeer bust, 18 placed. It draws `architecture\xanmeer\xanmeer_chompy.dds` and its
  `_n`, which King of the Murkmire ships.
- `xanmeerdoubleblock01.dds`: the Xanmeer table. It draws `architecture\xanmeer\xanmeerdoubleblock01.dds`.
- `material.000001_sheath_dae.dds`: a shape name in the cutlass mesh.
- `armor\resplendent\...\whiteskirt_d`, `redskirt_d` and `skirt_n`: Journey to Baan Malur's reaver and Ashlander
  meshes.

**Secondary maps no mod we hold ships.** The engine draws without them, as measured above:
- **Normal maps:** `impmetal01_n` (KotM wardrobe; its diffuse is Skyrim's own), `turtle-shell-nor` (KotM turtle
  doll), `riftenrope0_n1` (JtBM hammock), `spinosaurid_body_n` (KotM swamp stalker hide), `inpouskirt_n` and
  `greek_skirt_msn` (Cipactli cuirasses), and the obsidian sets' `_n`.
- **Parallax:** `riftencanalwood01_p` (KotM walkway stairs).
- **Cubemaps:** `hideshield_e` (Buoyant Armiger), `metalic_e` (Blackjack), `tantolunden` (BMN metal body),
  `shinybright_e` (MATY743 dagger), `redoranmetal_e`, `ore_steel_e` (EEC armour).
- **Environment masks:** `head_m` (JtBM netch leather), `dragonbonescabbard_m` (Bonemold Weapons), and the obsidian
  sets' envmasks.
- **Effect gradient:** `gradhotcoals2` (the ash armoury's ash spawn smoke).

## Settled by taking the sound out

`sound\fx\skinwalker21 creatures\wolf\alit\alitgrunt{,2..5}.wav` come from King of the Murkmire's
Skinwalker21AlitGrunt, which names six files. Five of them are from Skinwalker21's creature pack; no mod we hold
ships them. Journey to Baan Malur ships only `alitgrunt6`. The far alit layer (`bed:alit-far`, a 1% one-shot in 5
regions) is removed: from `tools/newworld/sound.py`, `tools/newworld/soundscape.py`, `sound_beds.json` and the
soundscape's `regions.json`. The copy ids in `sound_beds.json` are kept, because ids are never renumbered.
