# Batch ZS - round 14 "Cavalcade", Part III World Wonders, plan rows W4 (Atomic) - r14-wonder-b, 2026-12-05

Generator `_work\gen_zs.py` (one table: ITEMS, T, A, PLACE, PLAN_ROWS; shape of `HZ\staging\PA\_work\gen_pa.py`), own
checks `_work\verify_zs.py`, table of what was made `_work\table_zs.md`, art requests `art_ZS.tsv` (icon + splash per
wonder). Files: `Modules\Horizons\Horizons_ZS_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_ZS_CIV4GameText.xml`.

Checks (2026-12-05): `validate_r14.py` -> `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` -> 10 ok, 0 PRICE / WEAK;
`names_r14.py --batch ZS` -> 0 clashes (10 names claimed for ZS); `verify_zs.py` -> 0 faults (11 plan rows: 10 written,
reserve Ostankino Tower not written; no row listed in `plan\wonders_taken_by_threads.tsv`, which existed at the check).

## The list

| Type | name | technology (col) | iCost | value ratio | one-line effect |
|---|---|---|---|---|---|
| BUILDING_HZ_SYDNEY_HARBOUR_BRIDGE | Sydney Harbour Bridge | TECH_ADVANCED_METALLURGY (98) | 5940 | 1.22 | +1 trade route, +25 percent trade yield, gold 10 (toll), culture 6, +2 happy, Great Engineer 2; coast |
| BUILDING_HZ_CHICAGO_PILE_1 | Chicago Pile-1 | TECH_FISSION (100) | 6480 | 1.24 | research 18 +10 percent, 2 Scientist slots, Great Scientist 3, education 10 |
| BUILDING_HZ_ENIAC | ENIAC | TECH_EARLY_COMPUTING (101) | 6780 | 1.09 | research 12 +15 percent, 2 Scientists, Great Scientist 3, education; siege units built here +4 XP (firing tables) |
| BUILDING_HZ_KARIBA_DAM | Kariba Dam | TECH_HZ_SOIL_MECHANICS (101) | 6780 | 1.19 | bPower, production 14 +15 percent, 2 Engineer slots, air pollution -10, Great Engineer 2; river |
| BUILDING_HZ_NUREMBERG_TRIALS | Nuremberg Trials | TECH_HZ_HUMAN_RIGHTS (104) | 7380 | 1.19 | war weariness -50 here, enemy war weariness +25, +2 happy, culture 10, 2 Lawyer slots, crime -15, Great Statesman 3 |
| BUILDING_HZ_MARACANA_STADIUM | Maracana Stadium | TECH_MODERN_SPORTS (104) | 7380 | 1.10 | +3 happy, culture 15, gold 10, 2 Athlete slots, tourism 15 |
| BUILDING_HZ_PARKES_RADIO_TELESCOPE | Parkes Radio Telescope | TECH_RADIO_ASTRONOMY (105) | 7680 | 1.03 | research 15 +10 percent, 2 Scientists, Great Scientist 3, space production +15, +1 happy |
| BUILDING_HZ_VOSTOK_1 | Vostok 1 | TECH_ASTRONAUTICS (109) | 8850 | 1.04 | culture 20, +2 happy, Great People rate +25, Great Scientist 3, space production +25, tourism 10 |
| BUILDING_HZ_HIROSHIMA_PEACE_MEMORIAL | Hiroshima Peace Memorial | TECH_HZ_WORLD_HERITAGE (114) | 10110 | 1.10 | culture 25, +3 happy, war weariness -10 in every city, Great Artist 3, tourism 20 |
| BUILDING_HZ_ANTARCTIC_TREATY | Antarctic Treaty | TECH_HZ_UPPER_AIR_SOUNDINGS (114) | 10110 | 1.09 | research 30 +10 percent, 3 Scientists, Great Scientist 3, education 15; tundra / permafrost / ice nearby |

All on the plan's live technology (no re-home); all Atomic, columns 98-114; none `bGlobal` or disabled (verify reads
the live TechInfos). Prices = house WW price (`cost_r14.py`). Ratios = model value per 1,000 hammers over the Atomic
median 5.24 (all between 1.03 and 1.24, under the 1.6 cap). Culture wonders carry `CommerceChangeDoubleTimes` 1000 as PA.

