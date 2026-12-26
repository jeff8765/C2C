# Batch NP - thread "the Blue Helmet" (round 14 "Cavalcade", author r14-th6, 2026-12-05)

Generator `_work\gen_np.py` (+ `_work\emit_r14t.py`, same writer as JS / NM; `_work\_fix1.py` = the one-off text
corrections after the fact check, already applied). Output: `Modules\Horizons\Horizons_NP_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_NP_CIV4GameText.xml`, `techs_NP.tsv`, `_work\art_NP.tsv`. Checks 2026-12-05:
`validate_r14.py` `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` 0 PRICE / WEAK; `names_r14.py --batch NP` 0 clashes
(13 names claimed). Coverage check: the two plan wonder rows are absent BY DESIGN (renamed, below); all else present.

## 1. The list (all Atomic, cost_col 85: ordinary 1,685, NW 3,370, WW 10,110)

| Type | name | kind | technology | gates | effect |
|---|---|---|---|---|---|
| BUILDING_HZ_TRUCE_OBSERVERS_POST | Truce Observers' Post | REG | Peacekeeping | - | +1 gold, +1 culture, +3 espionage, -10 pct war weariness; ReplacementBuildings Monitoring Centre |
| BUILDING_HZ_PEACEKEEPERS_BARRACKS | Peacekeepers' Barracks | REG | Peacekeeping | - | +2 prod, +3 XP, +1 happy |
| BUILDING_HZ_MIXED_ARMISTICE_COMMISSION | Mixed Armistice Commission | REG | Peacekeeping | - | +3 culture, -20 pct war weariness |
| BUILDING_HZ_BUFFER_ZONE_HEADQUARTERS | Buffer Zone Headquarters | REG | Peacekeeping | - | +2 happy, +2 culture, crime -5/turn |
| BUILDING_HZ_JERUSALEM_TRUCE_SUPERVISION | Jerusalem Truce Supervision | WW | Peacekeeping | pop 10, Truce Observers' Post or Monitoring Centre | +4 prod, +6 gold, +8 culture, +8 esp, +3 happy, -25 pct war weariness, +25 espionage defence, every Truce Observers' Post +2 culture, Great Statesman 3, nuke immune |
| BUILDING_HZ_DISARMAMENT_DEPOT | Disarmament Depot | REG | Peacebuilding | - | +2 prod, +1 happy, crime -15/turn |
| BUILDING_HZ_TRANSITIONAL_ADMINISTRATION_OFFICE | Transitional Administration Office | REG | Peacebuilding | - | +3 gold, +1 research, -10 pct maintenance, crime -5/turn |
| BUILDING_HZ_TRUTH_COMMISSION | Truth Commission | REG | Peacebuilding | - | +4 culture, +2 happy |
| BUILDING_HZ_MONITORING_CENTRE | Monitoring Centre | REG | Peacebuilding | power | +2 gold, +1 research, +1 culture, +5 esp, -15 pct war weariness, +4 espionage defence |
| BUILDING_HZ_NAMIBIA_TRANSITION_MISSION | Namibia Transition Mission | WW | Peacebuilding | pop 10, Truth Commission or Transitional Administration Office | +8 gold, +6 research, +10 culture, +20 pct culture, +3 happy, every Truth Commission +2 culture, Great Statesman 3, tourism 3, nuke immune |
| BUILDING_HZ_CAPSTONE_BLUE_HELMET | Peacekeeping Training Centre | NW capstone | Peacebuilding | 2 Peacekeepers' Barracks + 2 Mixed Armistice Commissions, bForceNoPrereqScaling | +3 XP; every Barracks / Depot +1 gold, every Commission / Buffer HQ / Truth Commission +1 culture; Great Statesman 1 |
| BUILDING_HZ_DEMINING_CENTRE | Demining Centre | REG | Humanitarian Demining | - | +4 prod, +3 gold, +1 health |
| BUILDING_HZ_MINE_DETECTION_KENNEL | Mine Detection Kennel | REG | Humanitarian Demining | Demining Centre | +1 gold, +2 research, +2 health |

