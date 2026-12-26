# Batch BI "Foundries" (round 9 "Firmament") - notes

33 slot buildings for orbital cities (28 ordinary, 5 National Wonders; Nanotech 15 / Transhuman 10 / Stellar 8)
and 4 new manufactured resources. Every name, number and text is in `_work\gen_bi.py`; `_work\table_bi.md` (written by
the generator) holds the full table of buildings, the web of goods and the source of every fact. Checker:
`python _work\verify_bi.py` (last line `verify_bi: ERRORS n, WARNINGS m`).

## What was made (summary; the full table with costs is `_work\table_bi.md`)

| era | building (class) | technology | one-line effect |
|---|---|---|---|
| N | Fusion Torch Works | Fusion | +8 production, +10 gold, 1 Engineer slot |
| N | Nanotruss Spinning Loft | Nano-Architecture | +6 production, +8 gold; Nanotrusses |
| N | Vacuum Arc Furnace | Electric Arc Weaponry | +10 production; Plasma Generators |
| N | Carbonyl Refinery | In-Situ Resources | +8 production, +10 gold; **Carbonyl Iron (new)**; +10 air pollution |
| N | Mass-Driver Coil Works | Mass Driver | +8 production, +12 gold; needs Carbonyl Iron |
| N | Nanogenerator Weave Mill | Nanogenerators | +6 production, +6 gold, +4 research; Nanogenerators |
| N | Free-Fall Bearing Works | Automated Robotics | +8 production, +10 gold; **Free-Fall Bearings (new)** |
| N | Space Manufacturing Facility (NW) | Lunar Manufacturing | +20 production, +5 percent production, +20 gold, 2 Engineers; Aluminum + Titanium Ingots; needs Spindle Workshops |
| N | Clonal Biologics Works | Mainstream Cloning | +4 production, +15 gold, +1 health; Pharmaceuticals |
| N | Light-Foil Printworks (review: was Sensor Skin Printworks) | Plastic Electronics | +6 production, +10 gold, +5 research; flammability -10 |
| N | Solar Cell Laminating Hall | Orbital Solar Power | +10 production, +5 gold; needs Vacuum-Epitaxy Wafers |
| N | Wake Shield Epitaxy Works | Nanoelectronics | +6 production, +6 gold, +10 research; **Vacuum-Epitaxy Wafers (new)** |
| N | Free-Fall Catalyst Works | Novus Chemistry | +8 production, +8 gold; Novus Chemicals; -10 air pollution |
| N | Flywheel Storage Ring | Wireless Electricity | +10 production, +5 gold; needs Free-Fall Bearings |
| N | Utility Robot Works (review: was Hull-Crawler Droid Works) | Droids | +8 production, +10 gold; Service Bots; built 5 percent faster with Bearings |
| T | Foundry Intuition Core | Binary Subconsciousness | +12 production, +10 research, -5 percent maintenance; needs Wafers |
| T | Free-Fall Catom Works | Programmable Matter | +10 production, +15 gold; Claytronic Atoms; built 5 percent faster with Wafers |
| T | Platinum-Group Refinery | Nanomining | +10 production, +25 gold; Platinum Ingots; needs Carbonyl Iron |
| T | Heavy Frame Works | Advanced Warmachines | +12 production, +3 percent military production; needs Bearings |
| T | Comet Tanker Yard | Comet Harvesting | +10 production, +20 gold; Rocket Fuel; flammability +10; needs Water Ice |
| T | Machine Stewardship Directorate (NW) | Value Alignment | +25 production, +15 research, -10 percent maintenance; needs Zero-G Assembly Halls |
| T | Asteroid Retrieval Directorate (NW) | Asteroid Extraction | +30 production, +30 gold; needs Carbonyl Iron |
| T | Gossamer Membrane Works (review: was Gossamer Mirror Loft) | Gossamer Structures | +12 production, +10 gold; Lightsail Film |
| T | Fabber Kit Yard | Self-Replicating Machines | +12 production, +8 research; **Fabber Kits (new)** |
| T | Core-Iron Strip Mill (review: was Solar Furnace Smelter) | Mercury Disassembly | +15 production, +10 gold; Iron Ingots; +3 percent production with Fabber Kits; +10 air pollution |
| S | Volatile Cracking Plant | Volatile Import | +18 production, +15 gold; Hydrogen; +10 air pollution |
| S | Beam-Fed Smelting Hall | Interplanetary Power Beaming | +22 production, +10 gold; needs Carbonyl Iron |
| S | Atom-Laid Alloy Works | Atomic Scale Engineering | +20 production, +20 gold; Atomically Precise Alloys; +3 percent production with Fabber Kits |
| S | Isotope Sorting Works | Atomization Field | +15 production, +25 gold, +10 research; Deuterium |
| S | Replicator Fabrication Deck | Molecular Assembly | +20 production, +15 gold; Replicators |
| S | Planetary Disassembly Board (NW) | Planet Cracking | +45 production, +5 percent production, +30 gold; needs Fabber Kits and Swarm Fabrication Commons |
| S | Solar Fuel Reserve (NW) | Star Lifting | +40 production, +40 gold, 2 Engineers; Helium-3 x2; needs Lifted Solar Plasma |
| S | Megastrong Drawing Mill | Megastrong Alloys | +25 production, +20 gold; Megastrong Alloys |

