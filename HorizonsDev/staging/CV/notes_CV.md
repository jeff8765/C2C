# Batch CV - "the Wing" (flight), round 8 "Crescendo"

Author: `r8-cv`, 2026-11-15. Everything is written by `_work\gen_cv.py` (one table); `_work\verify_cv.py` checks the
generated files. Last runs: `validate_r8.py staging\CV` -> `ERRORS: 0   WARNINGS: 0`; `verify_cv.py` ->
`verify_cv: 14 buildings (NW 1, REG 9, WW 4; 4 for space cities), 7 technologies, 0 problems`.

## What is in the batch

Technologies (plan rows of thread CV, unchanged): Kites (Med, col 48), Aerodynamics (Ind, 70), Airlines (Ato, 85),
Air Traffic Control (Ato, 85), Reusable Launchers (Inf, 98), In-Space Assembly (Nan, 109), Cycler Orbits (Tra, 112).
Direct effects on 2 of 7 (a third allowed): Airlines `iGlobalForeignTradeModifier:10`, Cycler Orbits
`iGlobalTradeModifier:5`.

| building | class | technology | cost | one-line effect |
|---|---|---|---|---|
| Kite Maker's Workshop | REG, Earth | Kites | 368 | +1 happy, +1 culture, +2 tourism; needs Paper, Silk Fibers or Cloth |
| Wind Tunnel | REG, Earth | Aerodynamics | 870 | +3 research, 1 Engineer slot, +10 percent aircraft production, +3 education; University or Engineering School; never obsolete |
| Gliding Club | REG, Earth | Aerodynamics | 870 | +1 happy, +2 culture, +2 XP for aircraft built here, +2 tourism |
| Lilienthal's Flying Hill | WW, Earth | Aerodynamics | 5220 | +4 research, +3 culture (doubles), Great Engineer 2, every Gliding Club +1 happy; pop 6 + Gliding Club or Wind Tunnel |
| Air Mail Service | REG, Earth | Airlines | 1685 | +1 trade route, +3 gold, +2 espionage; any airfield |
| Croydon Airport | WW, Earth | Airlines | 10110 | +2 trade routes, +3 culture (doubles), every Airport / Commercial Airport +2 gold, Great Merchant 2; pop 10 + Airport or Commercial Airport |
| Aerodrome Control Tower | REG, Earth | Air Traffic Control | 1685 | +10 percent trade route yield, +1 airlift, +2 air unit capacity; any airfield; never obsolete |
| Tempelhof Airport | WW, Earth | Air Traffic Control | 10110 | +3 airlift, 20 percent food kept, +3 culture (doubles), Great Statesman 2; pop 12 + Aerodrome Control Tower |
| Royal Aeronautical Society (`BUILDING_HZ_CAPSTONE_WING`) | NW capstone, Earth | Air Traffic Control | 3370 | every Wind Tunnel +2 research, every Aerodrome Control Tower +2 gold; +5 research, +2 culture, +10 education, +2 XP aircraft, Great Scientist 2, Tradition of the Wing; needs 3 Wind Tunnels + 2 Aerodrome Control Towers |
| Booster Landing Zone | REG, Earth | Reusable Launchers | 2985 | +20 percent production of 8 Earth-built space units (satellite, shuttle, probe, heavy rocket, solar-sail worker, cislunar / lunar / planetary settler), +3 gold; launch site or Commercial Spaceport |
| Orbital Propellant Depot | REG, cislunar | Reusable Launchers | 2985 | +10 production, +10 gold, spacecraft heal +10 here |
| Robotic Assembly Bay | REG, cislunar + Solar System | In-Space Assembly | 4655 | +15 production, +10 percent production, 1 Engineer slot |
| Canadarm | WW, cislunar | In-Space Assembly | 27930 | +40 production, +15 percent production, +0.2 production per citizen, +15 culture, Great Engineer 3; Robotic Assembly Bay in the city |
| Cycler Taxi Port | REG, cislunar + Solar System | Cycler Orbits | 5255 | +15 gold, +0.1 gold per citizen, +15 percent trade route yield |

