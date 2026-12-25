# Tsonac cloud session: rules and decisions

Work from [cloud-tsonac](cloud-tsonac.md), 25 December 2026.

## Rules that bind this work

Checked again before the last push.

1. Stock, people, services and records are delivered to the owner's specification with no known gap. The 90 per cent bar is for buildings, furnishing and dressing only (owner, #131, 2026-12-25).
2. Nothing is levelled against the player. A lock is a fixed level and an authored container never refills (decision 0035).
3. Anything significant is authored on purpose from who owns it, what the container is, where it stands and the place's record. There is no random loot (B-stock-authored-not-random).
4. Goods are the province's own first. Naga gear is for Naga only, and nothing Nordic is added (A-gear-tailored-black-marsh, A-naga-gear-naga-only, decision 0006).
5. A container stays inside its tier, its owner's purse and the city's ceiling. The lock agrees with what is inside (stock-capped-by-wealth; place-stock, section 5).
6. A thing a player takes is a held one. Only form ids already in `newworld/sources/stock/**` are used (the brief).
7. A place is changed narrowly: every row that needs no change stays byte for byte (F-no-whole-redraft).
8. One world, told the same everywhere: a reason agrees with the people source, the programme and the room (`docs/design/consistency.md`).
9. A native Argonian place has no jail (E-argonian-no-jail).
10. Text is plain and literal: "keep" and "hold" only literally, no "name" as a verb of saying, no thing doing a person's act.
11. Decide from the files, write the reason down and carry on (L-agents-decide-from-the-files). Return nothing part done (A-hand-over-nothing-partial).
12. Only the files the brief gives are touched. No game or mod file is committed.

## Baseline

`stock.rules tsonac` before the first change: 16 breaks (12 useful, 4 food), every one of a kind that needs the game's files. It is 16 after the last change. `services_match` 0, `serves --owed` 0, `promises --check` PASS and `stock reach` 0 flagged.
The checks need scipy, which this session installed outside the repository.

## Decisions

**Keys.** All 27 locked containers have a key, each with one living person of the city. Each `why` says who and on what ground.
- The Mason East chest is Ruxan-Tel's to open, not his sister's: his backstory says he sells her blocks from the front room and sets the prices.
- The masons' find under the Xanmeer is with Skeel-Ixta, who made the cut.
- Oxu-Meela has three: her own savings, the stolen goods, and the elders' strongbox she already had.

**Owners put right.** The filling tool gave a container to whoever works in the room or stands nearest, which was wrong for seven.

| Container | Was | Is now | Why |
|---|---|---|---|
| elders' robes, Xanmeer | the Mason East household | the town | the elders' robes belong to the council, as the city's other chests there do |
| gift chest and urn, Listening Room | the Dream Lodgings household | the town | that household is a fisher and her son on a visit |
| resin chest and sack, Resin Stores | the porters' household | the sap-seller's household | Huzt-Nakal boils the resin there for his partner to sell |
| the worm-caller's urn, quay | the Quay House household | the Raft Store household | Uta-Xeel lodges there |
| the smith's water, Hearth Court | the town | Gam-Meesh's household | its own words say it is his |

**Contents.** Ten of the 21 empty rows were filled. Eleven stay empty and say why: water, lime, spent bark, brine, an urn for sale.
- "Water with something in it" is not an empty thing by its words, so it has swamp pads steeping in it.
- Four locked chests were not empty and did not agree with what the city's programme promises of them. The resin chest had linen and cord and now has resin. The cart store had harness only and now has the three dead guards' daggers too. The carvers' yard now has finished rings. The gift chest's goods are now gifts.

**A hand's row.** Each changed row has lost the filling tool's mark (`fill:words`), so running the tool again leaves it as it is.

**Spare keys.** Four, in `cloud-tsonac-spares.jsonl`, each in a container with a row, near the lock it opens and where its owner can reach it.