Counts: Nanotech 14 REG + 1 NW, Transhuman 8 REG + 2 NW, Stellar 6 REG + 2 NW. All list exactly
`MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`; no terrain or feature gates. Costs are the cost table at each
technology's `cost_col` (rule_REG / rule_NW), shape as batch DS (ordinary 1/1/1/1, iConquestProb 66, iAsset 4; NW
1/0/0/1, iMaxPlayerInstances 1, bNeverCapture 1, MovieDefineTag, iAsset 10), iHurryCostModifier 10000.

**Slot moves: none.** Every slot of `SLOTS_R9.tsv` holds one building on its own technology.

## Trade goods

* **18 buildings make a LIVE resource** (guide asks at least 10): Nanotrusses, Plasma Generators, Nanogenerators,
  Aluminum Ingots + Titanium Ingots (NW), Pharmaceuticals, Novus Chemicals, Service Bots, Claytronic Atoms, Platinum
  Ingots, Rocket Fuel, Lightsail Film, Iron Ingots, Hydrogen, Atomically Precise Alloys, Deuterium, Replicators,
  Helium-3 (NW, x2), Megastrong Alloys. Every one is revealed by an enabled technology at or before the maker's column
  (checked against `hz_refs_r9_installed.json` / the live tech files), so none is dead content. Several of them so far
  had no maker in orbital cities at all (Nanotrusses, Plasma Generators, Nanogenerators, Novus Chemicals, Service
  Bots, Claytronic Atoms, Atomically Precise Alloys, Megastrong Alloys, Replicators) or only a cislunar one (Lightsail
  Film).