Quotas (guide 4.1, T = 7): 9 ordinary (one or more on every technology), 4 World Wonders, 1 National Wonder (the
capstone; no second NW - the obvious candidate, ICAO, is an international body and belongs to CD by 4.6). Units: none
(see below). Space buildings: 4 (one on each late technology plus the Canadarm), all `iHurryCostModifier 10000`, costs
by the table at the plan's cost_col (R8-B13), not the old "ends in 55" style.

## Decisions

* **Capstone** = Royal Aeronautical Society (founded 1866 as the Aeronautical Society of Great Britain; the oldest
  aeronautical society; it sponsored the first wind tunnel). On Air Traffic Control (4th of 7, the middle of the
  thread). Requires 3 Wind Tunnels + 2 Aerodrome Control Towers, both never obsolete; strengthens exactly those two
  (`GlobalBuildingExtraCommerces`). No ObsoleteTech, `bNeverCapture`, Earth only, no `bForceNoPrereqScaling` (as TK).
  Tradition block exactly as `staging\NT\capstone_tag_NT.md`, placed immediately before `<MapCategoryTypes>`, behind
  `USE_TRADITION = True`. NT's row: Tradition of the Wing, +5 evasion, aircraft combats - so the capstone also gives
  +2 air XP in its city, to make it the city where a player trains aircraft. It is buildable in every later era (no
  obsolescence anywhere in its chain), as the Voyage's first station needs.
* **Which airports exist** (searched before naming): Airfield, Airport, Commercial Airport, Military Airbase, Aerospace
  Complex, Aerotropolis, Flight School, Test Pilot Institute, Fire Hangar, Kitty Hawk (HT), Montgolfier Workshop (HR),
  Balloon Field (HR), Zeppelin Works and Airship Mooring Mast (HT), Seaplane Base and Cradle of Naval Aviation (HT),
  Museum of Flight (HL), MA Accademia Aeronautica, Commercial Spaceport, Spaceport America (HN), Vehicle Assembly
  Building (HT), Baikonur Cosmodrome, National Aerospace Agency, Launch Licensing Office (TJ), Cycler Berth, Mars
  Cycler, The Aldrin Cyclers (OW), many cislunar docks and yards. None of mine repeats one of them; the two airport
  wonders are the airport of the first airline age (Croydon) and of the airlift (Tempelhof).
* **"Control Tower"** is taken in spirit by "Skyroad Control Tower"; the building is named "Aerodrome Control
  Tower", the term used for Croydon's first tower.
* **The airfield list** for the Air Mail Service and the Control Tower names all five live airfields
  (Airport, Commercial Airport, Airfield, Military Airbase, Aerospace Complex): the Airport and Airfield are replaced
  later, and an OR list over the whole chain never strands a city.
* **Booster Landing Zone** works through `UnitProductionModifiers` (the shape the Vehicle Assembly Building uses) on
  the eight space units an Earth city can build (all list `MAPCATEGORY_EARTH` in `P2K_CIV4UnitInfos.xml`); 20 percent,
  where the VAB wonder gives 10.
* **Canadarm** is a near-Earth (cislunar) wonder: the real arm worked in low orbit. Its text tells the true history
  and calls the wonder "that line of arms grown to the scale of an orbital shipyard"; nothing invented is claimed as
  built.
* **No units.** The machines of flight are all in the mod (Air Freighter, Aircraft Settler, Heavy Rocket, Space
  Shuttle, the air lines); an airliner or a taxi as a unit would be a transport the AI never uses, and the unit
  batches MC / MD / MS own the air and space steps.
* **No specialists, no Preparedness**: the Wing is not among the threads of guide 3 items 3 and 4.
* **Tag check**: every tag is used by live buildings at least twice (`YieldPerPopChanges`, `CommercePerPopChanges`
  by the orbital batches); `iFoodKept` 20 is inside the live range (-10 to 30).

## Re-home proposals (`rehome_CV.tsv`)

