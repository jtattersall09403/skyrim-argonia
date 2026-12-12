# Trials of helstrom F136

The inventory and barter preview shows nothing for the Argonian Light Armor (Black Marsh North.esp 037DF0). The Argonian Sword (03E3F9) shows only as a tiny dark speck.

The armour is cured by 9b35049b2. Its record had no world model. The places plugin now gives the world file's copy (020F1D) the maker's ground mesh, son6of6tredis\armor\argonian\armor_go.nif, in MOD2 and MOD4, confirmed by reading the built plugin back. The guard is tools/places/stock/ground.py.

## The sword: measured from the files (2026-12-11)

The sword's record is WEAP MODL shadowscale\shadowsword.nif. The file the game loads is from shadowscale-set-reborn. The bmv and King of the Murkmire copies are near identical (19771 to 19791 bytes).

| mesh | root node | BSInvMarker (rot x, y, z; zoom) | shape bounding sphere (centre; radius) | geometry bounds |
|---|---|---|---|---|
| shadowscale/shadowsword.nif | BSFadeNode "AkaviriKatana", identity, scale 1 | none | (-3.92, 21.81, -0.03); 38.82 | x -2.4..9.3, y -17.0..60.6, z -2.0..2.1 |
| weapons/iron/longsword.nif (vanilla) | BSFadeNode, identity, scale 1 | 4712, 6283, 0; 1.2 | (0, 26.7, -0.02); 37.45 | |
| shadowscale/shadowdagger.nif (same maker, previews right) | BSFadeNode, identity | 4712, 0, 0; 1.0 | (-3.04, 6.96, 0.03); 18.25 | |
| weapons/steel/steelsword.nif (USSEP copy), steeldagger, steelwaraxe (vanilla BSA) | | none | | |

The sword's single shape is a BSTriShape named "BSX", rotated 180 degrees about Y. Its collision is three bhkBoxShapes.

Ruled out:
- A missing file: it resolves on the NewWorld card, and the sword draws full size in the world (16873 to 16875).
- A root transform or scale: the root is identity, scale 1.
- A stray or huge bound: the sphere is the same size as the iron sword's and sits on the blade.

Not proven: the missing BSInvMarker. With no marker, the blade along +Y would face the camera point-on, which matches a speck. But the vanilla steel weapons also have no marker, and nobody reports them previewing wrong. The deciding trial is still owed: in game, preview a Steel Sword (Skyrim.esm 013989) beside the Argonian Sword. If the steel sword shows normally, the marker is not the cause. Then look at the shape's 180 degree rotation and the "BSX" shape name (the game may read a node named BSX as something other than geometry).

## Fix path if the marker is the cause

A record cannot set an item's inventory framing, so the cure is a mesh copy with a marker. Nothing ships one yet. It would take:
1. A derived mesh, made on every update from the held file the way tools/newart/still.py makes meshes/argonia/still/. Add a BSInvMarker named INV to the root's extra data, with the dagger's values (4712, 0, 0; zoom 1.0). Nothing would be committed: the mesh would be made from the player's own files, staged into the pack, and listed in still_models.json so the pack's cut keeps it.
2. A WEAP override in the places plugin, written like GroundModels.cs, pointing MODL at the copy. A new table, or an extra column in newworld/sources/own/ground_models.json.
3. The guard tools/places/stock/ground.py would then also fail a WEAP that has no marker. Do this only once the steel sword trial shows the marker is the cause: 18 used items have no marker today, vanilla ones among them.

If the cure cannot be built: Meshu-Ka sells and displays the Shadowscale Dagger (King of the Murkmire 10C483, the same maker's mesh, which has a marker) in the sword's place.

## The sword's record bounds (2026-12-11, after the walker's trial)

The walker's trial (stills 17581 to 17584): the Iron Sword, Steel Sword and Saxhleel Sabre each frame centred and about a third of the screen high. The Argonian Sword is a speck. The Steel Sword has no marker, so a missing marker is ruled out.

Object bounds (OBND) of the load order's winning record, beside the mesh's real extent:

| record | winner | OBND | mesh extent |
|---|---|---|---|
| ArgonianSword 03E3F9 | Black Marsh North.esp (its world copy 020F2B as copied) | all zero | x -2.4..9.3, y -17.0..60.6, z -2.0..2.1 |
| IronSword 012EB7 | USSEP | (-6,-11,-1)..(6,63,1) | |
| SteelSword 013989 | Skyrim.esm | (-48,-11,-1)..(8,70,1) | x -8.3..8.3, y -11.8..70.9 |
| SaxhleelSword 098EC5 | King of the Murkmire.esp | (-9,-9,-1)..(2,72,1) | |

The record's model path, shadowscale\shadowsword.nif, is the file measured above, and no plugin overrides 03E3F9.

Zero bounds are the sword's one difference from the three that frame well. But Bethesda ships zero bounds on items that do preview (ClothesMonkRobesColorBrown 10CFEF and FortifyHealth05 0FF9FC, read raw from Skyrim.esm), so zero bounds alone are not proven to be the cause. 33 of the 220 items we use have zero bounds; most are vanilla or DLC records, and no guard was added for them.

Trial cure in the game files (this commit): the places plugin's override of the sword's world copy gives it bounds from the mesh's extent, (-3,-17,-3)..(10,61,3), through newworld/sources/own/ground_models.json and GroundModels.cs.

Trial owed after the next update: preview the Argonian Sword in the inventory. If it frames well, bounds are the cause: then give every weapon we use with zero bounds the same override, and make tools/places/stock/ground.py fail a weapon whose bounds are zero. If it is still a speck, the next suspects are in the mesh: the shape's 180 degree turn about Y, and the shape named "BSX".
| 1 | 2026-12-11 23:19 | live | barter menu at Meshu-Ka, then player inventory, each item held selected 3 s | Argonian Sword (Meshu-Ka's barter 714 value; player's 0C03E3F9) against Steel Sword 00013989 | tgm on, tdetect on, no sneaking | the cure draws the Argonian Sword full size, centred and lit like the Steel Sword | still a small dark speck high right of centre in both menus (barter 17719, 17721 after 3 s; inventory 17740); Steel Sword full size centred and lit (17744); Argonian Light Armor now drawn full in barter (17717) | 17721 |

## Result of the bounds trial (walk 5, 2026-12-11)

The bounds override did not cure the sword: it stayed a speck after the update (trial 1 above, still 17721). The override is taken out of the game files again (commit of the revert), and F136 stays open (a plainly broken look: an item a player buys shows as a speck). Ruled out: the missing inventory marker, the record's object bounds. Next suspects: the shape's 180 degree turn about Y and its name "BSX". The Light Armor's picture shows (17717).

## The sword's mesh against two that frame well (2026-12-11, after walk 5's trial)

Walk 5 (still 17721, after the bounds cure) showed the sword still a speck in barter and in the inventory, so the
bounds are not the cause. The barter list sells the world copy (ArgoniaNewWorld.esm 020F2B, given bounds); the sword
in the player's inventory and on Meshu-Ka's table is the maker's record (0C03E3F9, Black Marsh North.esp at load
index 12, bounds zero). Both are specks.