## Decisions and departures from the plan row

- Effects are local except one: Hiroshima's `iGlobalWarWearinessModifier` -10. Live precedents of the same era and
  size: BUILDING_HZ_COVENTRY_CATHEDRAL (WW, TECH_HZ_HUMAN_RIGHTS, Atomic, -10) and BUILDING_WORLD_NEWS_NETWORK (WW,
  TECH_MASS_MEDIA, Atomic, -10). `iEnemyWarWearinessModifier` 25 (Nuremberg): precedent BUILDING_HZ_PEACE_PALACE (WW,
  Industrial, 25). `iSpaceProductionModifier` 15 / 25: precedents SETI Program 50, Tanegashima 25 (Atomic WWs).
- Plan effects not taken: Chicago Pile-1 "cheaper nuclear buildings" and ENIAC "free computing building" (the first has
  no building tag of that kind, the second is an empire-wide gift without an Atomic precedent); Nuremberg / Antarctic
  "diplomacy (attitude)" (no building tag); Antarctic "research from polar tiles" (terrain yields are food / production
  / commerce only) - instead a polar vicinity gate (`PrereqOrTerrain` TUNDRA / PERMAFROST / ICE, shape of live core
  entries) and flat research. Kariba: no food from fish (brief: no food gifts).
- ENIAC: siege units +4 experience (`UnitCombatFreeExperiences` UNITCOMBAT_SIEGE) because it was built to compute
  artillery firing tables; not counted by the value model.
- Kariba Dam is close in kind to round 11's Akosombo Dam (PA, Atomic, power + production 12 +15 percent): both are real,
  different dams; Kariba differs by Engineer slots and cleaner air. Reviewer may swap Kariba for the reserve (Ostankino
  Tower) if two African power dams in one era is judged too alike.
- Display names: "Maracana Stadium" (no accent, as the plan); "Vostok 1" (plan's alternative "Vostok 1 Flight" not
  needed: no clash, names tool free).
- Flavours: there is no FLAVOR_HAPPY (live list: CULTURE ESPIONAGE GOLD GROWTH MILITARY PRODUCTION RELIGION SCIENCE).

## Sources (all fetched 2026-12-05 through the Wikipedia API, plain-text extract of the article; copies in the session
scratchpad, not kept). Every date, place, name and number in the texts is from these pages; claims I could not confirm
were dropped or reworded (listed).