`tools\rehome_check.py` does not know the round-8 plan: for any `TECH_HZ_*` of round 8 it answers "unknown
technology ... VERDICT: cannot be answered". **Tool gap - reported to main.** I checked each row instead against a
LIVE technology at the same cost column (the tool measures in frozen cost columns, so the verdict carries over):

| building | from | to | proxy | verdict |
|---|---|---|---|---|
| The Aldrin Cyclers (WW, round 3 OW) | Planetary Economics (108) | Cycler Orbits (112) | Hypermagnetics (112) | SAFE-LATER (nothing stranded) |
| Mars Cycler (NW, P2K) | Planetary Trade (111) | Cycler Orbits (112) | Hypermagnetics | SAFE-LATER (nothing stranded); its free Martian effect building stays on Planetary Trade |
| Cycler Berth (FB9) | Fusion Spacecraft (126) | Cycler Orbits (112) | Hypermagnetics | SAFE-EARLIER |
| Cislunar Truss Assembly Yards (FB4) | Megastructure Engineering (113) | In-Space Assembly (109) | Personal Robots (109) | SAFE-EARLIER |

Considered and not proposed: Commercial Airport onto Airlines (would make a core building 7 columns later and turn
the Airport's replacement chain round), Cislunar Orbital Drydock onto In-Space Assembly (SAFE-LATER by 1, but a
drydock is ship-building, not the subject), Megastructure Assembly Yards (subject = Orbital Megastructures). The
Aldrin Cyclers is a pack building (round 3): no other round-8 batch named it in its plan as far as I can see; the
coordinator decides. Cycler Orbits' own building (Cycler Taxi Port) is built NEXT to the re-homed cycler content, not
instead of it.

## Quotations (all checked; author and work in `techs_CV.tsv`)

* Kites - "Gongshuzi constructed a bird from bamboo and wood and when it was completed he flew it. It stayed up for
  three days." - Mozi, ch. 49 (Lu Wen) para. 21, Chinese 公輸子削竹木以為鵲，成而飛之，三日不下; English as given by
  Wikipedia "Lu Ban" from the ctext.org Mozi (Mei translation); the editorial "[in the air]" left out (no brackets).
* Aerodynamics - George Cayley, "On Aerial Navigation", Nicholson's Journal 24 (1809); transcription
  invention.psychology.msstate.edu/i/Cayley/CayleyP1.html (the source prints "viz. To make"; lower-cased as the
  sentence is usually quoted).
* Airlines - Convention on International Civil Aviation, Chicago, 7 December 1944, preamble, first clause
  (en.wikisource.org "Convention on International Civil Aviation"); "WHEREAS" and the rest of the clause left out,
  marked with ellipses.
* Air Traffic Control - Federal Aviation Act of 1958, long title (Wikipedia "Federal Aviation Act of 1958"); signed
  23 August 1958.
* Reusable Launchers - Richard Nixon, statement announcing the Space Shuttle, 5 January 1972 (presidency.ucsb.edu).
* In-Space Assembly - Ronald Reagan, State of the Union, 25 January 1984 (reaganlibrary.gov).
* Cycler Orbits - Konstantin Tsiolkovsky, 1912 (Aeronautics in Our Time), English from Beyond the Planet Earth
  (Wikiquote); his epitaph. Not used elsewhere in the game (the live Tech text uses his "cradle" line; checked).
  O'Neill's "right place" line was considered and dropped: TO uses it.

## Sources of the facts (fetched 2026-11-15; Wikipedia unless named)

* Kites: "Kite" (Mozi and Lu Ban, Han paper, 549 rescue message, Tang flutes, Polynesia, Marco Polo, sailors from Japan
  and Malaysia, Franklin 1752); "Lu Ban" (Mozi 49.21); Wilson and Melvill 1749: Wikipedia "Alexander Wilson
  (astronomer)", Guinness "First kite measurements of weather" (search results). The siege of 549 is NOT named
  (Taicheng could not be confirmed on a fetched page) - the text says "a besieged city".
