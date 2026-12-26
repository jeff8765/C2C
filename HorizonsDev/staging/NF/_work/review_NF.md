# Review of batch NF "the Long Flight" (reviewer r14-rev-t1, 2026-12-05/06)

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_nf.py` own checks | 0 failures | 0 failures |
| `names_r14.py --batch NF` | 0 clashes | 0 clashes |
| `validate_r14.py` | ERRORS: 0  WARNINGS: 0 | ERRORS: 0  WARNINGS: 0 |
| `cost_r14.py check` | 0 PRICE / WEAK; CAPSTONE-LOW (inclusive bar, counting copies 0.40) | same - left for the capstone pass (decision 23) |

## 2. Against the plan

All 13 plan rows present under their plan names; the four technology rows (111, 112, 171, 183) are the plan's, texts
only. Homes: planned techs, columns >= 111. Wonders on their thread techs (Johnsville 1950, IBMP 1963: Atomic, right
era). Capstone "Institute of Aerospace Medicine" is a generic institution (not one dated house), so decision 17 does
not move it. Plan effects with no honest tag (cheaper spacecraft, stable stations, fewer pilots lost) replaced by
research / health / doctor / culture lines - accepted. IBMP as a wonder name: decision 22 says it stays.

## 3. Facts and quotes (pages fetched by the reviewer)

Confirmed: W "John Stapp" (29th and last ride, Holloman, 10 December 1954, 632 mph, 46.2 g, NHTSA 1967); W "Valeri
Polyakov" (437 days, TM-18 / TM-20, Yegorov Voskhod 1 1964; died 2022) and RocketSTEM 9 February 2015 ("We can fly to
Mars." said on 22 March 1995 after the 437-day stay - Wikipedia's own text puts it after the 1989 return, its cited
source after 1995); W "USAFSAM" (19 January 1918, Hazelhurst Field, Mineola, small decompression chamber); W "Flight
surgeon" (Lyster, Isaac H. Jones, "Care of the Flier" June 1918); W "G-suit" (Franks, Banting and Best, Toronto 1941;
807 Squadron FAA 1942); W "Space medicine" / "Hubertus Strughold" (term 1948; 1949 director of the Department of Space
Medicine at SAM Randolph; Dachau link; honours withdrawn; Laika 3 November 1957); Air and Space "The G Machine" (by July
1950, 50-foot arm, world's largest, ceased 1996, "rite of passage" for Mercury / Gemini / Apollo, Glenn); W "NAWC
Warminster" (building refurbished as museum, offices, theatre); W "Institute of Biomedical Problems" (1963, Moscow,
Russian Academy of Sciences); W "MARS-500" (2007-2011, 3 June 2010 - 4 November 2011, 520 days, up to 25 minutes);
W "NASA Space Radiation Laboratory" (summer 2003; one third of DNA per year); Europe PMC abstract of the Dsup paper
(suppresses X-ray DNA damage by about 40 percent; "tardigrades could be a bountiful source of new protection genes and
mechanisms"); W "Dsup" (1,000 times); nasa.gov NIAC pages (2013 Phase I, 5-7 t for 4-6 crew vs 20-50 t; 2016 Phase II
"validation studies ... effects of prolonged hypothermia"); W "Hypobaric chamber" (masks off, learn own symptoms).
Macbeth II.2 wording standard.

Changed:
- **Aviation Medicine quote**: Stapp's Law has no work and no dated print -> honest epigraph from a primary document,
  the 1918 *Manual of the Medical Research Laboratory* (War Department, Air Service; archive.org scan text): "The flier
  himself may not be conscious of the symptoms when they first appear."
- Aviation Medicine pedia: "In the first year ... British and French figures put about nine accidents in ten down to
  human failure" -> the manual's own statement (British estimate: 90 in 100 fliers lost to the pilot's physical
  condition, 8 to the machine, under 2 to bullets). Flight Surgeon's Office pedia: the unsourced "death rate among its
  flying cadets ... British and French" -> "had learned from the British that most of the fliers lost were lost to their
  own physical condition".
- Polyakov quote source line now cites the RocketSTEM article with the date 22 March 1995.
- Dsup quote attribution "Hashimoto and colleagues" -> "Nature Communications, 2016" (decision 19: no living person).
- Johnsville: "up to forty-two times" -> "some forty times" (Warminster page 42 g, coldwarhistory.org 40 g: sources
  disagree).
- Altitude Chamber: dropped the unsourced list of hypoxia signs (the author marked it UNVERIFIED).
- Synthetic Torpor: "to begin tests of prolonged hypothermia" -> "to begin studies of prolonged hypothermia with medical
  researchers" (the NASA page's wording).

## 4. Text rules

ASCII, no percent sign, no ':' in Descriptions. Strughold told with his record in museum tone. Living persons: none
named in texts now (Stapp, Glenn, Franks, Yegorov, Polyakov, Lyster, Jones, Strughold are dead; the torpor study and the
Dsup team are named by body and year).

## 5. Engine sense and balance

- Atomic REG at 1410: +2-5 research with education / XP / health, matching the cited staged neighbours (+4 research +1
  health). Space: Torpor Ward (Transhuman, 7805) and Radioresistance Clinic (Stellar, 11355) are CISLUNAR +
  SOLAR_SYSTEM, no food, flat health, under round 9's caps (R11-SPACE clean); below live space neighbours such as the
  Mind Containment Vault (+30 research +10 espionage at 6655).
- Chain: Flight Surgeon's Office -> Flight Medicine Clinic by `ReplacementBuildings`; nothing requires the office.
- Wonders 52.7 / 44.3 (1.19 x) and 54.5 / 44.3 (1.23 x), local effects plus `GlobalBuildingExtraCommerces` on own
  buildings.
- Capstone: gate 2 Altitude Chambers + 2 Bed Rest Facilities (never replaced), `bForceNoPrereqScaling`. Strength under
  the decision-25 bar (ratio 0.40): NOT changed here - decision 23 reserves it for the one capstone pass.

## 6. Art

Fixed: two red-cross emblems (Space Medicine tech icon; capstone seal) removed. Three silhouette repeats changed: the
Synthetic Torpor tech icon (now a sleeping ground squirrel; was a glass berth like the Torpor Ward), the
Radioresistance Clinic icon (now a station clinic bay; was the shield ring of the tech icon), the Isolation Study
Module icon (now a cramped six-bunk interior; was a round steel chamber like the Altitude Chamber).

## Open

- Capstone strength (decision 23 pass).
