# The province as the story sees it

A digest of the new world's database (Project Tamriel's Black Marsh, built as our own worldspace) for the people who write its story. It is generated, never edited by hand: change the database or the generator and regenerate. The other files in this folder (the numbered lore-system notes) are written by hand and are not part of the digest.

Made 2026-12-12 from database revision `9c69a29140108841` (the first 16 hex digits of a SHA-256 over `newworld/story/data/schema.sql` and every `newworld/story/data/db/*.jsonl`, in name order).

    python3 -m tools.newworld.story_digest [--out story/design/world]

| File | Lines | What it holds |
|---|---|---|
| [province.md](province.md) | 576 | The province in one read: the regions and what borders what, water, the travel network, the peoples, power and law, danger, what it offers, a table of every place, and where the data is silent. |
| [regions/althii-archipelago.md](regions/althii-archipelago.md) | 595 | Althii Archipelago: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/aphon-isle.md](regions/aphon-isle.md) | 151 | Aphon Isle: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/arnesian-jungle.md](regions/arnesian-jungle.md) | 297 | Arnesian Jungle: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/aunike-ridge.md](regions/aunike-ridge.md) | 142 | Aunike Ridge: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/banujha-basin.md](regions/banujha-basin.md) | 407 | Banujha Basin: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/barsaebica.md](regions/barsaebica.md) | 383 | Barsaebica: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/benthic-yobesh.md](regions/benthic-yobesh.md) | 301 | Benthic Yobesh: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/blackwood.md](regions/blackwood.md) | 221 | Blackwood: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/cape-percar.md](regions/cape-percar.md) | 468 | Cape Percar: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/chixathe-mesa.md](regions/chixathe-mesa.md) | 434 | Chixathe Mesa: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/hatandros-bight.md](regions/hatandros-bight.md) | 329 | Hatandros Bight: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/kotherra-mangroves.md](regions/kotherra-mangroves.md) | 265 | Kotherra Mangroves: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/lake-ulaish.md](regions/lake-ulaish.md) | 255 | Lake Ulaish: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/murkwood.md](regions/murkwood.md) | 350 | Murkwood: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/nha-enasa.md](regions/nha-enasa.md) | 304 | Nha Enasa: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/nushara-bayou.md](regions/nushara-bayou.md) | 316 | Nushara Bayou: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/okuwun-rahei.md](regions/okuwun-rahei.md) | 585 | Okuwun Rahei: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/padomaic-ocean.md](regions/padomaic-ocean.md) | 112 | Padomaic Ocean: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/sea-of-mists.md](regions/sea-of-mists.md) | 104 | Sea of Mists: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/skeith-isle.md](regions/skeith-isle.md) | 182 | Skeith Isle: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/topal-bay.md](regions/topal-bay.md) | 99 | Topal Bay: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/tulmek-washes.md](regions/tulmek-washes.md) | 612 | Tulmek Washes: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/ultherus-swamp.md](regions/ultherus-swamp.md) | 142 | Ultherus Swamp: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [regions/valley-of-storms.md](regions/valley-of-storms.md) | 403 | Valley of Storms: its nature, peoples, places in full (what each promises, what it will be built from, whether it is built), what ranges it, and its hooks. |
| [people.md](people.md) | 181 | Everyone the data names, and names the place notes give. |

How it is made: every sentence is either a note quoted as the database holds it or composed from rows; the HTML comment after each paragraph names the rows (`place:<id>`, `place_note:<place>/<aspect>`, `region_note:<region>/<aspect>`, `culture:<id>`, `place_give:<place>/<seq>`, `place_source:<place>/<rank>`, `travel_route:<from>/<to>/<mode>`, and so on). Hooks are each place's hooks note, then every sentence of its other notes (and its region's) that names a tension, shortage, rivalry, mystery or loss. Roads are read from the road graph, place to place through junctions. A place is built when its draft has written newworld/places/<id>/ledger.jsonl.

Counts: 259 places, 24 regions, 18 cultures, 741 hooks, 132 named people.
