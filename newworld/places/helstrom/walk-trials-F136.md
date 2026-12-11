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
