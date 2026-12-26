ACCEPTED (after fixes applied by the reviewer, 2026-11-15)

# Review of batch CU - "the Bell" (public safety and disaster)

Reviewer `r8-rev-threads-3`, 2026-11-15, under `DECISIONS_R8.md`. Snapshot before my edits:
`review\_work\r8-rev-threads-3\before\CU\`.

Checks at the end (final plan of 08:50; no CU technology moved):
* `gen_cu.py` -> 17 buildings (10 REG, 5 WW, 2 NW), 83 texts, 32 art rows, 7 re-homes; Preparedness on, tradition on
* `verify_cu.py` -> `17 buildings (NW 2, REG 10, WW 5), 2 space, 8 technologies, Preparedness on on 11 buildings, Civil
  Warden slots on 4, tradition on, 0 problems`
* `validate_r8.py staging\CU` -> `ERRORS: 0   WARNINGS: 1` (the refused Bomb Shelters re-home, finding 9);
  `names_r8.py --batch CU` -> 0 clashes

## Findings

1. **FIX (applied)** - continuous population gates on wonders that feed or heal (the fault of REVIEW_R7 finding 9:
   `iPrereqPopulation` switches the wonder's effects off whenever the city shrinks below the size):
   `BUILDING_HZ_HORREA_GALBAE` (pop 6; food kept, health), `BUILDING_HZ_LAZARETI_DUBROVNIK` (pop 5; disease),
   `BUILDING_HZ_DELTA_WORKS` (pop 10; food, health). Applied: the one-time gate of round 7 (TH / TB form),
   `ConstructCondition` Greater ATTRIBUTE_POPULATION N-1 - same size, only while building. Helper `pop_gate()` added.
2. **FIX (applied)** - `BUILDING_HZ_DELTA_WORKS` named Levee, Seawalls, Advanced Floodwall and River Administration
   (Or-gate and +1 happy per city). In the live mod the Advanced Floodwall obsoletes into the Ocean Administration
   (`ObsoletesToBuilding`, Launch Arcology), so coastal cities lost the happiness and could no longer qualify late in
   the game - the player's era. Applied: `BUILDING_OCEAN_ADMINISTRATION` added to `FLOOD_DEFENCES` (both lists);
   summary updated. (The Levee's successor, River Administration, was already listed.)
3. **FIX (applied)** - facts: the Civil Defense pedia and the Wardens' Post pedia both said Britain had about 1.4
   million air raid wardens "by the outbreak of war"; the figure is for the course of the war (Wikipedia "Air Raid
   Precautions", fetched: "around 1.4 million ARP wardens in Britain during the war"; 1.5 million in all ARP
   services by the outbreak). Both sentences now say "in the course of the war". Existential Risk Studies: "University
   centres followed" listed the Future of Life Institute, which is not a university centre -> "Research centres".
4. **NOTE** - Preparedness on 11 buildings (coordinator's question). Sizes: small 2 on the Ever-Normal Granary and
   the Fire Alarm Telegraph; medium 5 on seven buildings whose MAIN purpose is readiness (District Surveyor's Office,
   Lifeboat Station, Wardens' Post, Local Resilience Forum, Deep Refuge, and the two space sources Flare Watch Station
   and Refuge Biome); large 10 on the RNLI and the capstone - YP's "at most two large per thread" holds, and every
   medium is a main-purpose safety building, which is what the Bell is. At rest a city with all seven Earth ordinary
   sources gets 29 a turn: size 40 -> about 825 (Resilient), size 100 -> about 630 (Prepared); with the other four
   threads it can reach Steadfast. Those levels give health, less flammability, 2-3 percent production and less war
   weariness - small, as YP designed. Not too generous for the thread that IS public safety; kept. The two space
   sources answer YP's request for space sources (a 340-citizen city drains 34 a turn).
5. **NOTE** - Civil Warden slots on 4 buildings (District Surveyor 1, Lifeboat Station 1, Wardens' Post 2, capstone
   2): one over the guide's "two or three" - DECISIONS rule 3 allows it; a city can hold at most 4 CU Wardens.
6. **NOTE** - capstone `BUILDING_HZ_CAPSTONE_BELL` "Emergency Planning College" (Civil Defense, x100 of x43-x130):
   3 District Surveyor's Offices + 2 Wardens' Posts, `bForceNoPrereqScaling`, both never obsolete; never obsolete
   itself, no replacement, `bNeverCapture`, tradition block before `<MapCategoryTypes>`, Preparedness 10. It is a
   prerequisite of the Filters' "Long Vigil": buildable in any later era, so it holds. Its +1 happy per city with each
   of its two buildings is the live NW / WW pattern (Ornamental Hermitage, Coit Tower, Tokyo Tower +1 to +3 per
   building type).
7. **NOTE** - space buildings (judged at 300-450 citizens): Flare Watch Station health 5 percent of population
   (15-22) at c98 against live space Spin Nursery 3, Slag Shield 4, Titan Relay 5, Radiator Vane 6, Comet Cistern 8;
   Refuge Biome happiness 5 percent at c106 against Stanford Torus 4, Cylinder Archipelago 6 - modest. Jovian left
   out deliberately (Jovian cities also carry SOLAR_SYSTEM).
8. **NOTE** - quotations: Mencius (Legge), the title of Ragusa's ordinance of 27 July 1377 (the author's rendering of
   the Latin title - an honest epigraph from a primary document, as the guide allows), Hammurabi law 229 (King),
   Phillips' CQD as Cottam reported it, Baldwin 10 November 1932, Carrington 1859 (MNRAS), the Russell-Einstein
   Manifesto, Sagan's Pale Blue Dot - genuine and correctly attributed. Civil Defense keeps its arrow from New
   Urbanism (historically younger, DECISIONS list); its pedia does not claim descent from it.
9. **NOTE** - re-homes (7, author's wrapper of the round-7 tool; the round-8 tool re-checks them): the later moves
   are small (Lazzaretto Vecchio 46 -> 49, Fire Code ordinance 68 -> 70: the Judge unit takes any of six ordinances,
   AI / Biotech / Nanotech safety centres 94 -> 98) or safe (Bomb Shelters 75 -> 84: the Bunker turns into it only at
   Superstrong Alloys, column 106; civics and traits name it for effects only). Lunar Ark moves earlier. Under the
   acceptance rule of 09:10 (`DECISIONS_R8.md`) the Bomb Shelters row is refused (d +11, not a wonder): it stays on
   Fission; no CU text says it moves, so nothing to edit.
10. **NOTE** - two CU quotations were also used by batch CR (Baldwin 1932 for Integrated Air Defense; the same Sagan
   sentence for Asteroid Deflection). CU keeps both (Baldwin's "man in the street" is civil defence; Sagan's
   "staying alive" is the refuge); CR's two were replaced (REVIEW_CR finding 2).

11. **FIX (applied, from `review\OVERLAPS_R8.md`)** - the Quarantine technology pedia retold story ZF E03_THIRTY_DAYS
   (the Great Council of Ragusa on 27 July 1377 and the clause on citizens who visited the isolated). Now a mention:
   "In 1377 Ragusa, today's Dubrovnik, ordered a month of isolation for travellers from places struck by plague." The
   Venetian lazzaretto of 1423 and the forty days of 1448 stay; the 1377 quotation stays (same-source quotations are
   allowed by the coordinator's ruling). 139 words; checks unchanged (0 problems; 0 errors, 1 re-home warning).

## Files changed by the reviewer

`staging\CU\_work\gen_cu.py` (table rows and the `pop_gate()` helper) and the regenerated outputs. `notes_CU.md` not
edited (this review is the record).
