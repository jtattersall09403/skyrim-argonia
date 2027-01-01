# How a kit is built: the order of work

For every place built custom from kits. The kits lane (Opus 5.6) owns this page. The budget and the methods for cost are
in [skyrim-asset-methods](skyrim-asset-methods.md); how a finished kit enters our world is in
[kit-built-places](kit-built-places.md). The kit repository's `docs/light-kit.md` says the same to its authors.

**No kit is made for one place alone.** Whether a place uses a kit, extends one or needs a new one, and what each part's general
case is, are settled first, by the skill `place-kit-session`, "Use, extend or make new".

## The order

1. **The whole place, coarse.** Every building, street, wall, stair, quay and door at its true size, with the shared
   sheets already on it, walked and measured. Under two hours.
2. **The list.** What the coarse place says it needs: each material, each shared part, how many times it is used and how
   near a walker comes to it.
3. **Rounds, all three levels at once.** Each round takes the worst things in the street views, mends each at the level
   that owns it (material, part, or building and street), remakes only that and looks again from the same stands. Cost is
   measured in every round. The place is done when every subject scores 90 in 100.
4. **The insides** start when the coarse place has been walked and its outer shapes and doors are fixed. They run beside
   the rounds, with the same materials and parts.
5. **Furnishing and dressing** follow by code from authored lists, once rooms and streets give their free floor and wall.

## The three levels stay, as owners and not as gates

| Level | What it owns | A fault belongs here when |
|---|---|---|
| 1. Material | the sheet, its working, its age, how light falls on it | the same wood, stone or metal looks wrong wherever it is used |
| 2. Part | a roof bay, a window, a crane, a stair, a joint | one kind of thing looks wrong on every building that has it |
| 3. Building and street | outline, storeys, doors, spacing, views, routes | it looks wrong only here |

A fault goes to the lowest level that would cure it everywhere. That rule is Gideon's and it stays. What changes is that
no level waits for another to reach 90. Thorn was tried both ways, and Tsonac the new way (times from their commits):

| | Material first (Thorn, 21 December) | Whole place first (Thorn and Tsonac, 23 December) |
|---|---|---|
| Work seen in the commits | 4 hours 24 minutes, 15 commits | Thorn 1 hour 53 minutes from its first whole city to hand-over; Tsonac 1 hour 44 from opening its branch |
| What stood at the end | trial walls, a vault, a quay and shop fittings; no city | Thorn: 72 buildings, 132 doors all reached on foot. Tsonac: 30 doors, whole |
| Wrong plans | the compact district was retired after its parts were made | Tsonac's first plan could not give its views; set aside after 21 minutes, laid out again in 17 |
| What it lacks | | finish. Its parts, the cranes above all, were plain beside Gideon's |

The last line matters as much as the first three. A coarse city finds the plan's faults for almost nothing, and it is
not a finished city. The rounds are where the quality comes from, and a place is not called done because it stands whole.

## Step 1: the whole place, coarse

- Read the place's programme (who lives and works there, what the stories need). Draw the outline first: the place in
  black against the sky from its three main ways in, beside every other kit-built place at one scale. A stranger must
  tell them apart. If not, the plan changes now.
- One mesh a building, by the light kit, with storeys, roof, openings and doors true. No bench work and no carving yet.
- Paint from the shared recipes with this place's own settings from the first export. No surface is one plain colour even
  here, so every later judgement is of a real material.
- Walk it: every door reached from every way in, on the collision.
- Measure triangles, draws and textures. A coarse place uses at most half the budget, so that the rounds have room.

## Step 2: the list

Made by code from the export. For each material, the square metres a walker sees and from how near. For each kind of part,
the count, the nearest eye and its share of the street views. Sorted by that share, and worked from the top: a thing seen
from 20 metres never gets the work of a thing passed at arm's length.

Three questions for each row before anything is made. Does the core already have a method or a recipe for it? Is there a
held piece that looks right? Is it what gives this place its character? Methods are shared between kits. Shapes are not.

## Step 3: the pass

1. Draw the twelve stands: streets, ways in, water side, main square, the high view. Always the same eyes.
2. One reader sitting with no brief, a subagent the kit's own session starts, says what looks wrong first. The whole scene is judged, never a part alone. A
   picture of a part on a bench helps its maker and is never evidence.
3. Mend what the 90 per cent bar, which is for building, furnishing and dressing alone, cures ([place-system](../../.claude/skills/place-system/SKILL.md), The 90 per cent
   bar), at the level those faults share, and remake only what they touch. The rest is listed "left at 90".
4. Draw the same stands once and look for what got worse. Measure the cost again. A pass that breaks the budget is not
   finished.
5. Commit, and put the pictures in the gallery.

A cure that does not take means the method is wrong and not the setting. Change the method.

## Speed

The owner's codex agent made 163 commits on the kit over 45 hours, with a middle gap of 3 minutes: small changes, each
looked at once and committed. That way of working stays. The four city sessions have a middle gap of 13 to 18 minutes.
A round can be short only while each step in it is short:

| Step | Gideon's way, measured | The light way, measured |
|---|---|---|
| Paint the sheets | inside the 73 minute build | 20 seconds (Tsonac outside), 232 seconds (Tsonac inside), and only when a sheet changes |
| Model and export the city | build 73, pack 3.5, transfer 29 minutes | 30 seconds (Tsonac outside) |
| Rooms | 29 minutes | 186 seconds (all of Tsonac's) |

- No bake. Shade is cast from the real triangles into the corners' colours, and relief comes from the sheet's own height.
- A step over about 3 minutes gets a key, so that only what changed is remade; or it is cut up, or dropped.
- Nothing runs over the whole place in order to look at one street.
- Pictures come from a ray caster over the exported triangles. A path tracer took over ten minutes for four pictures on
  a busy machine.

## Cost is part of the round

- The light kit starts inside the budget: Tsonac outside has 279,948 triangles, 581 draws and 59 MB of textures in its
  heaviest square. It stays there because each round measures it. The spare budget goes to detail where a walker is near.
- Gideon was modelled first and is cut afterwards, once, by code: hidden faces taken away, each part cut to the nearest
  eye that can reach it, blocks joined by material ([skyrim-asset-methods](skyrim-asset-methods.md), 2.8 and section 4).
  The same code is to run on any kit.

## What is shared and what never is

Shared, in the kit repository's `kits/core`: mesh, export, shade, sheet recipes, joinery, metal and rope methods, crane and
hoist methods, weathering, checks. Never shared: a place's outline, its own stock (columns, roofs, bands, carving), its
colours and its marks. The kit repository's register (`tools/register.py check <kit>`) refuses a borrowed shape. A method
another kit will need goes into the core the same day.

## Who does what

One Opus 5.6 agent owns a place's outside and one its inside, and they share one list of materials. Once step 1 is
walked, the outside gives the inside each building's outer shape, storeys, openings and door ids, and tells it before
changing any of them. The kits lane owns the core, the budget and the intake.
