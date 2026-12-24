# Wall dressing: how a room's walls are composed

Written 2026-12-24 for the code that furnishes our interiors. It answers the owner's note: the wall dressing in the Gideon stills "looks kind of just like bad interior design". It covers interiors a person would have designed. Wild caves, dungeons and ruins are left out.

## What the repo already holds, and what this adds

Live docs that touch walls:

- `docs/research/new-art/interior-dressing.md`, section C1 step 5 ("hung things from beams, hooks and walls") and B7 (lights on walls). It has no rule for where a hanging goes on a wall.
- `docs/research/new-art/interiors-by-kind.md`, section E (lines 54 to 56 and 492 to 504). It measured, per kind of building, how much wall is covered by furniture, by hung decor only, or bare, and the centre height of hung decor. In houses 40% of sampled wall faces are covered by furniture, 3% by hung decor only and 57% bare; median hung decor per house is 2, centre height median 158 units (about 2.3 m).
- `docs/research/new-art/signs-how-skyrim-does-it.md` covers banners as signs and their colouring. It is not about walls inside rooms.
- `docs/research/new-art/interiors.md` is about shells and kits, not hangings.

I confirm the repo's picture that Bethesda leaves most wall bare and hangs little. I add the human rules the repo lacks: what a hanging is centred on, how wide it is, how high, how far from its neighbours. Nothing here contradicts the repo. The one doc to edit is `.claude/skills/place-interiors/references/from-its-builders-furniture.md`, where the wall step lives (its dirty state in the worktree shows it is being edited now). The rules at the end belong there, as a clean recipe.

Method note. Several sites (apartmenttherapy.com, uesp.net, worldhistory.org) refused direct fetches with HTTP 403. For them I used the search engine's quoted summary of the page, and say so. I could not read any image. Part (c) is therefore all from text.

## (a) Interior design practice

### A1. A focal wall, and the wall facing the entrance

