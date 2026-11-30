# How Skyrim's weapons are held: the measures our weapons are made to

Measured on 30 November 2026 from the real triangles of each model, cut by a plane every centimetre along its long
axis (the raw table and the scripts: `~/.argonia/scratch/art/measure/weapons.json`; the reader is
`tools/places/assets/nifglb.py` through `tools/newart/held.py`). Every made weapon is checked against this page before
it is shown to the owner ([nw-art](../../phases/nw-art.md), A7 and A8).

## The measures

| Model | Length | Grip (along the axis) | Grip across | Where the hand is (the origin) |
|---|---|---|---|---|
| Iron sword (vanilla) | 1.07 m | 9 cm | 2.65 cm, round | at the guard's base, the grip just below |
| Steel sword (vanilla) | 1.18 m | 13 cm | 3.3 cm | 2.5 cm off the grip's middle |
| Iron dagger (vanilla) | 0.41 m | 12 cm | about 3.0 cm | 5 to 6 cm below the guard |
| Steel greatsword (vanilla) | 1.63 m | 28 cm, two hands | 3.7 cm | in the grip, 6 cm below the guard |
| Iron battleaxe (vanilla) | 1.38 m | the haft, about 1.05 m | 4.9 cm | on the haft, 0.56 m above the butt |
| Warhammer (vanilla) | 1.41 m | the haft | 4.0 cm | on the haft, 0.59 m above the butt |
| Iron halberd (Animated Armoury; the glaive's donor) | 2.26 m | the shaft, 1.44 m | 4.5 cm | on the shaft, 0.43 m above the butt |
| Iron pike (Animated Armoury) | 2.35 m | the same shaft | 4.5 cm | as the halberd |
| Iron rapier (Animated Armoury) | 1.19 m | a 15 cm hilt | a flat knuckle-bow, about 2 cm thick and 8 cm wide | 7 cm below the cup |
| Iron claws (Animated Armoury) | 0.36 m, along X | a 16.7 cm hoop at the hand | | on the hoop |

**The hand.** Every one-handed grip is under 4 cm across and every two-handed haft between 4.0 and 4.9 cm. A pole wider
than about 5 cm does not sit in Skyrim's hand.

**How the engine holds a weapon.** The model's root node is a `BSFadeNode` named for the weapon; the hand grips the
model's origin, with the blade or head running along +Y (the claw alone runs along X). No node is named for the hand.
Each model carries a `BSX` flag (194; the claw 3) and a `Prn` string naming where the sheathed weapon hangs:
`WeaponSword` (swords and the rapier), `WeaponDagger` (daggers and the claw), `WeaponBack` (greatswords, battleaxes,
warhammers, the halberd and the pike), `WeaponAxe` (war axes). Collision is a `bhkCollisionObject` with a rigid body
of boxes (the halberd a capsule and a box). The claw is skinned under a `ClwRoot` node and carries the behaviour graph
`Weapons\NewArmoury\Fists\FistProject.hkx`, so a made claw is re-modelled on the held claw's skeleton, never a loose
mesh; a made rapier keeps the held rapier's cup-and-bow hilt shape, since the rapier pack's animations hold that.

## Made to the measures

- **The glaive** (the Stone-Sleepers' signature weapon). Its pole was 5.8 to 6.4 cm across, a third wider than the
  donor's and twice a sword's grip: that is the "too chunky" the owner saw. It is made again with the pole at 4.5 cm,
  the grip band about 5.5 cm and the butt cap to match, at the donor's 2.26 m with the grip at the origin.
- **The claw and the rapier** are made by changing Animated Armoury's own models (their skeleton, hilt and graph kept),
  to the measures above.
- Each made weapon's stand-in, and how to switch back to it: [`newworld/sources/art/weapon-stand-ins.json`](../../../newworld/sources/art/weapon-stand-ins.json).
