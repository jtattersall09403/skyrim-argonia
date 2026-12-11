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