- Start from what the eye meets on entering. A designers' guide says to ask what draws the eye first on entering the room and build the arrangement around it: a fireplace, a wall of built-ins, or a window with a view. [Homes and Gardens](https://www.homesandgardens.com/interior-design/the-library-how-to-design-the-perfect-living-room-layout)
- Once people sit, the wall opposite the seating becomes the main view. [Apartment Therapy, rectangle layouts](https://www.apartmenttherapy.com/rectangle-living-room-layout-37355509)
- No source gave a number for "the wall facing the door". The rule is qualitative: one wall leads, the others support. Our code can take the focal wall as the wall the entry door looks at, or the hearth, dais or bed wall.

### A2. Eye line and hanging height

- Galleries centre art at 57 inches (145 cm) from the floor, the average adult eye level. Some sources say 57 to 60 inches. [Apartment Therapy, the 57 inch rule](https://www.apartmenttherapy.com/how-to-hang-artwork-properly-57-inches-above-the-floor-6174), [Living Etc](https://www.livingetc.com/advice/how-high-to-hang-art)
- Hung too high is the mistake designers name first. It breaks the link between the art and the furniture below it, and a few inches too high can make the room feel off. [Living Etc, art hanging mistakes](https://livingetc.com/advice/art-hanging-mistakes)
- Over furniture the height follows the furniture, not the 57 inches. See A3.
- Our units: the repo's measure is about 70 units to the metre (158 units is 2.3 m), so 145 cm is about 101 units.

### A3. A hanging's width against the furniture under it, and the gap above it

- Width: about two-thirds of the sofa, bed or console below. Another source gives two-thirds to three-quarters; for an 84 inch sofa that is 56 to 63 inches. [Fine Art America](https://blog.fineartamerica.com/how-high-to-hang-art-above-a-sofa/), search summary of [Living Etc](https://livingetc.com/advice/how-high-to-hang-art-above-furniture)
- Over a mantel: roughly 75 to 90% of the mantel width (search summary of a Saatchi Art guide, [saatchiart.com](https://www.saatchiart.com/pages/art-for-the-living-room)).
- Gap above furniture: 6 to 8 inches (15 to 20 cm) is the common figure. Others give 4 to 8, 6 to 10 or 6 to 12 inches. About 10 inches for low furniture so heads are not hit. [Hunker](https://www.hunker.com/12003406/height-to-hang-a-picture-over-a-sofa/), [Fine Art America](https://blog.fineartamerica.com/how-high-to-hang-art-above-a-sofa/)
- A grouping counts as one rectangle: measure its outer size and apply the same rules to it. [Living Etc](https://livingetc.com/advice/how-high-to-hang-art-above-furniture)

### A4. Grouping, pairs and spacing

- Gap between frames: 2 to 3 inches (5 to 8 cm). Tighter, 1.5 to 2 inches, is denser. Wider, 3 to 4 inches, is airier; pieces over 30 inches may take up to 4. [Dick Blick, gallery wall](https://www.dickblick.com/learning-resources/how-to/gallery-wall/), [Frameology](https://frameology.com/blogs/resources/gallery-wall-rules)
- Using one gap everywhere in a group matters more than the exact number. Over-spacing, frames 4, 5 or 6 inches apart, is the common error: the group scatters. [Frameology](https://frameology.com/blogs/resources/gallery-wall-rules), [Apartment Therapy, gallery wall mistakes](https://www.apartmenttherapy.com/gallery-wall-art-hanging-mistakes-265552)
- Odd numbers and the rule of three: my search for a source found none. It stays an unsourced habit, not a rule. Pairs and mirrored flanks about a centre are the documented way to get symmetry: match the art's width to a window or fixture for symmetry. [1stDibs](https://www.1stdibs.com/blogs/the-study/how-to-arrange-wall-art)

### A5. Scale of a piece to its wall or bay

- Art should fill about 60 to 75% of the wall section it sits in, or take no more than two-thirds of the wall space. [1stDibs](https://www.1stdibs.com/blogs/the-study/how-to-arrange-wall-art), [Apartment Therapy summary](https://www.apartmenttherapy.com/the-three-measurements-you-need-to-know-when-hanging-artwork-224943)
- A small piece on a big wall looks lost. Oversized on purpose is a valid statement. [Living Etc](https://livingetc.com/advice/art-hanging-mistakes)

### A6. Rhythm with columns, beams and windows

- Beside a window, centre the art on the window's height and on the wall if possible. The wall between two windows is "framed for you", but another designer warns that art between two light sources casts odd shadows. The sources disagree here. [Fab Art](https://www.fab-art.co/blogs/news/decorating-walls-with-windows-art-guide), [Apartment Therapy](https://www.apartmenttherapy.com/art-in-window-trend-37484733)
- Asymmetric groups suit walls where the window is off centre; symmetric ones suit walls where it is centred. [Fab Art](https://www.fab-art.co/blogs/news/decorating-walls-with-windows-art-guide)
- Roman painted walls show the oldest rhythm rule: a dado about one-sixth of the wall height, broad pilasters dividing the wall into three or more panels, a frieze about one-fourth from the top; the Second Style kept a central panel with two lateral panels, the big picture in the centre. [Wikipedia, Pompeian Styles](https://en.wikipedia.com/wiki/Pompeian_Styles), [World History Encyclopedia, Roman wall painting](https://www.worldhistory.org/article/597/roman-wall-painting)
- Rule drawn from this: the structure sets the bays; a hanging belongs to one bay and is centred on it.

### A7. Negative space kept on purpose

- Empty wall is a tool. Designers separate intentional negative space from space that looks forgotten. Over-filling, too many works crammed in, overwhelms the room. [Living Etc, negative space](https://www.livingetc.com/us/advice/negative-space-in-interior-design), [Havenly](https://havenly.com/blog/decorating-mistakes)
- This agrees with the repo's measure that vanilla houses are 57% bare wall (interiors-by-kind.md line 54).

### A8. Repeating a motif or colour

- Sources: a Tamriel Rebuilt reviewer advised using only two tapestry variants in a small interior for a consistent, uniform look. [Tamriel Rebuilt forum](https://tamriel-rebuilt.org/node/931)
- Rule drawn from this: a room repeats one motif, colour or owner mark a few times. It does not use one of each.

### A9. What looks wrong

- One small thing alone on a wide wall. Hung too high. Hung away from the furniture it belongs to. Over-spaced or over-crowded. Sources in A2, A3, A4, A5, A7.
- Unrelated scatter and "the same thing in every room": no design source found. I take them from the repo: B6 of interior-dressing.md (items cluster, 79% in groups of 3 or more) and the Helstrom duplication finding (B9: 17 copies of one house). Marked as the repo's, not outside.
- One practical flaw: tapestries hung so the rope or rail shows, or clipping into the wall. [Tamriel Rebuilt forum](https://tamriel-rebuilt.org/node/931)

### A10. Historic rooms (they fit us better than modern ones)

Medieval and Tudor hall:

- Late medieval great hall walls were hung with large tapestries of biblical, historical or heraldic scenes. Hangings also cut drafts. The Met notes hangings often hung with part of the design hidden behind furniture and architecture. [Wikipedia, Tapestry](https://EN.wikipedia.com/wiki/Tapestry), [Met, European tapestry production 1400 to 1600](https://www.metmuseum.org/essays/european-tapestry-production-and-patronage-1400-1600)
- The cloth of estate: a canopy over the seat of a person of rank, often on a raised dais, with cloth falling behind the seat; at Linlithgow a cloth of estate with the royal arms hung over the high table on its low platform. [Wikipedia, Baldachin](https://wikipedia.com/wiki/Balachin), [Open Virtual Worlds, Linlithgow](https://openvirtualworlds.org/linlithgow-palace/GreatHall/hightable.html), [SCA Lochac article](https://sg.lochac.sca.org/1680/)
- Plaster walls might be painted with red lines to imitate ashlar. [Wikipedia, Tapestry](https://EN.wikipedia.com/wiki/Tapestry)
- Wainscot: carved linenfold panelling spread from the early 16th century; it kept rooms warm and tapestry could be hung over it. [Country Life](https://www.countrylife.co.uk/architecture/tudor-house-architecture-how-englands-great-homes-evolved-in-the-16th-century-240468), [Wikipedia, Linenfold](https://wikipedia.com/wiki/Linenfold)
- Wealth ladder: painted cloths were the cheap stand-in for tapestry. Hertfordshire inventories of the 16th and 17th centuries show them widely used on the walls of the more important rooms, the hall and bedchambers; some painted cloths imitated wood panelling. Tapestry was dearer and less durable, used chiefly in splendid apartments. [V&A object O167695](https://api.vam.ac.uk/v2/object/O167695), [Yorkshire dictionary, painted cloth](https://yorkshiredictionary.york.ac.uk/words/painted%20cloth)
- A survey of 15th-century York hangings (Kightly) exists and covers who owned them and in which rooms, but its full text was not readable: only the abstract. [medievalists.net](https://www.medievalists.net/?p=17252)
- Gap: I found no source for what hung behind a high table other than the cloth of estate, and none for the numeric heights of medieval hangings.

Roman and Romano-provincial house:

- Walls were painted in zones (dado, middle, frieze), or covered in thin marble panels, or plaster painted as marble. [Met, Roman housing](https://www.metmuseum.org/essays/roman-housing)
- The atrium was often sparsely furnished: chests, a few small tables, candelabra. The tablinum was where ancestor effigies were shown and the head of the house received clients. Statues stood in niches, on tables or in wall reliefs, in the most visible rooms only. [Met, Roman housing](https://www.metmuseum.org/essays/roman-housing)
- Gap: nothing found on shop walls, lararia or provincial houses.

Kitchen, tavern, shop and workroom:

- Hearth kitchens: Hampton Court's Great Kitchen had six roasting hearths with hand-turned spits and a separate boiling house; a pewter room and larders stood apart. [Historic Royal Palaces](https://www.hrp.org.uk/hampton-court-palace/history-and-stories/henry-viii-s-kitchens-at-hampton-court/), [Naked Kitchens](https://www.nakedkitchens.com/blog/henry-viiis-55-room-kitchen-at-hampton-court-palace)
- Hooks and racks: wrought iron racks and bars to hang utensils by the hearth are documented for 16th to 18th century France. [iForgeiron](https://www.iforgeiron.com/topic/38546-utensil-kitchen-racks-in-france-17th-38-18th-centuries/) Dealers' listings are not evidence for medieval use.
- Peg rails: a source says Shaker side chairs hung from continuous wooden peg rails to clear the floor. I could not find a mounting height; the 6 foot figure I had in mind is unverified and is not used. [Design Is Fine](https://design-is-fine.org/2026/08/22/nothing-fancy-the-story-of-the-shaker-chairs/)
- Taverns and alehouses: a 1644 London tavern inventory lists pot hangers and furnishings by room. Nothing found on tavern walls proper. [LAMAS](https://archaeologydataservice.ac.uk/catalogue/adsdata/arch-4072-1/dissemination/pdf/LAMAS_Vol20_194-197_LondonTavern1644.pdf)
- No source found for tools by their bench or shelves over a bench. The rule below comes from function, not from a citation.

Marsh, reed, Mesoamerican and Southeast Asian houses (for Argonian homes):

- Maya house: wattle-and-daub walls on a low adobe base, thatch roof; beds in a corner; fires often kept outside to spare the thatch; sharp tools stored up in the roof rafters out of children's reach; guests hang hammocks in the open half of the floor. This is early 20th century Yucatec and Kekchi practice, not ancient. [Penn Museum, Maya home and hearth](https://www.penn.museum/sites/expedition/maya-home-and-hearth/), [Penn Museum, ancient Maya houses](https://www.penn.museum/sites/expedition/ancient-maya-houses/)
- Southeast Asian stilt houses: walls of woven bamboo mats held by vertical and horizontal poles; the wall is the decoration. [Lao stilt houses](https://historyrise.com/lao-stilt-houses-and-pre-modern-architecture/), [ISEAS Pelzer archive](https://sealionplus.iseas.edu.sg/nodes/view/9613)
- Marsh Arab reed house (mudhif): reeds bent into arches and bound; mats form walls and roof; small reed bundles set inside and out in patterns as the only decoration; carpets line the floor. The structure is the pattern. [Wikipedia, Mudhif](https://en.wikipedia.org/wiki/Mudhif), [The National](https://www.thenationalnews.com/weekend/2022/03/04/the-ancient-reed-houses-linking-iraqis-to-the-past), [Crafts of Iraq](https://craftsofiraq.uvic.ca/iraqi-marshes-reed-house-builders/)
- I found no source for mats hung as wall decoration in these houses.
- What I draw from them: in these homes the wall's own weave is the dressing; things hang from posts, ribs and rafters, not framed on a plane; storage goes up, out of reach.

## (b) Skyrim's own rooms, measured

The table is in newworld/sources/life/skyrim_walls.json.

## (c) Morrowind and ESO interiors: what hangs on walls

None of this is from an image. I read no picture. Every line is from a wiki page summary, a modding thread or a text interview. Pages on uesp.net refused direct fetch, so these are search summaries.

Argonian (ESO furnishings, text):

- The Argonian style lists 126 items, including "Argonian Banner, Half Hands", "Argonian Banner, Hanging", "Argonian Banners, Frilled" and "Argonian Curtains, Woven". Murkmire has "Murkmire Tapestry, Hist Gathering" and a turtle rug. Skull and totem items are listed under symbolic decor ("Argonian Totem, Painted Skull", "Argonian Skull, Lizard"). Drying racks and woven baskets are Argonian pieces. [UESP category Argonian](https://content1.uesp.net/wiki/Category:Online-Furnishings-Argonian), [UESP Argonian Furnishings](https://en.uesp.net/wiki/Online:Argonian_Furnishings), [UESP Murkmire Furnishings](https://en.uesp.net/wiki/Online:Murkmire_Furnishings), [UESP Argonian Totem, Painted Skull](https://en.uesp.net/wiki/Online:Argonian_Totem,_Painted_Skull)
- Reading: Argonian wall dressing in ESO is cloth hangings, woven curtains, banners with a clan mark, and totems and skulls. There are no framed pictures in that list.
- Shadowfen and Gideon: no interior decoration text found. Gideon is a frontier town of mixed Imperial and Argonian residents, governed by Keshu and her Black Fin Legion. The page gives no room description. [UESP Lore:Gideon](https://en.uesp.net/wiki/Lore:Gideon)

Imperial (ESO, text):

- Imperial furnishings include banners by god and office (Arkay, Dibella, Kyne, Stendarr, the Emperor's) and "Imperial Curtains, Heavy". My search found no Imperial tapestry or painting entries. [UESP Imperial Furnishings](https://en.uesp.net/wiki/Online:Imperial_Furnishings), [UESP category Imperial](https://content2.uesp.net/wiki/Category:Online-Furnishings-Imperial)

Dunmer (ESO, text) and Morrowind (text from a modding thread):

- Dark Elf items include house tapestries (Hlaalu, Redoran, Telvanni, Indoril), "Dark Elf Tapestry, Emblazoned", "Dark Elf Flags, Hanging" and "Dark Elf Hook, Wall". Banners of House Hlaalu, Indoril and Telvanni are sold as parlor items. [UESP Parlor tapestries](https://en.uesp.net/wiki/ESO:Parlor_Furnishings/Tapestries), [UESP Parlor banners](https://en.uesp.net/wiki/ESO:Parlor_Furnishings/Banners), [UESP Dark Elf Furnishings](https://en.uesp.net/wiki/Online:Dark_Elf_Furnishings)
- Morrowind and Oblivion used paintings, mounted animal heads and tapestries, even rugs, as wall decoration (a mod page's summary). In Tamriel Rebuilt's Hlaalu house thread the tapestry and rug objects bleed into walls, and tapestries should hang so their rope is not visible; two tapestry variants only in a small interior. [Nexus mod 65960](https://www.nexusmods.com/skyrim/mods/65960), [Tamriel Rebuilt](https://tamriel-rebuilt.org/node/931)

Developer text:

- ZeniMax's art leads say the team designs a set of architecture around function (manor houses, guild halls) and starts a chapter from the shape language of an earlier game. Nothing found on how a room's walls are set out. [80.lv](https://80.lv/articles/take-a-closer-look-at-some-the-elder-scrolls-online-environments), [Aureview, CJ Grebb](https://www.theaureview.com/games/interview-cj-grebb-elder-scrolls-online-blackwood/)

What this shows: each people has its own hanging kind (Argonian woven and totemic, Imperial banner and heavy curtain, Dunmer house tapestry and flag). The sources give no numbers for height, width or gap. Housing guides are lists of items, not layouts.

## (d) Rules for a wall

Each rule is a test on the wall's real run (its triangles), the furniture against it, windows, doors and posts, the room's kind, owner and wealth. Distances are metres; 1 m is about 70 units. Numbers marked P are provisional: no outside source gave one, so they are to be set from the Skyrim table in (b). "A" numbers point to the points above.

1. **Focal piece.** Each room with a person-made finish has one focal wall: the wall the entry door faces, else the hearth, dais or bed wall. It gets the room's one lead hanging or group. Other walls get supporting pieces only. (A1)
2. **Anchor.** A hanging over furniture is centred on that furniture's width, within 10 cm. A hanging with no furniture is centred on its bay. (A3, A6)
3. **Width ratio.** Over furniture its width is 0.60 to 0.75 of the furniture's width; over a hearth mantel 0.75 to 0.90. A group counts by its outer width. (A3)
4. **Foot gap.** Over furniture, the lowest edge sits 15 to 25 cm above the furniture's top; never over 30 cm. (A3, A9)
5. **Height.** With no furniture below, the centre is 1.45 m above the floor, plus or minus 0.15 m. Cloth, banners and pelts in rooms taller than 3.5 m may hang from the top rail to a third of the wall height from the floor. (A2, A10)
6. **Group gap.** One gap for all pieces in a group, 5 to 8 cm (up to 10 cm for pieces wider than 0.75 m); no gap over 10 cm. (A4)
7. **Bay fill.** In a bay between posts, windows or doors, a hanging or group fills 0.60 to 0.75 of the bay's width and is centred on it. One lead per bay. (A5, A6)
8. **Lone piece.** A single hanging narrower than 20% of an unbroken wall run longer than 3 m is refused: widen it, pair it, group it, or leave the wall bare. (A5, A9)
9. **Flanks.** A focal piece on a wall with a hearth, dais seat or door may take a matched pair, same kind and height, either side at equal distance from its centre; the wall is then mirrored about that centre line. (A4, A10)
10. **Windows and doors.** Nothing hangs across a window or within 10 cm of a door frame. Beside a window the centre matches the window's height centre. (A6)
11. **Bare wall.** Each wall keeps a share of its run bare, to be set from the vanilla value for the room's kind (houses 57% bare in the repo's table; P). Bare runs are whole bays, never leftover slivers under 0.4 m. (A7)
12. **Hall wall.** A hall with a high seat or dais hangs one cloth centred on the seat, at least the seat's width plus 0.3 m each side, from head height to the top rail, with a matched pair either side. Wealthy halls add a panelled band below. (A10)
13. **Foot band.** A panelled or painted band (wainscot, dado) runs from the floor to between one sixth and one third of the wall height where the owner's wealth is mid or high; hangings start above it or cover its top. Poor rooms take no band. (A10)
14. **Working walls.** In a kitchen, forge, shop or workroom, tools and utensils hang on a rail or hooks within arm's reach (0.5 m) of the bench or hearth they serve, between 1.2 and 1.8 m high (P). Nothing for show hangs on the cooking wall. (A10, repo B6 for the cluster)
15. **Wealth.** The count of hung pieces and the number of kinds scale with wealth and room kind: poor rooms take pegs, pelts, baskets and one cloth; rich rooms add a cloth set, banners and shelves. Cheap cloth never appears where the owner is rich, and a tapestry-class piece never where the owner is poor. (A10)
16. **One owner, one motif.** All dressing on a room's walls shares its owner tag (faction, trade, household). A motif or colour repeats two to three times in the room; the same piece never appears more than twice in a room, nor in two adjacent rooms of one building. (A8, A9)
17. **Argonian rooms.** Hang from posts, ribs, beams and rafters, not on a flat plane: woven curtains and mats, totems, skulls, clan banners, drying racks and baskets. No framed pictures. The wall's own weave is left bare for most of its run; pieces that are hazardous or sharp go high. (A10 reed and Maya houses; (c) Argonian items)
18. **Imperial and Dunmer rooms.** Imperial: banner by god or office plus heavy curtain at windows. Dunmer: a house tapestry and hanging flag. Each is hung on the focal wall first. (c)
19. **Never.** No hanging with its rail or rope showing or clipped into the wall; no hanging behind furniture that hides more than its lowest quarter; none on a ceiling-height wall of a cave, dungeon or ruin (they are exempt from these rules). (A9)
20. **Groups.** A group is three to five pieces or one lead plus a flank pair, treated as a block under rules 2 to 6. Odd counts are our habit, not a sourced rule. (A4)

## Recommendations

- Edit `.claude/skills/place-interiors/references/from-its-builders-furniture.md` to carry rules 1 to 20 as the wall step. Evidence: it is the live furnishing recipe and is already modified in this worktree.
- When the Skyrim table (b) arrives, set the P values (rules 11 and 14) from it, and check rule 5 and rule 8 against vanilla. A rule the vanilla table contradicts gives way to the table (0034).
- Read the Kightly article (medievaltextiles.org news28.pdf, linked from medievalists.net above) if hall hangings need numbers; this note could not.
- Part (c) needs a pass by an agent that can read images of the ESO Gideon and Murkmire interiors and Morrowind's Imperial forts; this note could not.

Covered: docs/research/new-art (four named docs, wall parts), the web (design sources, history, UESP summaries) · Skipped: Skyrim measurement (the lead is taking it); images (not readable); UESP direct pages (blocked, HTTP 403); the repo outside docs/research/new-art (not needed for outside practice).
