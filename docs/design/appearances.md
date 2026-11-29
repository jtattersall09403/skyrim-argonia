# People's looks: the plan (owner #108, C2)

The owner asked for people's appearances to be made from a configuration, not by hand one by one: bodies and faces
that always match, Argonian looks that differ by tribe and region with variation person to person, built as a
hierarchy, and remembering that not everyone who lives in a region comes from it. This is the plan, with its first
building block built (the profiles and the resolver, writing nothing into any place yet).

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
- **The person** takes one look template of the pool for their race, culture and sex, chosen by a stable hash of
  their id; no two people of one household share a template, and no two people of one place while the pool has a
  free one (`tools/places/looks.py`).

Worked example: a Naga woman living in Helstrom resolves to the pool `ArgonianRace/naga/female`; the Naga profile gives
her the heaviest build (weight 80 to 100), the darkest palette and a horned head; Helstrom's Root-Folk profile is
never read for her.

## 3. Pool of look templates, or a baked face for everyone

The numbers: 258 places hold 2,129 people; the six drafted places hold 165 (Helstrom 110 Root-Folk, Jal-Veesa 32
Sedge-Wardens). With 18 cultures and two sexes, an average culture-and-sex has about 60 people across the province.

- **The pool (recommended).** Eight look templates per race, culture and sex: 18 x 2 x 8 = 288 Argonian templates,
  plus about 4 per sex for each other race living in the province (about 60): some 350 hidden records, each baked
  once. Each template is resolved from the config by its own seed (`template_look`), so the variety is the
  config's, and every person on it takes it whole by Use Traits, weight included. A household and a small place
  never repeat a face; a city like Helstrom shows each face of a culture about seven times across 110 people, about
  as often as Skyrim's townsfolk templates repeat. Weight therefore varies by template: the eight templates of a pool
  are spread across its weight range.
- **A face for everyone (the other honest option).** The Creation Kit exports any number of faces in one batch, so
  baking all 2,129 people is one longer run (about an hour), roughly six times the files (on the player's machine,
  decision 0014), and every person's record change then needs a re-bake. It gives no repeats at all. It is the
  better look but the larger and more fragile build; the pool can be grown into it later by raising the pool size,
  with no change to the config.
- **Story people and leaders** are unique: authored by hand (a row of their own in the people source naming its
  look choices), resolved by the same rules, baked in the same batch.

## 4. What the cultures look like at ten metres, and what we hold for it

From the culture records (newworld/story/data/db/culture.jsonl) and the lore (story/lore). Each line is in the
profiles file as a culture's `why`. What delivers each: vanilla Argonian head parts (horned, ridged, frilled and plain
heads), the vanilla Argonian tint layers (skin tone, stripes, neck, brow markings) and the weight.

| Culture or people | Told apart at ten metres by | Delivered by |
|---|---|---|
| Root-Folk of Helstrom | deep green, horned crowns | palette moss/leaf, horned heads |
| Sedge-Wardens (Jal-Veesa) | pale jade, frills, slight | palette jade, frilled heads, light weight |
| Shadowfen border (Stormhold) | grey-brown, plain, heavier | palette slate/mud, heavy weight |
| Warden Marches | red-brown, brow marks | palette rust, brow markings |
| Archon harbour folk | amber, fins | palette amber, frilled heads |
| Naka-Desh | blue-black, striped | palette ink, stripes |
| Agaceph | small, slight, pale yellow-green | palette lime, lightest weight |
| Hutan-Tzel | dark plum, neck marks | palette plum, neck markings |
| Blackrose islanders | olive, many not Argonian | palette olive; other races' profiles |
| Chime-Keepers | oxblood red, ridged | palette oxblood, ridged heads |
| Gideon frontier Lukiul | muted sage, plain, unmarked | palette sage, plain heads |
| Spray-Folk of Seafalls | pearl grey, frilled | palette pearl, frilled heads |
| Three Waters Tribe | purple-brown, striped | palette plum, stripes |
| Lilmoth coast | reddish | palette rose |
| Clay-Mound People | rust orange, heavy | palette rust, heavy weight |
| Stone-Sleepers of Tsonac | blue-grey, horned | palette sky, horned heads |
| Mine-Burners of the Banujha | soot steel-blue, brow marks | palette steel, brow markings |
| Soulrest and the Topal coast | umber, plain | palette bark/mud |
| Naga (a people) | the biggest and darkest | heaviest weight, palette ink, horned heads |
| Paatru (a people) | pale, wet, frilled | palette lime/pearl, frilled heads |
| Sarpa (winged) | wings | **no asset**: not placed as people until one exists |
| Kothringi (silver-skinned men) | silver skin | **no asset**: the lore has them nearly gone after the Knahaten Flu; none placed |
| Lilmothiit (fox-folk) | fox shape | **no asset**: none placed; named in lore and books only |

