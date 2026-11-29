# Project Tamriel's interior guides, and what carries to our rooms

Written 2026-11-29 from the three pages the owner attached (read whole), for the place skills' room recipes
(`place-rooms`, Each household its own room; `place-dressing`, Furnishing a room). Summarised in our own words; the
pages themselves are Project Tamriel's.

Sources:

- Interior Guidelines, Project Tamriel Wiki: https://wiki.project-tamriel.com/wiki/Interior_Guidelines (revision 17137)
- Item Placement Tutorial: https://wiki.project-tamriel.com/wiki/Item_Placement_Tutorial (revision 3109)
- Interior Modding Tutorial, by Thrignar Fraxix: https://wiki.project-tamriel.com/wiki/Interior_Modding_Tutorial (revision 4649)

## What the pages say

**Interior Guidelines.** The standard Tamriel Rebuilt and Project Tamriel review interiors against. Before building,
decide who lives or works in the room, what they do and how their home would look: furniture and clutter follow
from that, and the room tells a little story. No cookie-cutting: never copy an existing interior or a part of one;
take ideas and single objects, not arrangements. Do not mix the Dunmer and Imperial sets, nor poor, middle and rich
furniture, without a reason the claim gives (a border, a trader). The interior must fit its exterior: copy the outer
shell into the cell and check size and shape before cluttering; a cliff or a basement may give more room. Floaters
(things in the air) and bleeders (things cut into other things) are not accepted; the exceptions are soft things:
sacks and pillows may sink into what they lean on (never their sewn seam), clothing may sink but its untextured
underside must never show, thick rugs sink into the floor, and nothing on a rug sinks into it; furniture stands
wholly on or wholly off a rug. Reference count is a limit, not a target: clutter only as the room needs. Picked-up
things are never scaled; crates, barrels and chests never; furniture to 0.9 at least; baskets 0.9 to 1.1; sacks to
0.75. The northmarker turns the local map to match the outer door; a check from above with the exterior's door
proves it. Light: settled rooms warm and moderately bright in ambient, never a flat grey; sunlight low; fog never
zero; many small lights rather than a few strong ones, each object lit by at least one, no more than about six on
one object; things too near a light catch a green cast and are moved. Tableware marks culture and wealth by class
(for each province a set for very rich, upper, middle and lower households; a poor home may hold one better
piece). Food mostly native to the province; drinks travel a little further; both carry wealth. Books: one to three
common books in a home, never a whole series, never two copies on a shelf; shelved books lean, stack and sit at
different depths so the shelf looks used; skill books only where their owner has the skill. Tapestries: one design
per room, or two alternating. Shacks use hammocks or bedrolls, not beds; above water, hammocks only. Ships keep bulk
goods on shelves, not loose on the deck. A path grid (the walking mesh) is made for every interior, and every room
is walked in the game before it is called done.

**Item Placement Tutorial.** How to make one thing rest flat on an uneven surface: choose a spot where the thing
sits on one face of the surface below, drop it, then tilt it in small steps until its base meets the surface all
round, raising and dropping again whenever it floats; then check from very close and from every side that the
edge of the thing meets the edge of the surface with neither a gap nor a cut. Turning about the vertical comes last
and is free.

**Interior Modding Tutorial.** A worked example: choose the household first (a poor family of three, a drunk father
in debt), lay the large furniture to set the room's use, let the furniture say who lives there (a closet of women's
clothes and a small chest of men's for a house with more women), a double bed for the parents and a floor mat for
the grown daughter; then the small things on the surfaces, each one rotated to its surface; then look the whole over
in the game, moving what catches a light badly and removing what is too much (three bottles on one shelf of a poor
house was too many).

## What carries to Skyrim and to our studio

| Their rule | Ours |
|---|---|
| Who lives here decides the room | The household (place-people: names, trade, wealth band, culture, the line of story) decides each room's furniture and clutter |
| No cookie-cutting | Rooms that share one source interior are given different interiors or redone per household; `interiors <place> alike` finds near-copies |
| Do not mix sets or wealth | One culture's set per room (marsh, Naga, Imperial trader) and one wealth band, except for a reason the household gives |
| Fit the exterior | A room's footprint and door side fit the building outside, judged from real geometry (`look at`, `section`) |
| Floaters and bleeders | `look in <room> probe --all` and `interiors <place> check`; soft things (sacks, pillows, rugs, pelts, clothing, reed bundles) may give |
| Item placement | Seat on the real surface (`look place --within`, `sink`, `tilt`, `roll`); look from eye level and close from two sides |
| Reference count sense | Clutter only as the household needs; a room is judged by eye, not by count |
| Lighting settings | Not judged in the viewer; a doubt about a room's light goes to the owner's in-game check |
| Northmarker | Our rooms are carried cells; a room added from another source keeps its door side facing the way the building's door faces |
| Path grid | The room's walking mesh (place-streets): carried, or rebuilt when furniture moves block it; `playwalk --rooms` walks each |
| Tableware by culture and wealth | Translated to our cultures in `place-dressing` (Furnishing a room) |
| Shacks use hammocks or bedrolls | Stilt huts and camps sleep on mats, hay and bedrolls; a bed is a richer house's |

Measured beside them (docs/research/new-art/interior-dressing.md, 112 house interiors of Skyrim and our source
mods): floor-standing things are within about a metre of a wall or furniture 96% of the time, and 79% of small
things stand in groups of three or more. Windhelm's Argonian Assemblage, warehouse and Shatter-Shield office share
one shell plan (shell bases 0.62 to 0.79 alike, layout 0.81 to 0.89) while their furnishing shares at most 0.36 of
its bases and 0.09 of its spots: Bethesda reuses a floor plan for up to about three buildings of one town and never
the furnishing.