Chain: Truce Observers' Post -> Monitoring Centre (ReplacementBuildings; same era, no ObsoleteTech). The Jerusalem
gate lists both. Capstone prerequisites are never replaced.

## 2. Numbers

- Jerusalem Truce Supervision 59.2 vs Atomic target 53.0 (1.12 x); Namibia Transition Mission 61.2 vs 53.0 (1.15 x).
- Capstone: investment = own 3,370 (ordinary prerequisites), target 26.5, value 28.0 (1.06 x). Decision 23 / 25
  (counting copies: inv 10,110, bar 79.5): ratio 0.35 - left for the ONE capstone pass, as decision 23 says.
- War weariness / espionage defence values inside the live range (Regular buildings: iWarWearinessModifier -5..-25,
  iEspionageDefense 1-5). Crime as per-turn PropertyManipulators -5 / -15 (local).
- Empire-wide: only GlobalBuildingExtraCommerces on own buildings (round 11 RK precedent). No food, no population.
- Plan phrases without a live tag, not used: "+diplomacy", "conquered cities settle faster" (iOccupationTimeModifier
  exists but its live use is ambiguous - not used), "pillaged plots recover", "+food" (no food gifts), "small upkeep".

## 3. Plan rows changed - FOR THE COORDINATOR

- `BUILDING_HZ_UNTSO_OBSERVER_MISSION` "UNTSO Observer Mission" -> `BUILDING_HZ_JERUSALEM_TRUCE_SUPERVISION`
  "Jerusalem Truce Supervision": UNTSO is a living organisation (rule 7; the team lead's brief: practice or place).
  Named for the practice and the place of its headquarters since 7 October 1948.
- `BUILDING_HZ_UNTAG_NAMIBIA_MISSION` "UNTAG Namibia Mission" -> `BUILDING_HZ_NAMIBIA_TRANSITION_MISSION` "Namibia
  Transition Mission": UNTAG ended in 1990, but its name is the acronym of a living organisation; named for the
  practice and the place. `plan\wonders_taken_by_threads.tsv` / `thread_buildings_r14.tsv` still carry the old Types.
- Plan phrase "eight thousand soldiers, police and election staff": not confirmed in the source (initial military
  deployment 4,650; troops from 28 countries; election staff from 25+ states) - the text uses the confirmed figures.
- Both wonders are in their own era (1948, 1989; Atomic): no decision-12 re-homing.

## 4. Sources (fetched 2026-12-05; copies in `_work\src`)

| claim | source |
|---|---|
| UNTSO founded 29 May 1948; Bernadotte's request, 50 guards from Lake Success; first peacekeeping operation; first observers from the US, Belgium, France until 1953; Bernadotte and Serot murdered 17 September 1948; HQ to the former British High Commissioner's headquarters in Jerusalem 7 October 1948; MAC chairmen; Suez 1956, Golan 1967 / 1973; eight OPs abandoned after 1973, most still in place; Sinai OPs; four observers killed by a mine near Beirut, September 1982 | en.wikipedia.org/wiki/United_Nations_Truce_Supervision_Organization |
| Mixed armistice commissions: membership 5 / 7, two or three per party, chairman from UNTSO, complaints investigated | en.wikipedia.org/wiki/Mixed_Armistice_Commissions |
| UNEF: Resolution 1001 of 7 November 1956, Hammarskjold and Pearson, eleven countries offered, first forces in Cairo 15 November, 6,000 by February 1957 | en.wikipedia.org/wiki/United_Nations_Emergency_Force |
| Pearson Nobel Peace Prize 1957 | en.wikipedia.org/wiki/Lester_B._Pearson |
| blue berets / helmets; 35 operations 1988-1998 vs 13 in 1948-78 and none 1978-88; consent-based missions withdraw when consent is lost | en.wikipedia.org/wiki/Peacekeeping |
| peacebuilding coined 1975 by a Norwegian sociologist; popularised by An Agenda for Peace 1992 | en.wikipedia.org/wiki/Peacebuilding |
| An Agenda for Peace 1992, the definition of post-conflict peace-building | en.wikipedia.org/wiki/An_Agenda_for_Peace |
| UNTAG: April 1989 - March 1990; Resolution 435 (1978); D-Day 1 April 1989; Windhoek; Ahtisaari; troops from 28 countries; police monitors; 25+ states' election specialists; ten parties; 350+ polling stations; election November 1989; independence 21 March 1990; mandate revoked 1966; disarmament of 22,000 SWATF and 11,000 citizen forces | en.wikipedia.org/wiki/United_Nations_Transition_Assistance_Group |
| UNTAC 1992-93, Paris accords October 1991, first direct UN administration of an independent state, radio station and jail, elections, canton / disarm / demobilise, Khmer Rouge never disarmed, May 1993 over 4 million voters (about 90 pct) | en.wikipedia.org/wiki/United_Nations_Transitional_Authority_in_Cambodia |
| DDR definition; public bonfires of weapons | en.wikipedia.org/wiki/Disarmament,_demobilization_and_reintegration |
| Truth commissions: Uganda 1974; Argentina 15 December 1983, Nunca Mas delivered 20 September 1984, trial of the juntas | en.wikipedia.org/wiki/Truth_commission |
| South Africa TRC: Act 34 of 1995, hearings from 1996, Tutu, statements, public hearings, amnesty | en.wikipedia.org/wiki/Truth_and_Reconciliation_Commission_(South_Africa) |
| Cyprus buffer zone: line drawn 30 December 1963 by a British general (named in the source; not named in game, decision 19) in green pencil, extended 1974, 180 km, under 20 m to over 7 km wide, Nicosia last divided capital in Europe, about 10,000 residents, Pyla | en.wikipedia.org/wiki/United_Nations_Buffer_Zone_in_Cyprus |
| humanitarian vs military demining; 99.6 pct rule of the 1990s; IMAS; detectors, prodding, dogs, rats and mongooses safely cross minefields, flails and excavators | en.wikipedia.org/wiki/Demining |
| Cambodia: CMAC 1992, 4-6 million mines and UXO estimated, 40,000+ amputees, three decades of war, cleared fields signed | en.wikipedia.org/wiki/Land_mines_in_Cambodia |
| Ottawa Convention 1997, concluded in Oslo 18 September 1997, 162 states by August 2025, GA resolution 49/75 D (1994) text | en.wikipedia.org/wiki/Ottawa_Treaty |
| pouched rats: project from 1997 (Belgian), moved to Sokoine University of Agriculture, Morogoro, Tanzania in 2000; dogs in thick vegetation; TB detection | en.wikipedia.org/wiki/APOPO (the organisation is not named in game) |
| Pearson Peacekeeping Centre 1994, Cornwallis Park (former CFB Cornwallis), Nova Scotia; IAPTC founded there 2 July 1995 | en.wikipedia.org/wiki/Pearson_Centre |
| Ghana centre: established 1998, operations 2002, first full annual cycle March 2004, ECOWAS centre of excellence | en.wikipedia.org/wiki/Kofi_Annan_International_Peacekeeping_Training_Centre (not named in game) |

Quotes: Peacekeeping - UN Charter, Preamble (1945), verbatim from www.un.org/en/about-us/un-charter/preamble.
Peacebuilding - An Agenda for Peace (1992), definition as printed in the Wikipedia article (primary A/47/277 not
fetched: UNVERIFIED against the UN document itself; would be settled by the UN digital library copy). Humanitarian
Demining - GA resolution 49/75 D (1994) as printed in the Wikipedia article (same caveat).

## 5. Unsure / for the coordinator

- Quotes for Peacebuilding and Humanitarian Demining are second-hand (decision 20: the reviewer verifies or replaces).
- The two wonder renames (section 3) - accept or give other names; the plan tables keep the old Types.
- `UNIT_GREAT_STATESMAN` as the great-person type of both wonders and the capstone (diplomacy has no building tag).
- No living organisation is named in any item; texts name the UN, UNTSO's history, the TRC etc. only as history.
