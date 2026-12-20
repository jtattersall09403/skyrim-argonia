# Castle Giovesse: state

**What it is.** A ruined Imperial castle on a marsh hill south of Gideon. It is built whole by the owner's city kit:
the keep, the wards, the curtain wall and the ducal gate, the Giovesse stair, the reed court ("the common") with three
lean-reed huts and the outshuts, and the Gaol under the hatch. Four people live there (cast in people.jsonl), among
them the keykeeper Neetra-Lai, who belongs to the main quest (MN06).

**Done (on main).**
- Taken in from the kit, with the kit's doors and hatch exactly as built.
- The three vanilla jail doors are out of the Gaol. Its openings stay as the kit left them; p08 is accepted and waits
  on the kit's gate leaves.
- Rooms dressed for their households. The sunk chest is now a strongbox seated in its spot; beds are mats at 0.9.
- Castle Road: the kit's earth track (ArgoniaNewWorld.esm:000967) at half the kit's stroke width, about 5 m, softness
  0.15. Judged by stills with and without the stroke: the world's marsh track textures vanish on the marsh.
- Ways re-laid on the kit's walked surfaces, with heights read from the triangles: 43 blocked-way findings to 0.
- The studio's land table holds every world ground material. The draft check refuses a paint key the table lacks.
- `seams` lays the place rows written since the last refresh over the map, so a dressing stroke is measured at once.

**In progress.** Seam dressing by the place verb (owner ruling seams-dressed-full-length):
- the keep ward's foot was the trial (20 pieces, bare share 10%);
- every other structure's bare seam is being dressed at about 2.5 m, two pieces a point: marsh grass, ferns and
  mossy stone piles, with rubble at the ruins;
- then re-measure with `python -m tools.places seams giovesse --all` (bare share at most 0.25) and look at every
  stretch at eye height.

**Decisions.**
- The ruling cannot be a promise row, because promises come only from the place record. Its machine rule
  (check "seams") is in no check yet; to be raised with the lead.
- The road colour is a warm ochre; the owner may tone it down in the studio.

**Last checks.** The lane check was green at the landing of 8c8ed0800. Ways: 0 found.

**Next.** Finish the seams; look at every stretch; draft check; land; hand back with the timelog report.