* Kite Maker's Workshop: "Fighter kite" (manja, Makar Sankranti, Vasant Panchami, Basant in Lahore, Shakrain in Dhaka,
  chula and pakpao, Nagasaki hata and Dutch traders); "Weifang" (Yangjiabu kites and New Year prints, festival every
  April since 1984).
* Aerodynamics, Wind Tunnel: "George Cayley" (1799 concept, whirling arm, On Aerial Navigation 1809-10, Brompton Dale
  1853), "Wind tunnel" (Robins, Cayley, Wenham and Browning 1871, Tsiolkovsky 1897, Wrights 1901, Eiffel Champ de Mars
  1909 and about 4,000 tests by 1912, later uses), "Francis Herbert Wenham" (high aspect ratio result).
* Gliding Club: "Wasserkuppe" (Versailles, Ursinus 1920 contests, clubhouse 1924, Martens 1922 and first glider school,
  museum 1970).
* Lilienthal's Flying Hill: "Otto Lilienthal" (born Anklam 1848, brother Gustav, 1889 book, 2,000+ flights from 1891,
  250 m, at least nine standard gliders sold, the hill 1894 about 15 m, photographs in the press, Wrights' credit,
  fall 9 August 1896 at Rhinow, died next day in Berlin, memorial 1932 by Fritz Freymueller).
* Airlines, Air Mail Service: "Airline" (DELAG 16 Nov 1909 / June 1910, AT and T London-Paris 25 Aug 1919, KLM first
  flew 1920, Imperial Airways 1924), "Airmail" (Pequet 18 Feb 1911, 6,500 letters, 13 km; US 15 May 1918
  Washington-Philadelphia-New York; Latecoere 25 Dec 1918 Toulouse-Barcelona, Casablanca 1919; stamps from 1917;
  85 percent of US domestic airline revenue from mail in 1931), "Chicago Convention" (7 Dec 1944).
* Croydon Airport: "Croydon Airport" (29 March 1920, Beddington and Waddon, tower 25 Feb 1920 15 ft with windows on
  four sides, Imperial Airways base 31 March 1924, terminal 1928 first purpose-designed, Lindbergh 1927 crowd over
  100,000, Amy Johnson 5 May 1930, last flight 30 Sept 1959, Airport House, visitor centre, Heron outside).