| wonder | page | facts used | dropped / reworded |
|---|---|---|---|
| Sydney Harbour Bridge | https://en.wikipedia.org/wiki/Sydney_Harbour_Bridge | Bradfield chief engineer; contract 24 March 1924 to Dorman Long of Middlesbrough; arch halves met 19 August 1930; span 504 m, 134 m high; 52,800 t steel; six million rivets; 16 workers died; opened 19 March 1932, de Groot (New Guard) cut ribbon before Premier Jack Lang; "Coathanger"; widest long-span bridge until Port Mann 2012; road, rail, cycle, foot | - |
| Chicago Pile-1 | https://en.wikipedia.org/wiki/Chicago_Pile-1 | under west stands of Stagg Field; team of about 30 led by Fermi; 45,000 graphite blocks; uranium metal and oxide; no shielding or cooling; 2 December 1942; 49 present; critical at 15:25; 4.5 minutes at about 0.5 W; Compton to James B. Conant, "The Italian navigator has landed in the New World"; moved 1943 to Argonne Forest as CP-2; National Historic Landmark | - |
| ENIAC | https://en.wikipedia.org/wiki/ENIAC | Mauchly proposal August 1942; Ballistic Research Laboratory firing tables; Eckert; Moore School; contract June 1943, "Project PX"; first programmable electronic general-purpose digital computer; ~30 m long, >27 t, 150 kW, ~18,000 tubes; six programmers by name; dedicated 15 February 1946, "Giant Brain"; Aberdeen; retired 2 October 1955 | "learned from wiring diagrams" (unconfirmed) -> "worked out how to set it to its tasks" |
| Kariba Dam | https://en.wikipedia.org/wiki/Kariba_Dam | double-curvature concrete arch, Kariba Gorge, Zambezi; Federation of Rhodesia and Nyasaland; 1955-1959; 128 m x 579 m; 86 workers died; opened by the Queen Mother 17 May 1960; lake 280 km, 185 km3; two power stations (south 1960, north 1976), Copperbelt; ~57,000 Tonga resettled; Operation Noah 1958-1961, ~6,000 large animals | plan's "largest man-made reservoir by volume" not in the page - not claimed; contractor not named (company) |
| Nuremberg Trials | https://en.wikipedia.org/wiki/Nuremberg_trials | IMT of France, USSR, UK, US; Palace of Justice with attached prison; 20 November 1945 - 1 October 1946; 22 defendants, six organisations; crimes against peace, war crimes, crimes against humanity; twelve death sentences; first use of simultaneous interpretation; retroactivity criticism; Nuremberg principles drafted by the ILC 1950; "true beginning of international criminal law" | - |
| Maracana Stadium | https://en.wikipedia.org/wiki/Maracan%C3%A3_Stadium | built for the 1950 World Cup; first stone 2 August 1948; first World Cup match 24 June 1950, unfinished; overtook Hampden Park as largest stadium; 16 July 1950 Uruguay 2-1, official attendance 199,854 (the page also gives 173,850 paying spectators - the official figure is used); Maracanazo; named 1966 after Mario Filho; 2014 final; 2016 Olympic ceremonies; capacity now 73,139 | "beside the Maracana river", "Glasgow" (not on the page) dropped |
| Parkes Radio Telescope | https://en.wikipedia.org/wiki/Parkes_Observatory | 20 km north of Parkes, NSW; 64 m dish completed 1961; E. G. "Taffy" Bowen, CSIRO Radiophysics; Carnegie and Rockefeller paid half; 1962 lunar occultations of 3C 273 -> first quasar optical counterpart; one of the antennas for Apollo 11 TV; more than half of known pulsars; fast radio bursts found in its archival data (2007); NASA copied design for DSN; name Murriyang, home in the stars of Biyaami | "sheep country", "July 1969", "Wiradjuri" (not on the page) dropped |
| Vostok 1 | https://en.wikipedia.org/wiki/Vostok_1 | 12 April 1961, Baikonur; Gagarin; "Poyekhali"; one orbit, max 327 km; 108 minutes; ejected at 7 km, landed by parachute SW of Engels, Saratov region; Korolev; 12 of 24 Soviet launches had failed; 12 April Cosmonautics Day, kept in Russia | Gagarin's rank not stated |
| Hiroshima Peace Memorial | https://en.wikipedia.org/wiki/Hiroshima_Peace_Memorial and https://en.wikipedia.org/wiki/Hiroshima_Peace_Memorial_Park | 8:15, 6 August 1945; hypocentre 600 m up, 150 m to the side; Jan Letzel, completed 1915; everyone inside killed; kept as ruin; "as many as 140,000" (park page; the Dome page says "over 140,000" - the lower wording used); park by Kenzo Tange; cenotaph framing the Dome; museum; Peace Flame lit 1964, until all nuclear bombs are gone; Sadako Sasaki cranes; World Heritage 1996 | plan's "1955" park date not on the pages - not used |
| Antarctic Treaty | https://en.wikipedia.org/wiki/Antarctic_Treaty_System (also the plan's own fetch) | IGY 1957-58, 12 nations, over 55 stations; US (Eisenhower) convened conference; talks in Washington; signed 1 December 1959, in force 23 June 1961; south of 60 S incl. ice shelves; bans military operations, nuclear testing, new claims; freedom of research; on-site inspections; first Cold War arms-control agreement; 58 parties (2024) | radioactive-waste ban not on the extract - not claimed |

## Open for the coordinator / reviewer

- Kariba vs Akosombo likeness (above).
- Antarctic Treaty's polar gate keeps it out of temperate empires; on the Sol map tundra is common, ice / permafrost
  rarer. Remove `terrain` in the table if the gate is judged too narrow (the value does not change).
- Art: 10 icon + 10 splash rows in `art_ZS.tsv` (PA form). No painter module exists for round 14 yet (R14_TOOLS B).