What the stack holds: vanilla Argonian heads and tints, and the Argonian people of King of the Murkmire and Black
Marsh (BM&V) as templates; no mod of ours adds Argonian head parts. Colour, markings and weight tell the cultures
apart; shape (Naga snouts, fins and big horns) would need a mod. The Nexus search (search results only; the mod
pages refused automated reads, so permissions must be read by hand on each page): Argonian Face Horns
(nexusmods.com/skyrimspecialedition/mods/115265), Kabu's Argonian Fins (/65428), Horns Aplenty (/41022), Sassy's
Assorted Argonian Adjustments (/99143), Argonian Retexture SE (/126279, textures only), Children of the Hist (an
Argonian NPC overhaul, off Nexus). No Naga, Sarpa, Paatru, Hapsleet or Agaceph race mod was found; Kothringi and
Lilmothiit player races exist as playable-race mods of unconfirmed permission. New head parts on our people need the
bake either way.

## 5. Building it (cost and order)

1. **Built now**: the profiles file and the resolver with its tests on the six places' people
   (`tools/places/looks.py`, `tools/tests/test_looks.py`). Writes nothing.
2. **The look-template builder** (Build/People.cs and a `looks` stage): one hidden NPC record per template from
   its look (a vanilla Argonian or other-race base, the named head set mapped to head-part form ids, the palette to
   the skin-tone tint colour, markings to tint layers, the weight); each person's base gets Use Traits on their
   template. One to two days.
3. **The bake**: runs with the final load order loaded and our plugin the active file, after the records are final
   (decision 0018 allows the Creation Kit for FaceGen). In the Creation Kit, select the actors from the Actors
   tree (the bake key does not act on search results); headless, use the Creation Kit's `-ExportFaceGenData`
   switch. Both halves of a pair (the head mesh and the tint texture) always come from one bake. Traits-templated
   people, races without a FaceGen head and chargen presets are not baked: their template root is. An hour of the
   play machine.
4. **The check** before the owner sees anyone is `facegen_check` (`tools/places/looks.py`), over every person and
   the baked files, one finding per person per class: `bake_absent` (neither file), `mesh_absent`, `tint_absent`,
   `split_bake` (the two files from different bakes), `stale_bake` (a file older than the record's last change, or
   the face baked differs from the record's head parts, morphs, face parts, tints, head texture or texture
   lighting), `inert` (a file present for a person who is not baked) and `orphan` (a file that matches no person).
   The folder is the plugin that defines the record, never the one that wins the conflict; the file is `00` and
   the six hex digits of the local id, `.nif` for the head and `.dds` for the tint. Then one capture of each look
   template beside its body, read by a reader agent for a head that does not match its neck or body. A failing
   template is re-baked, never hand-fixed. After a re-bake the owner's look in game is the proof; a file check is
   not.
5. **The studio** shows a person's look as their template's capture and its words ("Sedge-Warden, female, frilled,
   jade, slight") in the People panel; a person's look can be changed there by naming another template of their pool
   or, for a story person, by editing their own look row.

## 6. The owner's calls (with recommendations)

1. A pool of eight faces per culture and sex, or a baked face for everyone. Recommended: the pool now, grown later.
2. Adopt one Argonian shape mod (horns and fins) so that Naga and the horned cultures differ in shape, not only in
   colour, once its permissions are read. Recommended: yes, Argonian Face Horns with Kabu's Argonian Fins, if both
   allow use in a dependency's load order.
3. Sarpa, Kothringi and Lilmothiit stay unplaced as people while we hold no asset for them. Recommended: yes.
