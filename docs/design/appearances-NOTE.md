# Appearances: design checkpoint for the lead (#108 C2; the full plan follows in appearances.md)

**Engine rules that make a head match its body.** (1) The game draws the face from the FaceGen head mesh and tint
file baked per NPC (`meshes/actors/character/facegendata/facegeom/<plugin>/<formid>.nif`, `.../facetint/...dds`);
the body from the race's skin (WNAM) or the NPC's own skin (WNAM on the NPC). The grey/dark face is a baked head
that no longer agrees with the record (a changed head part, tint, race or skin) or a missing one. (2) So every value
that reaches the head (race, sex, head parts, face morphs, tint layers, hair colour, texture set FTST) is fixed
before FaceGen is baked and never changed after without a re-bake. (3) Body and head colour match when the skin
tone tint layer and the body skin share one race and one complexion; never give a head of one race a skin of another.
(4) An NPC templated with "Use Traits" takes the template's race, head, body and baked face whole: no bake needed,
and nothing to mismatch.

**Hierarchy.** province > region > culture (tribe) > household > person; each level a profile of weighted choices
and ranges (race mix, head-part sets, horn/feather sets, scale tint palette, complexion, weight range); a lower level
overrides only what it names. Origin is separate from residence: a person resolves from their `culture_id` (and an
`origin_region`), never the region they live in; the household adds the family's shared look; the person seed
(hash of the person id) picks within ranges, so the same row always gives the same look.

**Worked example.** A Naga (culture `naga`, origin region the Lilmoth coast) living in Helstrom: race Argonian;
Naga profile: heavy build (weight 70-100), dark green-black complexion, crest and horn sets "naga"; Helstrom's region
profile is not used for her body (residence), only her clothing follows where she lives; her household (a Naga
family) shares one complexion band; her seed picks horn set 2, tint 0.6, weight 84.

**FaceGen batch versus templates.** Everyone generated starts as templated (Use Traits on a vanilla or KotM/BM&V
Argonian of the right culture look): zero FaceGen, cannot mismatch. Named story people and anyone whose resolved look
has no template get unique faces: one Creation Kit batch on the play machine (select all, Ctrl+F4 export), after the
records are final, checked by a read-back that every unique NPC has its two files with a later stamp than its record.

**Parts we would use.** Vanilla Argonian head parts and tints; King of the Murkmire's and Black Marsh (BM&V) NPCs as
templates and their head parts where they hold them; Nexus search for Argonian horns/feathers/scale variety still owed
in the plan (permissions noted there).

**Hardest open calls, with my leaning.**
1. Unique faces (FaceGen bake) for all named people, or templates for all but story people? Lean: templates for all
   generated people, unique faces only for story people and place leaders (cost: one CK batch per release).
2. Adopt a Nexus Argonian variety mod (new head parts) or stay with what the stack holds? Lean: stay with the stack
   for the first block; adopt one mod only if the cultures cannot be told apart without it.
3. How strongly cultures differ (Naga, Sarpa, Paatru... as visibly different builds versus mostly colour): lean on
   the lore's descriptions where they exist and colour and horn sets otherwise.