Block trees read from the files the game loads (shadowsword from shadowscale-set-reborn; the others from the game's
archives and King of the Murkmire), drawn shapes only:

| | Argonian Sword (shadowsword.nif) | Steel Sword (steelsword.nif) | Iron Sword (longsword.nif) | Saxhleel Sword (argosword2.nif) | Shadowscale Dagger |
|---|---|---|---|---|---|
| root | BSFadeNode, identity, scale 1, flags 0xE | BSFadeNode, identity, 0xE | BSFadeNode, identity, 0x8000E | BSFadeNode | BSFadeNode, identity, 0x8000E |
| root extra data | BSX 194, Prn WeaponSword | BSX 194, Prn WeaponSword | INV, BSX 194, Prn | INV, BSX, Prn | INV, BSX 194, Prn WeaponDagger |
| BSInvMarker (rot x, y, z; zoom) | none | none | 4712, 6283, 0; 1.2 | 4712, 0, 0; 1.0 | 4712, 0, 0; 1.0 |
| drawn shapes and their rotation diagonal (xx, zz) | "BSX" (-1, -1) | "Scb" (1, 1), "SteelSword:0" (1, 1) | "IronLongSword01:0" (1, 1) | "Argoniansword" (1, 1) | "INV" (1, 1) |
| shape scale; translation | 1; 0 | 1; (-0.02, 29.2, 0) | 1; (0, -1, 0) | | 1; 0 |
| shape bounding sphere (centre; radius) | (-3.92, 21.81, -0.03); 38.8 | (0, 0, 0); 41.0 | (0, 26.7, 0); 37.5 | | (-3.04, 6.96, 0.03); 18.3 |
| vertex format | 0x1B00000650407 | 0x3B00007650408 | | | 0x1B00000650407 |
| skin, partition | none | none | none | none | none |
| collision | 3 boxes in transforms, sizes like the iron sword's | convex hull | 3 boxes in transforms | | 1 box |

Ruled out by these numbers: root type, flags and transform; a tiny scale or far translation; a stale or huge
bounding sphere (it covers the blade's real extent, y -17.0 to 60.6, exactly); skin; vertex format (the dagger has the
same and frames well); collision sizes. BSXFlags is extra data on the root as in every sword; the shape named "BSX" is
the maker's habit (his dagger's shape is named "INV" and frames well).

What is left, and what only this mesh has among the 37 weapons and 63 armours we use: no inventory marker together
with every drawn shape turned half round about its long axis. The steel weapons frame without a marker but are not
turned; the turned shapes elsewhere (King of the Murkmire's iron knife) carry a marker. A menu that frames an
unmarked model by its default turn sees this one from its back and edge, unlit: small and dark. Only this mesh has
that pairing, so no other item we use is a speck by this measure.

Cure (this commit): a marked copy. `newworld/sources/own/still_models.json` "inv" lists shadowscale/shadowsword.nif
with Bethesda's iron sword's marker (4712, 6283, 0; 1.2); `python -m tools.newart.still build` writes the player's own
file with a BSInvMarker named INV added to its root, every other byte kept, at its own path in the derived
argonia-still folder, which places_deploy sends and the stack lays over the mod. It is never committed, and the mod's
installed file is untouched. The copy changes the sword everywhere: the maker's record, the world copy, the table.
The guard: `tools/places/stock/ground.py` `inv_defect`, run by the stock check, fails a weapon or armour we use with
that pairing unless "inv" marks it (tools/tests/test_stock_inv_marker.py, synthetic meshes).

Trial owed at the next walk: at Meshu-Ka's barter and in the inventory, select the Argonian Sword and hold 3 s beside
the Steel Sword. Cured: drawn full size, centred and lit. If still a speck, the marker is not the cause either; the
next step is a copy with the shape's half turn baked into its vertices (the dagger's layout exactly).
| 2 | 2026-12-12 01:14 | live | barter menu at Meshu-Ka (Argonian Sword clicked, held 3 s) and player inventory (0C03E3F9 beside Steel Sword 00013989) | Argonian Sword 020F2B barter, 0C03E3F9 inventory | tgm on, tdetect off, no sneaking | full size, centred, lit like the Steel Sword | drawn full size, centred, lit in barter (17841, 17853 after 3 s) and inventory (17798) as the Steel Sword (17800, 17831); Argonian Light Armor drawn full (17849) | 17853 |
