# Review of batch ZM (round 14, infill F5 Information) - reviewer r14-rev-f, 2026-12-05

Same reading as `..\..\ZL\_work\review_ZL.md` (papers, method). Search tool `..\..\ZL\_work\rev_dupes.py`, fact extracts
`_work\rev_facts_zm.out` (checks in `rev_checks_zm.txt`, sources in `..\..\ZL\_work\src\`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_zm.py` | 28 buildings | 28 buildings |
| `names_r14.py --batch ZM` | 0 clashes | 0 clashes |
| `validate_r14.py` | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| `cost_r14.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `verify_zm.py ZM F5` | VERIFY ERRORS 0 | VERIFY ERRORS 0 |

## 2. Against the plan

28 of 28 F5 rows, each on the plan's technology (columns 122-137, live, not bGlobal). The author's three renames stand
(Hackerspace = core Makerspace; Arc Jet Facility = RK's Arc Jet Complex wonder; Participatory Budget Office = BC's
Participatory Budget Council, a space building - the Earth forum at col 133 is accepted as Earth / space parity).

## 3. Duplicates of live buildings (every function grepped)

| new | live building of the same function | verdict / change |
|---|---|---|
| Charging Hub (col 137, power, +2 gold, air -6) | core **Electric Vehicle Recharging Station** (TECH_FUEL_CELLS col 121; retires at Teleportation into Wireless EV Charging) | made its add-on: `PrereqInCityBuildings` the recharging station; retires as it does (ObsoleteTech TECH_TELEPORTATION -> Wireless EV Charging, the station's own line); text: a hub of many fast chargers |
| Anti-Ballistic Missile Battery | live **Missile Warning Radar**, same tech, the same -15 nuke and preparedness 2 lines | made its add-on: gate Radar Station -> `PrereqInCityBuildings BUILDING_HZ_MISSILE_WARNING_RADAR` (which itself needs the Radar Station; never obsolete) |
| Sortition Office (+2 happiness) | live **Deliberation Hall**, same tech: the hall of the assemblies "drawn by lot", +2 happiness and more | made its add-on: `PrereqInCityBuildings BUILDING_HZ_DELIBERATION_HALL` |
| Self-Help Housing Office | live Settlement Upgrading Office, same tech (upgrading in place, title, water points, self-rebuilding) | kept as the distinct policy of NEW serviced plots at the city edge (sites and services); text rewritten so it no longer repeats the upgrading office (title, unsourced "invest more" sentence removed) |
| Captive Breeding Centre | core Breeding Program (X) (Ecology) | kept: those are vicinity-bonus husbandry (+4 food), not conservation breeding |
| Open Courseware Studio | core Online University (national wonder, Online civic, col 130) | kept: free course publishing vs a degree-granting national wonder |
| Grid Control Room | core Smart Grid (col 121, +4 prod, Power Lines) | kept, noted: grid dispatch predates the smart grid; its +5 percent line has the Photomask Shop as precedent |
| Flywheel Storage Hall / Ablative Shield Workshop | live Battery Storage Farm / Heat Shield Tile Plant on the same techs | kept, noted: rival technologies of one function, both lighter than the live one |
| Podcast Studio | core Internet Radio Station, same tech | kept: on-demand shows vs a streamed station; lighter |
| Pandemic Preparedness Office | core Centers for Disease Control (national wonder, col 105) | kept: a city office vs the national body |
| Sample Curation Facility | P2K Moon Rock Lab (national lunar collection) | kept: all returned materials (comet dust, asteroid grains), ordinary; its text and ZL's Lunar Sample Laboratory (now the lab that receives loans) do not repeat each other |

No duplicate found for the rest (internet cafe, magnet works, citizen science, technical textiles - distinct from the
core Textile Mill / Textile Manufacturing District, which make clothing - data trust, budget forum, magnetometer, QKD,
LED foundry, water kiosk, adult day centre - the core Day Care Center is child care, the Retirement Home residential -
battery swap, containment laboratory, freight forwarder, parcel lockers).

## 4. Strength against the neighbours

The author's table (notes section 2) holds on re-reading against `neigh_F5.txt` and the core neighbours: every item is
at most its neighbour's weight; no food or population gift; every tag city-local with live precedents. Substitutes
(space production for "space unit production", nuke modifier, preparedness / production for grid safety, no growth)
stand - no closer tag exists.

## 5. Obsolescence and lock-outs

- Charging Hub retires with its gate building (above). Others never obsolete, as most neighbours of their techs.
- Not copied on purpose: the LED Foundry is NOT retired into the EMD (the EMD is buildable from Rapid Prototyping, col
  130, before the foundry's col 136 - a replacement link would make it unbuildable where it belongs); the Podcast
  Studio is not tied to the Internet Radio Station's retirement into High Cultural Enrichment (not a sibling).
- Gates: every `PrereqInCityBuildings` names a building that is never replaced before the item's column (Missile Warning
  Radar, Deliberation Hall, Power Lines, University, the recharging station until Wireless EV Charging); `PrereqOrBuildings`
  lists keep their replacement chains (Computer Network / Packet Exchange; Factory (Microchips) / EMD).

## 6. Facts

All dated claims found in the saved pages (Stardust 15 January 2006, Hayabusa2 December 2020, Outer Space Treaty
1967, Viking 1975 + bioshield, SFnet July 1991, Ivan Pope / ICA 1994, Cyberia 1 September 1994, NdFeB 1984 GM and
Sumitomo + "strongest", Phoenix Zoo 1962 oryx + studbooks, OCW October 2002 + Carnegie Mellon OLI, Galaxy Zoo 2007 /
20-30,000 / 900,000 / 100,000 / 40 million / 175 days, V-2, A-35 / A-135, ABM Treaty 1972, decoys, flywheel 20,000 -
50,000 rpm, Hammersley February 2004 / September 2004, Porto Alegre 1989, kleroteria, Switzerland 1640-1837, British
Columbia / Ontario, Gauss Gottingen 1833, Quebec 1989, BB84 1984, LED 1962, Nakamura 1993 / Nobel 2014, kiosk four taps
/ countries, battery swap 1896 / Hartford 1910-1924, AVCOAT 5026-39 / Orion, BSL-4 suits, London innkeepers early
1800s, parcel lockers Dortmund / Mainz 2001). One change:
- Spacecraft Sterilization Bay: the Viking dry-heat time differs between the saved pages (Viking program: 40 hours;
  Planetary protection: 30 hours) - the text now says "for more than a day".

Living persons named are public figures in their public role (Ivan Pope, Ben Hammersley, Shuji Nakamura, Hiroshi Amano,
Charles Bennett, Gilles Brassard). ASCII, no percent sign, no ':' in names.

## 7. Art

28 rows, every brief gives shape, material and colour; silhouettes differ (cabinet, oven, monitors, magnets, antelope,
camera, laptop, fabric roll, missile, wall map, cylinders, microphones, padlock, hall, drum, hut, fibre boxes, wafer,
booth, half-built house, table, charging posts, raised car, honeycomb shield, warehouse shelves, pressure suit, desk,
locker wall). Nothing to fix.

## 8. Open

Nothing for the coordinator beyond the overlaps kept and noted in section 3.
