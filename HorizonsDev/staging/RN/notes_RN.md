# Batch RN - the Net (round 11 "Grandeur", thread of fisheries and the harvest of the sea)

Author `r11-rn`, 2026-11-28. Generator `_work\gen_rn.py` (one table: sections TEXTS and THE TABLE; every XML / tsv /
json file is written from it), checker `_work\verify_rn.py`, fact check `_work\factcheck_RN.md`, unit summary
`_work\units_RN.tsv` (written by the generator). Run from `HZ`:

    python staging\RN\_work\gen_rn.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\RN\_work\verify_rn.py     quotas, prices, values, food rule, coast rule, space caps, unit windows, role scan, texts, sources
    python tools\validate_r11.py staging\RN  ERRORS: 0
    python tools\names_r11.py --batch RN     0 clashes

STATUS 2026-11-28: complete, PROVISIONAL for four columns. validate_r11 `ERRORS: 0  WARNINGS: 10` (all ten = R11-K1 /
"iCost not checked" for the four technologies the partial plan does not hold yet); names 0 clashes; verify_rn 0
problems.

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` (partial, no `.final` marker) holds three of the seven technologies: Fish Salting (ANCIENT, x33,
cost_col 31; OR Cloud Patterns, required by Ship Building), Herring Fishery (MEDIEVAL, x58, cost_col 49; OR Carnival
Season, AND Rudder; required by Naval Tactics, Trade Fairs, Salt Cod Trade), Salt Cod Trade (MEDIEVAL, x59, cost_col 49;
OR Herring Fishery; required by Food Preservation). The other four take the draft row with a PROVISIONAL cost_col (the
middle cost_col of the draft era's live technologies) and a column WINDOW from their draft neighbours on the new grid
(`weave\grid_after.tsv`): Fish Hatcheries RENAISSANCE cost_col 55, x72-78; Fisheries Science INDUSTRIAL 67, x81-105;
Fisheries Management ATOMIC 79, x107-121; Habitat Aquaculture TRANSHUMAN 115, x145-158. No `spare` row (Steam Trawling,
Ocean Afforestation) is placed.

When the plan is complete: re-run the generator (prices follow), re-run verify_rn (wonder values, capstone ratio, unit
windows are recomputed). Texts name no neighbouring technology (THREAD_NOTES 3), except the Fish Salting pedia's
general history; nothing to rewrite. If a technology is dropped the generator stops; move its buildings to the nearest
RN technology. If Steam Trawling is placed, move the Steam Trawler unit there (its subject) and give the technology
texts and one building (a Fish Dock / fish train ice house idea is in "For other batches").

## What I made

Two of seven technologies carry a whitelist effect: Fish Salting `iHealth:1`, Fish Hatcheries `iHealth:1`.

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Fish-Salting Vats | BUILDING_HZ_FISH_SALTING_VATS | REG | Fish Salting | +1 health, +1 production, +2 gold; coast, seafood gate |
| Salteries of Baelo Claudia | BUILDING_HZ_SALTERIES_OF_BAELO_CLAUDIA | WW | Fish Salting | +5 gold, +3 culture (doubles), +2 health, +1 area health, +1 trade route, Great Merchant 2; coast, pop 5, Vats |
| Herring Packing House | BUILDING_HZ_HERRING_PACKING_HOUSE | REG | Herring Fishery | +3 gold, +1 health, sea units +2 XP; coast, Fish / Raw Fish |
| Scania Market | BUILDING_HZ_SCANIA_MARKET | WW | Herring Fishery | +8 gold, +2 culture (doubles), +1 happiness, +1 trade route, foreign routes +25 percent, Great Merchant 3; coast, pop 7, Packing House |
| Flake Yard | BUILDING_HZ_FLAKE_YARD | REG | Salt Cod Trade | +2 gold, +1 health, trade routes +10 percent; coast, Fish / Raw Fish |
| Red Bay Whaling Station | BUILDING_HZ_RED_BAY_WHALING_STATION | WW | Salt Cod Trade | Whale Oil, +6 gold, +3 culture (doubles), sea units +2 XP, Great Merchant 2; coast, AND Commercial Whaling, pop 6, Flake Yard |
| Fish Hatchery | BUILDING_HZ_FISH_HATCHERY | REG | Fish Hatcheries | +2 health, +1 research, growth 5 percent faster; coast |
| He'eia Fishpond | BUILDING_HZ_HEEIA_FISHPOND | WW | Fish Hatcheries | +3 health, +1 happiness, growth 10 percent faster, +2 gold, +3 culture (doubles); coast, pop 7, Hatchery |
| Commission of Fish and Fisheries | BUILDING_HZ_CAPSTONE_NET | NW capstone | Fish Hatcheries | every Vats +1 gold, every Packing House +1 research, every Flake Yard +1 gold, education +5, Great Scientist 2, tradition NET; needs 3 Vats, 2 Packing Houses, 2 Flake Yards |
| Landings Statistics Office | BUILDING_HZ_LANDINGS_STATISTICS_OFFICE | REG | Fisheries Science | +3 research, education +6; coast, Fisheries Laboratory or Aquafarm |
| Fisheries Quota Board | BUILDING_HZ_FISHERIES_QUOTA_BOARD | REG | Fisheries Management | +1 food on worked seafood tiles, +2 gold, water pollution -5; coast, seafood gate |
| Habitat Fish Deck | BUILDING_HZ_HABITAT_FISH_DECK | REG orbital | Habitat Aquaculture | +4 health, +1 happiness, +15 gold, water pollution -5 |
| Algae-Shrimp Loop | BUILDING_HZ_ALGAE_SHRIMP_LOOP | REG orbital | Habitat Aquaculture | +2 health, +5 production, +10 research, water pollution -10; Fish Deck in the city |
| Gaditan Hippos | UNIT_HZ_GADITAN_HIPPOS | unit (sea worker) | Fish Salting | clone of Workboat (Ancient): work rate 165, cost 150; upgrades to Workboat (Middle Ages) |
| Steam Trawler | UNIT_HZ_STEAM_TRAWLER | unit (sea worker) | Fisheries Science | clone of Workboat (Modern): work rate 330, 5 moves, cost 560; upgrades to Constructor Ship |

Counts: ordinary 8 (= T + 1; 6 Earth, 2 orbital on the last technology), World Wonders 4 (= round(7 / 2), one per
technology), National Wonder 1 (the capstone, on the middle technology Fish Hatcheries), units 2, re-homes 2. Values
(verify_rn, `wonder_rebalance.value()`): Baelo Claudia 18.8 / need 14.9, Scania Market 18.3 / 15.3, Red Bay 17.4 / 15.3,
He'eia 13.8 / 11.6 (provisional column), capstone 21.0 / 18.7 (1.12 x; 1.5 x Renaissance median x investment 3,070 =
own 950 + 3 x 200 + 2 x 380 + 2 x 380). Nothing obsoletes (no XR folding needed).

### Food and growth - how the thread keeps the pack's bounds (PRIMER 4.1, 8.2; THREAD_NOTES 9)

- No flat food, no food kept (`iFoodKept` - the Hearth owns food preservation), no population gift, no per-citizen
  yields, no plot / terrain yields anywhere in the batch (verify_rn checks every building).
- ONE building adds food, and only through worked tiles: the Fisheries Quota Board, `BonusYieldChanges` +1 food on the
  seven live seafood map resources - "stocks recover under quotas". Live precedents of exactly this line: the
  Fishmonger (Fishing, +1 food on seafood), the Fisheries Laboratory (Oceanography), the Cannery, the Aquafarm (+2).
- Growth percent (`iPopulationgrowthratepercentage`, the threshold multiplier; RD's measured precedent) on two Earth
  buildings: Fish Hatchery -5, He'eia Fishpond -10. Health is the thread's main lever (every Earth building but the
  science office), because health is what lets a coastal city stay big.
- Space: NO food and NO growth percent. Round 9 (ROUND9_GUIDE 5) forbids food on space buildings, and the validator's
  R11-SPACE applies R9-E8, which counts the growth rate as food ("food: none (flat, percent, per citizen, plot yields,
  food kept, growth rate)") - my first draft's Fish Deck growth -3 was an ERROR there. (DECISIONS_R11 10 accepted RD's
  space growth percent; R9-E8 still reports it, so I kept clear of it.) Per-citizen health (round 9's BH exception) is
  not mine to use. So the two space buildings carry health (cap: happiness + health 5 at Transhuman - Fish Deck 4 + 1,
  Loop 2 + 0), flat commerce (cap 60: 15, 10), production (cap 15: 0, 5) and a water-pollution source like the live
  Aquaponic Fish Market (Closed Ecosystems: health 1, happiness 1, production 15, gold 20). No percent modifier at all.

### Gates (continuous vs construction-only)

- Coast: `bWater 1` on every Earth building except the capstone (construction-only, as Harbor / Fishmonger /
  Fisheries Laboratory).
- Sea resources: `PrereqBonuses` (OR, CONTINUOUS - the building switches off while the city's trade network has none
  of them): the seven live seafood map resources (BONUS_FISH CRAB CLAM SHRIMP LOBSTER HZ_OYSTERS HZ_STURGEON) plus the
  manufactured catches BONUS_RAW_FISH / BONUS_SHELLFISH (made by the auto-built resource providers behind the live
  "Net (...)" fishing buildings; the Fishmonger uses them the same way) on the Vats and the Quota Board; Fish or Raw
  Fish on the herring and cod buildings. Whale and Pearls are deliberately not gates (whaling is the Red Bay wonder's
  subject; pearls are a luxury). Red Coral is class SEAFOOD but not food - left out.
- The wonders need their thread building in the city (construction-only) and the one-time population gate.
- Red Bay carries `TechTypes` TECH_COMMERCIAL_WHALING (live x53, before Salt Cod x59) so that its Whale Oil is never
  granted before the resource's own `TechCityTrade`.

### Units (DECISIONS_R11 7.5, 10; verify_rn prints windows and the role scan)

The units plan holds every warship, the work-boat steps of batch UR (Urinatores, Bucket Dredger, Platform Supply
Vessel) and the fisheries-protection Offshore Patrol Vessel, so the Net has no patrol craft. Its two units are
fishing craft in the sea-worker role, because in this game the fishery IS the sea worker's work (Fishing Boats,
Whaling Ships, the nets). Each is a deep copy of the live work boat AS THE GAME MERGES IT (UR's read-only helper
`staging\UR\_work\livexml_ur.py`: the GW / WI merges add builds to the work boats), so their `Builds` lists are the
clones' (Hippos 18, Trawler 24) and the AI uses them as `UNITAI_WORKER_SEA`. Edits per unit (each justified) in
`UNITS[...]['diff']` and `_work\units_RN.tsv`.

- Gaditan Hippos: Fish Salting x33 -> Workboat (Middle Ages) x49 (16 columns). Merge edge Workboat (Ancient) ->
  Hippos (the source keeps Workboat (Middle Ages); UR adds Urinatores x45). Gate check (7.4): Hippos, its source and
  its target all need a Shipwright and no resource, so the target is "available" exactly where the Hippos is.
- Steam Trawler: Fisheries Science (draft window x81-105) -> Constructor Ship x128 (at least 23 columns). Merge edge
  Workboat (Modern) x80 -> Trawler (the source keeps Constructor Ship; UR adds the Bucket Dredger). No building or
  resource gate on any of the three. I did not add coal (the steam Workboat (Modern) needs none).
- Costs: the sea-worker line's own scale, not the column median of all units (median units are warriors; UR priced
  its work boats the same way): Hippos 150 between 100 (x22) and 233 (x49); Trawler 560 above Workboat (Modern) 492.
  ObsoleteTech = the technology of the upgrade target (UR convention).
- Role scan: both edges keep DefaultUnitAI, Combat, map categories, building gates; no UnitAI lost. Upgrade-hiding
  rule: the new merge edges never become a live unit's only target.

### Re-homes (`rehome_RN.tsv`; verdicts by hand, the coordinator re-checks on the final plan)

1. `UNIT_HZ_HERRING_BUSS` (batch MB, Mercantilism x66) -> Herring Fishery (x58): the ship of the herring fishery
   itself; d = -8; window grows to x58-x80; same Shipwright gate as its source and target.
2. `BUILDING_LUNAR_FISH_FARM` (Pepper2000 module, Lunar Manufacturing x141) -> Habitat Aquaculture: CONDITIONAL - only
   if the plan puts Habitat Aquaculture at x150 or earlier (d <= +9); nothing else names the building.
Not proposed: Fisheries Laboratory (Oceanography is its true home), Tsukiji Fish Market, Whalers Dock, Aquafarm (other
subjects or other eras), Open-Ocean Kelp Farm (its technology Ocean Afforestation is an unplaced spare).

## For other batches

- **EB (stories, the Net is EB's)**: the Grand Banks cod collapse and the 1992 moratorium (Fisheries Management); the
  San Juan galleon at Red Bay (1565) and Parks Canada's raising of the chalupa; the Peruvian anchoveta collapse of
  1972; Huxley's "inexhaustible" speech overturned (Fisheries Science); the medaka hatchlings of STS-65 (Habitat
  Aquaculture; no population effect).
- **WM (resources)**: Garum and Stockfish as manufactured goods (the draft's ideas); Salt Cod.
- **WN (improvements)**: a Marine Protected Area (Fisheries Management), a Rice-Fish Paddy (the scout's idea), a loko
  i'a fishpond improvement on coast tiles (He'eia is the wonder, the ponds were everywhere).
- **JB (projects)**: Whaling Moratorium (1982) as a world project; the Law of the Sea Convention exists already as a
  project (Deep Sea Exploration) - check before naming.
- **IA-IE (civics)**: "Fish Days" (England 1563, Politic Lent) for an Agriculture or Doctrine civic - live buildings
  only, so it could name the Fishmonger / Harbor; "Catch Quotas".
- **Spare technology Steam Trawling** (if room appears): the Steam Trawler moves there; buildings: Grimsby Fish Docks
  (first true fish dock 1856), an ice house for fish trains.
- PF / PG (wonder batches): Scania Market, Baelo Claudia, Red Bay and He'eia Fishpond are taken here.

## Doubts

- Four columns provisional (above). He'eia's margin is the smallest (13.8 / 11.6); the capstone is 1.12 x the rule at
  the provisional column (the reviewer may trim further once Fish Hatcheries is placed).
- The Soncino quotation was assembled from three fetched pieces of the same page (the helper's tool cuts long quotes);
  the joins fall at spaces but a reviewer may re-read the page once.
- Tsiolkovsky's sentence is given in Wikiquote's English form and attributed to his 1911-1912 work, not to the
  often-cited 1911 letter; the quote text names no year.
- The Pericles exchange quotes two speakers in one epigraph (both lines verbatim; the second ends in a colon in the
  source, shown as "...").
- He'eia is a living cultural site restored by a Native Hawaiian community group: the text describes it from its
  history and does not name the group (a living organisation).

## Sources

Technologies:
- Fish Salting: Baelo Claudia, Phoenician-Punic and Roman salteries, garum (Wikipedia "Baelo Claudia", read; draft row /
  scout page); Black Sea and Moroccan salteries (scout page, memory); quote Pliny NH 31.43 Bostock and Riley (Perseus,
  read).
- Herring Fishery: Scania Market (Wikipedia "Scania Market", read: 12th-century herring centre, from around 1200 a main
  Baltic event, 24 Aug - 9 Oct, Lubeck salt and barrels, Stralsund 1370 + 15 years, decline in the 1400s); herring
  busses (Wikipedia "Herring buss", read: Hoorn c. 1415, crews 18-30, gibbing at sea); quote Pericles 2.1
  (shakespeare.mit.edu, read).
- Salt Cod Trade: Cabot 1497, the Grand Banks fleets, wet and dry cures, the Caribbean trade, fish days of 1563 (draft
  row, scout page, memory); quote Soncino 18 December 1497 (University of Bristol Cabot sources, read).
- Fish Hatcheries: Jacobi (Wikipedia "Aquaculture": first half of the 18th century); Remy and Gehin of La Bresse,
  early 1840s (FAO timeline and other secondary pages, dates 1840-1843); Coste and Huningue (fr.wikipedia "Victor
  Coste", read); US Fish Commission 1871 (Wikipedia, read); Chinese carp ponds, Hawaiian ponds (memory / He'eia page);
  quote Thoreau 1849 (en.wikisource, read).
- Fisheries Science: Huxley 1883 (Clark University Huxley archive, read - also the quote); ICES 1902, Hjort 1914,
  Baranov 1918, Volterra 1926 and D'Ancona (draft row, scout page; memory for the second source).
- Fisheries Management: Santiago Declaration 1952, Cod Wars, UNCLOS 1982 and the EEZ, IWC 1982, northern cod 1992
  (draft row, scout page, memory); quote UNCLOS art. 61(2) (Wikisource copy of Part V, read).
- Habitat Aquaculture: STS-65 / IML-2, Columbia, July 1994, medaka, 8 eggs hatched in orbit (Wikipedia "STS-65",
  "Japanese rice fish", read); C.E.B.A.S. on STS-89 / STS-90 1998 (secondary pages via the helper: NASA OSDR,
  ScienceDirect abstracts); ISS Aquatic Habitat 2012 and 2014 (Frontiers in Astronomy and Space Sciences 2021,
  read by the helper); Lunar Hatch, Ifremer, sea bass and meagre eggs shaking tests (secondary pages); quote
  Tsiolkovsky (en.wikiquote, read).

Buildings and wonders:
- Fish-Salting Vats: Roman salting works, vats, layers of fish and salt, fish sauce (Baelo Claudia page; scout; memory
  for the construction details).
- Salteries of Baelo Claudia: Wikipedia "Baelo Claudia" (read): founded end of the 2nd c. BC on the North African
  trade; tuna, salting, garum; municipium under Claudius; earthquake mid-2nd c. AD; pirate raids 3rd c.; abandoned by
  the 6th c.
- Herring Packing House: gibbing and barrelling (Wikipedia "Herring buss", read); town inspection and brands (memory,
  general - no town or date named).
- Scania Market: Wikipedia "Scania Market" (read), as above.
- Flake Yard: fish flakes of Newfoundland (draft row / scout; memory for the method - Wikipedia "Fish flake" was
  requested but not reported by the helper).
- Red Bay Whaling Station: Wikipedia "Red Bay Basque Whaling Station" (read: right and bowhead whales, San Juan 1565,
  World Heritage 2013) and "Basque whaling" (read: cod from about 1525; stations documented 1548; half-empty ships by
  the 1580s; ships detained for the Armada 1586-88; last wintering 1603).
- Fish Hatchery: hatchery method (general); restocking; trout and salmon carried overseas (memory).
- He'eia Fishpond: Wikipedia "He'eia Fishpond" (read): wall 1.3 miles (2.1 km), about 88 acres, built between the
  early 1200s and early 1400s, Kaneohe Bay, Oahu, gates on the bay and the stream, mullet and milkfish, restoration by
  a nonprofit founded in 2001; loko kuapa and makaha (memory).
- Commission of Fish and Fisheries: Wikipedia "United States Fish Commission" and "Spencer Fullerton Baird" (read:
  9 February 1871, Grant appointed Baird first commissioner, independent agency, Albatross 1882, Bureau of Fisheries
  1903); "Woods Hole, Massachusetts" and "Woods Hole Science Aquarium" (read: Baird there in 1871, first marine research
  building 1885).
- Landings Statistics Office: port landing statistics, length sampling, scale and otolith ageing (general history of
  fisheries science); Volterra and the northern Adriatic market figures (draft row).
- Fisheries Quota Board: total allowable catch and quotas (general); North Sea herring moratorium 1977 to 1980/81 and
  recovery (Cefas abstract and Rigby's herripedia, via the helper - secondary).
- Habitat Fish Deck: fish farming in habitats (extrapolation; the STS-65 and ISS work above).
- Algae-Shrimp Loop: algae life support, Krasnoyarsk BIOS experiments from the 1960s (memory); closed aquariums in
  orbit (C.E.B.A.S., above).
- Gaditan Hippos: Strabo 2.3.4 (Loeb text, penelope.uchicago.edu, read in pieces: "the poor men fit out small ships
  which they call 'horses' from the devices on the prows of their ships... on fishing voyages around the coast of
  Maurusia as far as the river Lixus"); Khorsabad relief of horse-headed boats (memory).
- Steam Trawler: Wikipedia "Fishing trawler" (read: David Allan, Pioneer LH854, Leith 1877, first screw-propelled steam
  trawler); "Grimsby" (read: first true fish dock 1856); otter trawl and fish trains (general, no date given).
- Great people (gp_names_RN.tsv): Baird, Coste, Hjort, Baranov, D'Ancona, Petersen, Garstang, Graham, Beverton, Pardo -
  life dates from memory (single source); none of them is checked against the game's great-person name lists yet
  (the batch that uses gp_names files does that).

## Review (r11-rev-t4, 2026-11-28, final plan)

See `_work\review_RN.md`: capstone coastal + bForceNoPrereqScaling + trimmed to the own-cost capstone rule; He'eia Fishpond +1 area health (Industrial price after the cell swap); Breakwater build on both craft; Lunar Fish Farm re-home refused (Habitat Aquaculture at 166); Santiago / Baranov 1918 / fish days 1563 / Khorsabad rewritten out.