* **4 new goods** (`BONUS_HZ_*`, the seven-tag OP shape, no placement, no glyph since OP's goods have none, art =
  icon request; TechReveal = TechCityTrade = the maker's technology):

| good | made by | used by |
|---|---|---|
| Carbonyl Iron (In-Situ Resources) | Carbonyl Refinery | Mass-Driver Coil Works, Platinum-Group Refinery, Asteroid Retrieval Directorate, Beam-Fed Smelting Hall (all `PrereqBonuses`) |
| Free-Fall Bearings (Automated Robotics) | Free-Fall Bearing Works | Flywheel Storage Ring, Heavy Frame Works (`PrereqBonuses`); Utility Robot Works (`BonusProductionModifiers` 5) |
| Vacuum-Epitaxy Wafers (Nanoelectronics) | Wake Shield Epitaxy Works | Solar Cell Laminating Hall, Foundry Intuition Core (`PrereqBonuses`); Free-Fall Catom Works (`BonusProductionModifiers` 5) |
| Fabber Kits (Self-Replicating Machines) | Fabber Kit Yard | Core-Iron Strip Mill, Atom-Laid Alloy Works (`BonusYieldModifiers` production 3); Planetary Disassembly Board (`PrereqBonuses`) |

No chain is circular; no maker needs any good. Every user unlocks at or after its good's technology, except the Solar
Cell Laminating Hall (Orbital Solar Power) which shares column 128 with the wafers' Nanoelectronics: it waits for both.

**Engine fact read for this batch** (`HZ\engine\c2c\Sources\CvCity.cpp` lines 20552-20585, the building on/off check):
`PrereqBonuses` (OR list) is CONTINUOUS - a finished building whose listed bonus is gone is switched off
(`bDisableBuilding`, `bMissingBonus`), exactly like `Bonus`. So the gated users stop working if the city loses the
good; every Strategy says "Needs X in the city". Whether a bonus made in one orbital city reaches another orbital city
through trajectory routes is the same open question as in batches RS and OP: a player can always build the maker in
the same city.

## Numbers (guide 5)

* All flat effects inside the caps of the era (checker): ordinary production 4-25, commerce 5-35, NW production 20-45
  and commerce 20-80.
* Percent modifiers (one per ordinary building at most, 3 percent, bonus production modifier 5): Heavy Frame Works
  (military production 3), Core-Iron Strip Mill and Atom-Laid Alloy Works (production 3 with Fabber Kits); NW:
  Space Manufacturing Facility and Planetary Disassembly Board production 5. `iMaintenanceModifier`: Foundry Intuition
  Core -5, Machine Stewardship Directorate -10. The bonus production modifiers (5) only speed the building itself.
* Whole batch in one city: +479 production, +10 percent production (+6 more with Fabber Kits), +420 gold, +62
  research, +1 health, 5 Engineer slots. Production is the main output, as the guide asks; gold stays modest.
* Properties: air pollution +10 a turn (Carbonyl Refinery, Core-Iron Strip Mill, Volatile Cracking Plant), -10 a turn
  (Free-Fall Catalyst Works); flammability +10 (Comet Tanker Yard), -10 (Light-Foil Printworks) - since the review in
  the static `Properties` form (a constant source on flammability would add its amount every turn without limit; see
  `REVIEW_BI.md`).
* No food, no per-citizen effect, no population gate, no great people, no trade routes, nothing touching the Dyson
  Swarm count.
* In-city prerequisites (all live, round 3's OH buildings, never changed): Spindle Workshops (x126) for the Space
  Manufacturing Facility (x126), Zero-G Assembly Halls (x140) for the Machine Stewardship Directorate (x145), Swarm
  Fabrication Commons (x156) for the Planetary Disassembly Board (x157).

## Names

Every display name and Type passed `names_r9.py --mine BI` as free. Renamed after near matches: "Prime Seed Factory"
(live TD "Seed Factory" and "The Universal Constructor" already hold the self-replication subject - the slot became the
Fabber Kit Yard, and the good "Fabber Kits"), "Gossamer Sail Loft" (live "Sail Loft"), "Mechanosynthesis Line" (live
"Mechanosynthesis Bay"). Still near but not equal: "Free-Fall Catom Works" ~ "Freefall Alloy Megaworks" (0.80).

## Sources

Every historical claim and its source is listed per building in `_work\table_bi.md` ("Sources"); the generator keeps
them in the `src` field of each row. Web pages read on 2026-11-15: Wikipedia "Wake Shield Facility"; NIST SP 958
"Space Beads" and the NASA NTRS records of the Monodisperse Latex Reactor; NASA NTRS 19930017493 (J. S. Lewis 1992,
carbonyl CVD of iron films); NSS / SSI pages on the 1976-77 Ames studies and "Space Manufacturing Facilities 2";
Wikipedia "Znamya (satellite)" (Znamya 2). The rest are well-established facts named in the table (Mond 1890,
Kohler-Milstein 1975, Urey 1931, Feynman 1959, Dyson 1960, Wiener 1960, Artsutanov 1960, Vanguard 1, Odeillo,
Keck 2012 / ARM 2013-2017, NASA CP-2255, RepRap 2005, Astrobee 2019, Toffoli-Margolus 1991, Daedalus).

Less certain (worded cautiously in the texts): Odeillo's reflector "54 metres high" and "above 3,000 degrees";
the Znamya spot width (sources say 4 to 8 km; the text says "about five"); "protein crystals ... have often come out
larger and more uniform" (results were mixed, hence "often"); Lewis's Amun valuation given only as "trillions".

## Doubts / for the coordinator

1. Wonder-level output: Space Manufacturing Facility produces two live goods at once (aluminium and titanium ingots,
   both pre-Nanotech Earth goods). If one is enough, drop Titanium Ingots in the table.
2. `PrereqBonuses` gates are continuous (above); four users of Carbonyl Iron switch off if the refinery is lost.
   That is the OP precedent; a reviewer may prefer `BonusProductionModifiers` on some of them instead.
3. Machine Stewardship Directorate sits on Value Alignment (a fill slot); its subject - licensing self-running
   factories - follows from the technology, but it is the least industrial building of the batch.
4. Art: 33 building icons, 5 splashes (the 5 NW), 4 resource icons in `art_BI.tsv`.

## Validation (2026-11-15, 19:58)

* `python content\r9\tools_wip\validate_r9.py staging\BI`: `ERRORS: 0  WARNINGS: 0` (33 buildings, 5 NW, 107 text keys).
* `python _work\verify_bi.py`: `verify_bi: ERRORS 0, WARNINGS 0`.

## For a later round

* An importer on Earth or the colonies for the four new goods (as OP's receivers) - outside this round's scope.

## Review (2026-11-15)

Reviewed through `_work\gen_bi.py`; the full record is `content9eview\REVIEW_BI.md`. Four subjects replaced on
their own technologies because live buildings or round-9 wonders already tell them (Sensor Skin Printworks ->
Light-Foil Printworks, Gossamer Mirror Loft -> Gossamer Membrane Works, Solar Furnace Smelter -> Core-Iron Strip
Mill, Hull-Crawler Droid Works -> Utility Robot Works); flammability moved to the static form; every building that
switches off without a good now says so in its Strategy text; several facts corrected (the "less certain" items above:
Odeillo and Znamya left the batch with their buildings, the protein-crystal sentence was replaced by a sourced
antibody result, Amun is about 3.3 km and valued at 20 trillion dollars). Numbers unchanged.

