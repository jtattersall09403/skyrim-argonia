# Nexus test B: is there "nowhere to source it" for five pieces? (searched 29 November 2026)

Rechecked 2026-11-29 (owner issue #108): the verdict "nowhere to source it" for signs, a lamp post, bells and banners
was too absolute. Nearer finds exist for lamp post, banners and signs; bells and Argonian-style signs still have none.
New finds are in the section "Recheck 2026-11-29" below; the older tables and verdicts stand beneath it, superseded
where the recheck says so. Method as before (Nexus API through tooling/nexus_search.py, descriptions only; permission
tabs are not readable, so "description words" below are all the API shows).

## Recheck 2026-11-29: signs, lamp post, bells, banners
Terms added: signpost, hanging sign, tavern sign, street lamp, lamppost, lamp post, lantern post, brazier, bell, ship
bell, temple bell, chime, gong, banner, banner resource, flag, tapestry, pennant, wall hanging, wooden sign, sign
resource, hanging lantern, oil lamp, standing torch, torch post, tiki; Modders Resources authors Jokerine, Incaendo,
Anduniel, Stroti, Tamira, Phitt. Skyrim SE and 2011 Skyrim ("LE", meshes need conversion).

| Item | Nearest finds (id, link, description's permission words) | Corrected verdict |
|---|---|---|
| Signs (hanging shop or tavern sign, signpost) | Jokerine's Misc Resources: SE 801 https://www.nexusmods.com/skyrimspecialedition/mods/801 and LE 53022 https://www.nexusmods.com/skyrim/mods/53022 (has an "Only Signs v2" file; "free to use", statics; look UNVERIFIED, made as Skyrim-style signs). Signs - A Resource Pack SE 124315 (CC-BY 4.0, credit each author; 10 signs, look UNVERIFIED). Village Signposts SE 184320 https://www.nexusmods.com/skyrimspecialedition/mods/184320 (wooden village entrance signs, Nordic; no terms in text). Mystical Illumination Glowing Signs SE 22747 (not resource). | Sourceable as wooden sign meshes: Jokerine's signs are the nearest ready-made set, to be looked at before use; lettering and pictograms still ours or blank-texture based as before. No Argonian, Dunmer or tropical sign found. Earlier "nowhere" corrected to "generic wooden signs yes, cultural signs no". |
| Lamp post or street lamp | Lamp Posts of Cyrodil SE 26700 https://www.nexusmods.com/skyrimspecialedition/mods/26700 (Cyrodiilic lamp post; "free to distribute altered/new versions of the resources" quoted from the base mod Beyond Skyrim: Bruma, so reuse needs that base mod's terms read). HD Lantern Posts LE 58921 https://www.nexusmods.com/skyrim/mods/58921 (vanilla Nordic lantern post, no terms). Brazier Solstheim BOS SE 112572 https://www.nexusmods.com/skyrimspecialedition/mods/112572 (Morrowind temple braziers, Plate and Bowl files; Dunmer style; no terms in text). Some Braziers SE 40518 (generic). Tiki Torch pack LE 24711 (credit; tropical torch). | Nearer than "nowhere": Lamp Posts of Cyrodil (a post lamp, Imperial not Argonian), Brazier Solstheim (Dunmer brazier on a stand), Tiki Torch (tropical standing flame, LE, convert). No Argonian or swamp lamp post. Verdict: Dunmer or Imperial lamp post and brazier sourceable once terms are read; Argonian lamp post nowhere. |
| Bells and chimes | Bells of Skyrim SE 10495 https://www.nexusmods.com/skyrimspecialedition/mods/10495 (alarm bells in cities, scripts, vanilla bell). KR2's Garden Ornaments - Wind Chimes SE 122963 https://www.nexusmods.com/skyrimspecialedition/mods/122963 (wind chimes for warm regions, credits Stroti's wind chimes resource; no terms in text). Tamira's Assorted Resources SE 4491 wind chimes (as piece 4). Removable Bone Chimes SE 134226 (settings only). No gong, ship bell or temple bell mesh found. | Chimes: sourceable (KR2 122963 or Tamira 4491 wind chimes, tropical). Hand or temple bell and gong: nowhere found; vanilla bell mesh only. |
| Banners and flags | Incaendo's Banner Resource SSE 17604 https://www.nexusmods.com/skyrimspecialedition/mods/17604 (59 banners; modder's resource, held) and Incaendo's Banner Resource 2 SE 94919 https://www.nexusmods.com/skyrimspecialedition/mods/94919 (modder's resource to use in mods; its page says banners were made with image tools, "AI-image generators", public domain images: AI-made art in a mod we depend on is no problem for us; what matters is its permission, which says it is a modder's resource "you can use for your mods"). Our held banners (ArgoniaPackBannerIncaendoBanner01 to 10) come from the first pack, SE 17604 file 415992, whose description says only "This modders resource contains 59 new banners with their own textures and .nif files" and nothing about how they were made. Dunmeri Great House Banners Resource LE 87257 https://www.nexusmods.com/skyrim/mods/87257 ("just give me credit and provide a link"; Dunmer house banners). House Telvanni Banners Restored SE 57443 (restored vanilla cut banner). slightly Better Bunting SE 142315 (festival flag mesh fix). | Sourceable: Incaendo 17604 (already held) for blank and varied banners, Anduniel's Dunmeri banners (LE, convert) for Dunmer; Incaendo 2 is equally usable (a modder's resource; AI-made images are not a bar), its permissions panel on the owner's reading list. Argonian emblem banners: none; emblem remains the owner's ruling. |

Findings that did not change a verdict: Tamira 4491 and Stroti packs hold no sign, lamp post or bell; Elianora LE 53192
(a texture and mesh pile with wooden signs) is reported by a commenter as not to be converted to SE; Skyking 112902 is
Nordic-pattern signs. None of the finds above is Argonian or tropical in style except the Tiki Torch pack and wind
chimes. Old per-piece verdicts below stand for lanterns, bedrolls, tableware and furniture.

Method. WebFetch on nexusmods.com returned HTTP 403 for every page, so permissions below are what the author wrote in
the mod description, read through the Nexus API with our own tooling/nexus_search.py (key in the secrets file), which
searches names and descriptions in both domains (Skyrim SE, and "LE:" = 2011 Skyrim, whose meshes need conversion
before SE). The Nexus "Permissions and credits" tab is not in the API text; where a row says "tab not readable" the
author wrote no terms in the description and the tab must be read in a browser before we rely on it. WebSearch with
site:nexusmods.com gave page lists only. Terms searched (names, then descriptions): lantern, lamp, paper lantern, oil
lamp, lamp post, brazier, street lamp, tropical, Argonian, black marsh, Ashlander, Dunmer furniture, Redguard,
Khajiit, Elsweyr, Hammerfell, hist, swamp, bedroll, sleeping, bed roll, hammock, straw, sign, signs, signage, shop
sign, blank, sign resource, custom sign, wicker, bamboo, rattan, reed, gourd, calabash, stool, basket, pottery, clay,
tableware, dishes, clutter resource, "A Resource Pack", morrowind resource, yurt. Authors followed: Tamira, Phitt,
Stroti, Oaristys, Blary, Elianora, Gamwich, Mihail, Saerileth, Insanity Sorrow, Hanaisse, sothasimp, Liam,
Skyking2020, SoloAlbumProductions, Mathy, and the "Modders Resources" category (SE and LE). Hrafnir returned nothing.
Insanity Sorrow's resources are on tesalliance.org, not Nexus. Elianora's pack (LE 53192) is reported by a commenter
as not to be converted to SE.

What the plan already says: docs/research/new-art/need/research-art-nexus.md section 3 ("Nexus: the pieces our
drafting places often") is the live doc. This test CONTRADICTS its bedroll row ("every bedroll found is Skyrim's fur
bedroll") and its lights row, and SUPERSEDES its furniture gap. That is the one doc to edit. Also
mods/dependencies.json row phitt-velothi-resources (107571): see "Fault found".

## Corrections to the brief
- LE 72220 is not Insanity Sorrow's clutter. It is Rusey's Tentapalooza for Campfire (SE twin 652). Insanity Sorrow is
  a credit line (Ashlander bedding texture, pillows, folded blankets); the Ashlander tent, hammock and furniture are
  Phitt, Tamira, Dave91, MrSiika, Kzinistzerg, SpeedyB. A mod needing Campfire, not a resource.
- Tamira 4491 holds no lanterns: skooma pipes, wind chimes, bamboo huts (orc-hut kit retextured, straw or wicker roof,
  bamboo sides, interiors and door), treasure, still-life paintings, oriental rugs and hangings, bison shield, voodoo
  doll, flower and vegetable baskets.
- Skyking 112902 is a sign replacer (Nordic-pattern shop and inn signs), not a resource; it ships blank sign diffuse
  textures under a narrow permission (piece 3).

## Held already (flag any find that is the same thing)
| We hold | Nexus find that is the same thing or family |
|---|---|
| CampNewZainab (Ashlander mat, basket) | Ashlander Camp New Zainab SSE, SE 14229 (Antiscamp): the same mod; LE twin 73479; netch patch 59381 |
| Journey to Baan Malur and Solstheim Expand (Dunmer paper lanterns) | Phitt's lanterns SE 4736 are the source of most Morrowind-style paper lanterns in Skyrim mods; that the held lanterns are that mesh is UNVERIFIED (compare mesh paths) |
| phitt-velothi-resources: Velothi Resources file of SE 107571 | the same mod's MAIN file (513397, 2 MB: Sheogorad houses, interiors, furniture, shacks) is not in the row and is a find for piece 5 |
| Stroti's Stilt House Resource (61824) | Stroti packs SE 4559, 4679 are siblings, not the same |

## Piece 1: lanterns and lamps that are not Nordic
| Find | Id and link | Look | Permissions (description text) | Runtime |
|---|---|---|---|---|
| Phitt's Morrowind Style Lanterns | SE 4736 https://www.nexusmods.com/skyrimspecialedition/mods/4736 (LE twin 59977) | Dunmer paper lanterns, movable and static; fits Dunmer and Ashlander, not Argonian | Modder's resource: use in your mods with credit, no charge, link back; page asks no upload elsewhere | SE-ready; meshes only, added as Movable Statics |
| Reasonably Round Dunmer Lanterns | SE 110646 https://www.nexusmods.com/skyrimspecialedition/mods/110646 (patch 136662) | vanilla Solstheim Dunmer lantern, high poly, ENB light | "Shared under CC BY-SA 4.0" (credit wSkeever, agentw); a replacer, not a stated resource | SE |
| Dovahnique's Diverse Dark Elf Lanterns | SE 78788 https://www.nexusmods.com/skyrimspecialedition/mods/78788 | 8 Dunmer patterns | tab not readable | SE, Base Object Swapper |
| Morrowind Lights - ENB Paper Lantern BOS | SE 102928 https://www.nexusmods.com/skyrimspecialedition/mods/102928 | Phitt's paper lantern, Ket Golosov paper textures, BOS | tab not readable; credits Phitt | SE |
| Lamps - A Resource Pack | SE 124306 https://www.nexusmods.com/skyrimspecialedition/mods/124306 (10 lamps) | Sketchfab models, style UNVERIFIED | CC-BY 4.0 per object, credit each author | SE |
| Stroti Resource Pack | SE 4559 https://www.nexusmods.com/skyrimspecialedition/mods/4559 | includes Aladdin's lamp (oil lamp, light attached or static flame) | Tamira conversion, terms in readme, tab not readable | SE |
| Tiki Torch resource | LE 24711 https://www.nexusmods.com/skyrim/mods/24711 | tiki torches from vanilla pieces; tropical torch, not a lantern | "feel free to use in your own mods, credit me" | LE, convert |
| Nordic or generic lantern mods (Lanterns of Skyrim 2429 and 30817, MLOS 27622, TB's 80770, Usable Lantern 29897, Eld-beri II 107803) | various | Nordic or generic: fail; Eld-beri has a vine-textured carried "nature" lantern | not resources | SE |
| Gourd, clay, reed, sap, glowing-fungus, Khajiit, Redguard, tropical lamp | none found by name or description in either game | | | |

Verdict: sourceable for Dunmer and Ashlander: Phitt's Morrowind Style Lanterns (SE 4736), Reasonably Round (110646) as
the quality hanging variant. Argonian lights (gourd, clay, sap, reed, fungus): nowhere to source; searched the terms
above and the authors Tamira, Phitt, Stroti, Oaristys, Blary, Elianora, Gamwich; nearest is Aladdin's lamp (Stroti)
and the held ArgonianLakeHouse and King of the Murkmire lanterns.

## Piece 2: bedroll or sleeping mat that is not fur
| Find | Id and link | Look | Permissions | Runtime |
|---|---|---|---|---|
| Ash Nomad - Dunmeri Bedrolls and Tents (v2.7, sothasimp) | SE 184382 https://www.nexusmods.com/skyrimspecialedition/mods/184382 (LessPoly 186127) | Dunmer bedroll in blue, purple, red cloth with linen wraps; small and large Dunmer tents, palanquin; BOS-distributed, plus Campfire and Campsite addon; not fur | tab not readable; a mod, not a stated resource | SE-ready; Base Object Swapper; Campfire optional |
| Various Bedrolls | SE 116532 https://www.nexusmods.com/skyrimspecialedition/mods/116532 | four bedrolls: brown fur, red leather, white fur, black: fails | none stated | SE |
| Bedroll Alternative | SE 132480 (LE 119252) | nicer vanilla-type bedroll: fails | n/a | SE |
| Skyrim Sleeping Bags | SE 26348 https://www.nexusmods.com/skyrimspecialedition/mods/26348 (LE 75579) | blanket sleeping bags; not Argonian | "Do not upload elsewhere or use any of this mod's assets without asking my permission": not a resource | SE |
| Craftable and Placeable Havok-enabled Bedrolls | LE 19943 https://www.nexusmods.com/skyrim/mods/19943 | bear or sabre-cat pelt: fur, fails | not a resource | LE |
| Simple Bedrolls and Supplies | LE 74027 https://www.nexusmods.com/skyrim/mods/74027 | six bedroll variants for Campfire | none stated | LE |
| Tentapalooza for Campfire | LE 72220 https://www.nexusmods.com/skyrim/mods/72220, SE 652 | Ashlander tents, hammock, furniture, bedding texture | credits only; assets are Phitt's and Tamira's; tab not readable | needs Campfire |
| Reed, straw, woven, Khajiit mat | none found (bedroll, sleeping, bed roll, straw, hammock, reed, mat, Khajiit, Redguard) | | | |

Verdict: sourceable (Dunmer or Ashlander cloth bedroll): Ash Nomad (SE 184382), once its permission tab is read or the
author asked. Reed or straw Argonian mat: nowhere to source; the held CampNewZainab mat and Baan Malur hay bedroll
are the only non-fur ones.

## Piece 3: shop and trade signs that are not Nordic
| Find | Id and link | Look | Permissions | Runtime |
|---|---|---|---|---|
| Hanas Blank Roadsigns - Resource | LE 33392 https://www.nexusmods.com/skyrim/mods/33392 | blank road signs and a blank city sign, textures to letter yourself | category Resources; use with credit | LE; textures only |
| Liam's Blank Signs Texture Resource | LE 93613 https://www.nexusmods.com/skyrim/mods/93613 | blank inn, shop, road sign textures | "use as you see fit" | LE textures |
| Willybach's Generic Signs Resource | LE 98360 https://www.nexusmods.com/skyrim/mods/98360 | finished generic signs for inns, mines, farms, shops, stalls | "welcome to use in your own mods"; credit Jokerine, Hanaisse | LE |
| Signs - A Resource Pack | SE 124315 https://www.nexusmods.com/skyrimspecialedition/mods/124315 (10 signs) | Sketchfab models, style UNVERIFIED | CC-BY 4.0, credit each object's author | SE |
| Skyking Signs, blank diffuse file | SE 112902 https://www.nexusmods.com/skyrimspecialedition/mods/112902 | swaying Nordic-pattern shop and inn signs | blank diffuse textures for your use; you may include only Skyking Sign diffuse textures; credit; the mod must be required | SE |
| Point the Way sign resource | SE 60795 | a .psd for road signs | free | SE |
| Shop-sign replacers: Signs of Skyrim LE 57578, Skyrim 3D Signs 21338, WiZkiD Signs 30481, Better Signage LE 51272, Skyking Unique Signs 114940 | | Nordic: fail | not resources | |
| Imperial, Dunmer, Redguard, Khajiit signs | none found (sign, signs, signage, shop sign, blank, sign resource, custom sign) | | | |

Verdict: sourceable only as blanks: Hanas Blank Roadsigns (LE 33392) or Signs - A Resource Pack (SE 124315); the
lettering and pictograms would then be our own painting, which CLAUDE.md forbids as art (music excepted), so it needs
an owner ruling, or the held banner resource (17604) carries the emblem instead. Cultural signs: nowhere to source;
searched the terms above.

## Piece 4: tableware and containers of a marsh people
| Find | Id and link | Look | Permissions | Runtime |
|---|---|---|---|---|
| Gourdeous - Gourds and Pumpkins | SE 75911 https://www.nexusmods.com/skyrimspecialedition/mods/75911 | swaps vanilla jugs and pots for gourds and pumpkins (BOS): gourd vessels | tab not readable; credit Mathy79, powerofthree | SE, Base Object Swapper |
| Mathy's Repository | SE 25798 https://www.nexusmods.com/skyrimspecialedition/mods/25798 | Sketchfab models and 3D-scanned museum pottery, contents not listed, UNVERIFIED | "meant to be free; not available for any paid mods" | SE |
| Tamira's Assorted Resources | SE 4491 https://www.nexusmods.com/skyrimspecialedition/mods/4491 | filled flower and vegetable baskets (static), bamboo huts, wind chimes; tropical | "use in your mods with credit, no charge; do not upload to other sites; not in paid mods" | SE |
| Static dishes and food resource | LE 63446 https://www.nexusmods.com/skyrim/mods/63446 | European manor tableware: fails | credit JBVW, Riley Marks, Stroti; not paid | LE |
| Tropical Lands Assets, Cathnoquey dump | SE 33446 https://www.nexusmods.com/skyrimspecialedition/mods/33446 (440 MB) | tropical islands assets; contents NOT listed, UNVERIFIED | "feel free to use any and all", credit; s3d_* files removed as not resources | SE |
| Baskets, pottery, gourd replacers (TB's 133863, 9808, 22199, Ancient Pottery 24039, Etruscan 127135, Improved Gourds 48160, Kabu 90824) | | Nordic, generic or plants: fail | not resources | SE |
| Redguard, Khajiit, Ashlander tableware | none found (tableware, dishes, pottery, clay, basket, gourd, calabash, Redguard, Khajiit, Hammerfell, Elsweyr) | | | |

Verdict: nowhere to source a marsh-people tableware set. Partial: Gourdeous (gourd vessels) and Tamira 4491 baskets.
One open lead: the Cathnoquey tropical dump, whose contents are only known by downloading it.

## Piece 5: poor woven or reed furniture
| Find | Id and link | Look | Permissions | Runtime |
|---|---|---|---|---|
| Wicker Set (Garnet, 2015) | LE 66282 https://www.nexusmods.com/skyrim/mods/66282 | wicker chair, sofa, table, animated wicker chest, Morrowind-style wicker basket: fits | category Modders resource: "You can freely use the resources of this mod; credit appreciated; not in sold mods; do not change and redistribute the mod" | LE: needs mesh conversion |
| Phitt's Morrowind Resources Remapped SSE, MAIN file 513397 | SE 107571 https://www.nexusmods.com/skyrimspecialedition/mods/107571 (pancake) | Sheogorad poor-coast set: 4 houses, full interior, full furniture set, 5 shacks, awnings, guarskin tanning rack | credit pancake, phitt, tamira, mihail; opens with "NOT TO BE USED IN MODS WHICH MAKE USE OF AI IN ANY CAPACITY" (see Fault found) | SE-ready; we hold only the Velothi file |
| Phitt's Sheogorad Resource Part One and Two | LE 59632, 60125 https://www.nexusmods.com/skyrim/mods/59632 | Ashlander yurts with interiors, paper lanterns, shacks, dock kit | credit, link back, read the Sheogorad Terms of Use, not in paid mods | LE, convert |
| Tamira's Assorted Resources (bamboo huts) | SE 4491 | bamboo and straw-roof huts with interiors | as piece 4 | SE |
| Tcz Modders Resources | SE 65061 https://www.nexusmods.com/skyrimspecialedition/mods/65061 | Phitt furniture remapped to common, upperclass or dark-elf textures | "not for use in paid mods" | SE |
| Redoran Reverie, Dunmer Dreams | SE 132695, 131951 | Dunmer noble furniture and beds: not poor | not resources | SE |
| Bamboo modders resource | LE 14812 (Scot) | one bamboo trunk only | free, not on Steam Workshop | LE |
| Reed stool, bamboo chair, rattan | none found (stool, bamboo, rattan, reed, wicker) | | | |

Verdict: sourceable: Wicker Set (LE 66282, convert) for chair, table, chest, basket; Phitt's Sheogorad furniture (SE
107571 main file) for a poor Morrowind-coast set. Reed stools and bamboo furniture: nowhere to source.

## Fault found
mods/dependencies.json row phitt-velothi-resources (SE 107571) says "ai_clause": "not stated", read 2026-11-24. The
description the API returns on 2026-11-29 opens "NOT TO BE USED IN MODS WHICH MAKE USE OF AI IN ANY CAPACITY". Our
project uses generated music (and art tools), so the clause may bar the mod. Re-read the live page and correct the row;
not edited here (research only).

## Recommendations
- Edit docs/research/new-art/need/research-art-nexus.md section 3: bedroll row to Ash Nomad (SE 184382); lights row to
  Phitt 4736 plus Reasonably Round 110646; furniture row to Wicker Set and the 107571 main file. Evidence: tables above.
- Settle the 107571 AI clause before adding its main file. Evidence: Fault found.
- Read the permission tabs of 184382, 75911, 102928 in a browser (the API shows no terms) before use.
- Inspect the Cathnoquey dump (SE 33446) once for tropical furniture and vessels (440 MB, never committed).

Covered: Nexus Skyrim SE and 2011 Skyrim by name and description for the terms and authors above; the Modders
Resources category through those terms. Skipped: Tamriel Data (Morrowind domain; no Skyrim port found); tesalliance.org
and other sites (not Nexus); Nexus permission tabs and mod file contents (403 and no downloads); browsing the Nexus
Argonian, Black Marsh and Tropical Skyrim categories by hand.
