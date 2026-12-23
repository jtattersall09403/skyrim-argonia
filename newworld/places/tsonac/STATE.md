# Tsonac: state

**What it is.** The Stone-Sleepers' one city, being built whole by the city kit: the outside on its branch
`build/tsonac-exterior`, the rooms on `build/tsonac-interior`. Nothing is taken in yet.

**Done.** The programme (`newworld/sources/programmes/tsonac.json`, exported to the kit repo's main), with what is
still missing in the kit's build. The record, `design.md` and the promise rows agree with it. `runner.json`: several,
light; the Sisei-Xul's banner on the Tree-Minders' Hall only.

**Next, at the intake** (`place-kit-intake`): `python -m tools.places programme check tsonac --kit <outside> --kit
<rooms>` shows no line; the people are cast from the programme's people rows (`place-people`); the world's Thorn road
is joined to the kit's gate; the design's row in `newworld/sources/styles/place_designs.jsonl` is compared with what
is built; `runner.json` takes the kit's room ids.