* Air Traffic Control, Control Tower: "Air traffic control" (Croydon 1920, Cleveland 1930, Newark 1935, radar 1950s,
  FAA 1958), "Mayday" (Mockford, Croydon, Feb 1923, m'aider), "Archie League" (1929, flags, wheelbarrow and umbrella),
  "1956 Grand Canyon mid-air collision" (30 June 1956, 128 dead, uncontrolled airspace), "Federal Aviation Act of 1958".
* Tempelhof Airport: "Berlin Tempelhof Airport" (8 Oct 1923, Luft Hansa 6 Jan 1926, terminal 1936-41 by Sagebiel,
  1.2 km quadrant, airlift centre, closed 30 Oct 2008, Tempelhofer Feld); "Berlin Blockade" (26 June 1948 - 30 Sept
  1949, 278,228 flights, 2,334,374 tons, Easter 15-16 April 1949 1,383 flights 12,941 tons without accident, Tunner's
  three-minute interval); "William H. Tunner".
* Royal Aeronautical Society: "Royal Aeronautical Society" (January 1866, founders Argyll, Glaisher, Wenham, Brearey;
  Crystal Palace 1868; wind tunnel sponsored 1870-71; Aeronautical Journal from 1897; Royal 1918; 4 Hamilton Place;
  oldest aeronautical society), "Francis Herbert Wenham" (paper at the inaugural meeting 1866). The RAF's founding
  year 1918 is general knowledge (1 April 1918).
* Reusable Launchers, Booster Landing Zone: "Reusable launch vehicle" (Shuttle 1981 reused orbiter, SRBs and engines;
  Buran 1988; DC-X; New Shepard 23 Nov 2015; Falcon 9 21 Dec 2015; reflight 30 March 2017), "Falcon 9 flight 20"
  (Landing Zone 1 near the launch site, eleven Orbcomm satellites), "Space Shuttle Solid Rocket Booster" (parachutes,
  Atlantic, towed back, over 5,000 parts refurbished per flight). DC-X "1990s" and its four legs / droneships are
  general knowledge.
* Orbital Propellant Depot: "Propellant depot" (mid-1960s proposals, Orbital Express April 2007, Robotic Refueling
  Mission 2011-2013, Starship intravehicle transfer 2024, boil-off control).
* In-Space Assembly, Robotic Assembly Bay, Canadarm: "Assembly of the International Space Station" (Zarya 20 Nov 1998,
  Unity STS-88 two weeks later, 40+ assembly flights of which 36 Shuttle, US segment completed 2011, about 410,000
  kg, Z1 / P6 truss), "Mobile Servicing System" (Canadarm2 April 2001, 17.6 m, inchworm, berthing Dragon, Cygnus,
  HTV; Dextre 11 March 2008), "Japanese Experiment Module" (10 m arm, small fine arm, 2008), "European Robotic Arm"
  (21 July 2021 with Nauka), "Canadarm" (1975 MOU, name 11 Feb 1981 Toronto, 15.2 m, STS-2 1981, five arms, one
  lost with Challenger, 90 missions to STS-135 July 2011, satellites deployed and retrieved, station assembly,
  five-dollar note since 7 Nov 2013).
* Cycler Orbits, Cycler Taxi Port: "Mars cycler" (Hollister 1969 Earth-Venus, Aldrin 1985, 146 days, synodic 2.135
  years, taxis, castles, Byrnes-Longuski-Aldrin 1993, Niehoff VISIT), "Cycler". James Longuski's affiliation
  (Purdue) is left out of the text (not on a fetched page).
* Great people (gp_names_CV.tsv): each from its Wikipedia biography (Zhukovsky 1847-1921 TsAGI Dec 1918; Prandtl
  1875-1953 boundary layer 1904; von Karman 1881-1963 JPL 1944; Junkers 1859-1935 J 1 1915 F 13 1919; Whittle
  1907-1996 patent 1930; Plesman 1889-1953 KLM founded 7 Oct 1919, its first director; Latecoere 1883-1943; Trippe
  1899-1981; Tunner 1906-1983; Glaisher 1809-1903 founding member 1866; Wenham 1824-1908; Melvill 1726-1753).
  None is in the game's great-person names (checked in names_existing_r8.tsv).

## Coordinator's answers (2026-11-15)

* Re-homes of The Aldrin Cyclers and the Cycler Berth: yes, once the round-8 re-home tool confirms them; they stay
  proposals in `rehome_CV.tsv` until then.
* "Canadarm" stays as the wonder's name.
* Reviewer: `r8-rev-threads-2`.

## Doubts and open points

* The web-search budget of the session ran out early; every fact above was then fetched from a reference page
  directly. Two plan-note details were NOT confirmed and are therefore not in the texts: the siege of Taicheng by
  name, and Wenham's tunnel being steam-driven.
* Canadarm as a wonder name: a real machine's informal name (Canadian Space Agency), not a brand. If the coordinator
  reads it as a brand, "The Shuttle Arm" would do.
* Booster Landing Zone's units: if a later batch adds new Earth-built launch units they are not covered.
* The `UnitProductionModifiers` list repeats eight units; if the validator later counts a list of eight as one use,
  nothing changes.
* For the reviewer: the Air Traffic Control pedia and the Croydon pedia both mention the 1920 tower (two angles on one
  fact, deliberately).

## Files

`Modules\Horizons\Horizons_CV_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_CV_CIV4GameText.xml`,
`techs_CV.tsv`, `art_CV.tsv` (7 tech icons, 14 building icons, 5 splashes), `rehome_CV.tsv`, `gp_names_CV.tsv`
(12), `hints_CV.json` (2), `_work\gen_cv.py`, `_work\verify_cv.py`, this file.
