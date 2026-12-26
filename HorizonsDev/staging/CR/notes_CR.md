# Batch CR - "the Wall" (fortification and defence works), round 8 "Crescendo"

Author `r8-cr`, 2026-11-15. Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in
`_work\gen_cr.py`; the batch's own rules are checked by `_work\verify_cr.py`. Re-run after any change:

    python HZ\staging\CR\_work\gen_cr.py
    python HZ\staging\CR\_work\verify_cr.py
    python HZ\content\r8\tools_wip\validate_r8.py "<absolute path>\HorizonsDev\staging\CR"

State: verify_cr `0 problems` (15 buildings: REG 9, WW 4, NW 2; 3 space; 7 Preparedness sources [2, 2, 5, 5, 5,
10, 10]; Warden slots 2; 7 technologies; 10 re-homes). validate_r8 `ERRORS: 0 WARNINGS: 0`. names_r8 `--batch CR`:
0 clashes. The generator reads `content\r8\TECH_PLAN_R8.tsv` live (costs follow `cost_col`); the checker re-checks
costs and that every pedia names its OR prerequisite and every technology that requires it.

Switches in the generator: `USE_PREPAREDNESS = True` (seven sources, YP block exactly: constant source, no object
type, 2 / 5 / 10, one PropertyManipulators block per building), `USE_TRADITION = True` (the capstone's
`FreePromoTypes` = `PROMOTION_HZ_TRADITION_WALL`, emitted immediately before `MapCategoryTypes`, no condition).
Both switches also show in the module file's header comment; the checker reads them from there.

## Technologies (plan rows; texts in the GameText file; techs_CR.tsv)

| tech | era | cost col | OR prereq (plan) | leads to | advisor | flavours | effect |
|---|---|---|---|---|---|---|---|
| Fortification | Anc | 31 | Monarchy | Road Building | military | military 3, production 4, growth 2 | - |
| Castle Building | Med | 49 | Tournaments | Gunpowder | military | military 3, gold 3, culture 2 | - |
| Bastion Fortification | Ren | 52 | Gunpowder | Colonialism | military | military 3, production 4, science 2 | - |
| Integrated Air Defense | Ato | 85 | Civil Defense (CU) | Stealth | military | military 3, science 3, production 2 | - |
| Missile Defense | Inf | 90 | War Simulations | Railgun, Space Domain Awareness (CH) | military | military 3, science 4, production 2 | - |
| Asteroid Deflection | Inf | 98 | Jovian Exploration | Planetary Defenses | science | science 6, military 2, growth 2 | - |
| Directed-Energy Deflection | Tra | 118 | Photonic Satellites | Planetary Defenses | science | science 6, military 3, production 2 | - |

No direct effects (none of the whitelist is the plain meaning of a defence technology). FLAVOR_MILITARY kept at 3
or below so the AI still trades them. Directed-Energy Deflection changed twice while I wrote (00:05: OR Beamed
Propulsion, leads to Lunar Megastructures, cost_col 119, same cell as DF's Orbital Debris Remediation - reported to
r8-architect; 00:12: back to OR Photonic Satellites, leads to Planetary Defenses, cost_col 118). The texts follow the
00:12 plan; if it moves again, verify_cr names the stale neighbour.

## What I made

Costs are the house table at each technology's cost_col (x1 / x2 / x6). Earth buildings `iHurryCostModifier` 100,
space buildings 10000.

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Siege Granary | ordinary | Fortification | 200 | +10 percent food kept on growth; Preparedness +2 | Grains; any wall of the wall line (Palisade ... Megastrong Alloy Walls) |
| Walls of Uruk | WW | Fortification | 1200 | +2 culture (doubles), +25 percent defence, +1 happiness in every city with Walls or High Walls, Great Engineer 2, tourism 3 | pop 5, Bricks, a stone wall |
| Castellany | ordinary | Castle Building | 380 | +2 gold, +5 percent military production, crime -8; obsolete with Nationalism | Castle, Star Fort or Imperial Fortress |
| Tower of London | WW | Castle Building | 2280 | +3 culture (doubles), +50 percent defence, crime -15, every Castellany +1 gold +1 culture, Great General 2, tourism 4 | pop 7, Castle / Star Fort / Imperial Fortress |
| Frontier Magazine | ordinary | Bastion Fortification | 425 | +15 percent military production, -1 gold | Barracks, Garrison or Military Base |
| Palmanova | WW | Bastion Fortification | 2550 | +3 culture (doubles), +50 percent defence, +25 percent bombard defence, every Star Fort and Imperial Fortress +1 culture, Great Engineer 2, tourism 3 | pop 6, Star Fort or Imperial Fortress |
| Mezieres School of Engineering | NW capstone | Bastion Fortification | 850 | every Siege Granary +1 gold, every Frontier Magazine +2 gold +1 research; +2 research, +2 culture, education 10, Great Engineer 2; Tradition of the Wall | 3 Siege Granaries + 2 Frontier Magazines in the empire (scaled by map size; both never obsolete) |
| Observer Corps Post | ordinary | Integrated Air Defense | 1685 | -10 percent air damage, +1 line of sight, 1 Civil Warden slot, Preparedness +5 | - |
| Sector Operations Room | ordinary | Integrated Air Defense | 1685 | +2 XP air units, +10 percent air production, -10 percent air damage | power; Airfield, Military Airbase or Aerospace Complex (their replacement) |
| Cheyenne Mountain Complex | NW | Integrated Air Defense | 3370 | -25 percent air damage, -50 percent nuclear damage, +10 espionage defence, -10 percent war weariness in all cities, Preparedness +10 | power, Radar Station |
| Missile Warning Radar | ordinary | Missile Defense | 2105 | -15 percent nuclear damage, +2 line of sight, Preparedness +2 | power, Radar Station |
| Impact Warning Office | ordinary | Asteroid Deflection | 2985 | +3 research, 1 Civil Warden slot, Preparedness +5 | - |
| Kinetic Impactor Yard | ordinary, space (cislunar, deep space) | Asteroid Deflection | 2985 | +3 production, +20 percent defence, Preparedness +5 | - |
| Laser Ablation Station | ordinary, space (cislunar, lunar, deep space) | Directed-Energy Deflection | 6655 | +30 percent defence, +20 percent bombard defence, +2 line of sight, Preparedness +10 | - |
| DE-STAR Array | WW, space (cislunar) | Directed-Energy Deflection | 39930 | +30 research, +50 percent defence, every Laser Ablation Station +4 research, Great Scientist 3 | - |

Quotas (guide 4.1, T = 7): ordinary round(9.1) = 9 with at least one per technology (met: 1/1/1/2/1/2/1); World
Wonders round(4.2) = 4; National Wonders: the capstone + one famous institution (NORAD's mountain); units 0 (no Wall
technology plainly brings a unit the unit batches do not already own: sappers G38 belong to MB, air and missile
units exist). Space: three buildings (the thread ends in the Transhuman era; guide 4.4 asks for two).

Hooks:
* Capstone `BUILDING_HZ_CAPSTONE_WALL` "Mezieres School of Engineering" on Bastion Fortification (third of seven):
  no ObsoleteTech, no replacement, `bNeverCapture`, requires Siege Granary x3 and Frontier Magazine x2 (both never
  obsolete, their gates - Grains, the wall line, the barracks line - exist to the end of the tree), strengthens
  exactly those two everywhere. It is buildable in every later era, as The Long Vigil (DF) needs.
* Civil Warden (`SPECIALIST_HZ_WARDEN`, YS block): one slot each on the Observer Corps Post (the Royal Observer
  Corps was a civilian volunteer warning service, from 1955 a fallout-warning one) and the Impact Warning Office.
* Preparedness: seven sources - small 2: Siege Granary, Missile Warning Radar; medium 5: Observer Corps Post, Impact
  Warning Office, Kinetic Impactor Yard (space); large 10 (two, the cap): Cheyenne Mountain Complex (National
  Wonder) and Laser Ablation Station (the thread's late city-scale system, with space map categories as YP asked).
  The DE-STAR Array has none (a World Wonder reaches only its own city; three large would break YP's cap).

Envelope checks (live entries read): ordinary buildings against Granary, Watch Tower and Barracks (col 30-33),
Guardhouse, Castle and Castle Keep (col 42-48), Garrison and Star Fort (col 52), Radar Station, Bomb Shelters and
Anti-Missile Batteries (col 77-84), Encrypted Firewall and Automated Defenses (col 89-97), FB8 Debris Sentinel and
FB12 Interceptor Screen (space, col 113-119); wonders against Great Wall, Hadrian's Wall, Krak des Chevaliers,
Venetian Arsenal, Spaceguard, Solar Polar Sentinels; National Wonders against Flak Tower, Sol Defense Command,
Asteroid Deflection System, Military Academy. Where unsure I stayed at or below the comparison.

Decisions:
* Re-homes and new buildings do not share a subject: the Siege Granary is the store behind the wall, not a wall; the
  Castellany is the castle's court and district, not a castle; Palmanova is one fortress town (the re-homed Star Fort
  is the generic bastioned fort); the Impact Warning Office is the civil warning service and the Kinetic Impactor
  Yard the space-city works, beside the re-homed Asteroid Deflection System (an Earth National Wonder) and Spaceguard
  (the world's deflection effort).
* The capstone sits on Bastion Fortification rather than a late technology: Mezieres (1748) is the real academy of
  the craft, and it lets the Wall's guild exist long before the Filters need it.
* Cheyenne Mountain on Integrated Air Defense (NORAD began as air defence, 1957; the complex was accepted in 1966).
* Theme G39 (quartermasters and remounts): taken up in the Frontier Magazine (the commissariat magazines of Le
  Tellier and Louvois). Remount Depot and Ordnance Survey Office not made: no technology of the thread fits remounts
  (Industrial has none), and the Ordnance Survey is a national mapping body (round 7's TC owns the great surveys).
* Strategy texts name the technologies each one leads to; pedias name the OR prerequisite and the dependants
  (checked by verify_cr).

## Re-home proposals (rehome_CR.tsv)

**Tool limit:** `HZ\tools\rehome_check.py` does not know round-8 technologies (it reads only the round-7 plan:
"TECH_HZ_BASTION_FORTIFICATION is not a technology of the game or of the round-7 plan"). Reported to `main`. I ran
every row against a LIVE proxy technology with the same frozen cost column as the new technology, alone and as a
table (`--table`, all rows together). The proxies: Monarchy (31) for Fortification - Fortification really stands just
after Monarchy, so a dependant at column 31 itself would be misjudged, none was named; Tournaments (49) for Castle
Building - again its own prerequisite; Metallurgy (52) for Bastion Fortification; War Simulations (90) for Missile
Defense (its prerequisite); Jovian Exploration (98) for Asteroid Deflection (its prerequisite). Please re-run with the
real technologies once the tool knows TECH_PLAN_R8.tsv.

| type | old | new | rehome_check.py (proxy) |
|---|---|---|---|
| BUILDING_HADRIANS_WALL | Construction (35) | Fortification | SAFE-EARLIER |
| BUILDING_CITY_GATEHOUSE | Siege Warfare (37) | Fortification | SAFE-EARLIER (still waits for High Walls in its own list) |
| BUILDING_WATCH_TOWER | Mathematics (33) | Fortification | SAFE-EARLIER (stays before its replacement, the Guard Tower) |
| BUILDING_CASTLE_KEEP | Feudalism (43) | Castle Building | SAFE-LATER (nothing stranded) |
| BUILDING_MUIDERSLOT_CASTLE | Engineering (42) | Castle Building | SAFE-LATER (nothing stranded) |
| BUILDING_BLARNEY_CASTLE | Chivalry (48) | Castle Building | SAFE-LATER (nothing stranded) |
| BUILDING_STAR_FORT | Metallurgy (52) | Bastion Fortification | SAFE-SAME |
| BUILDING_ANTI_MISSILE_BATTERIES | Guided Weapons (84) | Missile Defense | SAFE-LATER (nothing stranded) |
| BUILDING_ASTEROID_DEFLECTION_SYSTEM | Asteroid Belt Probes (95) | Asteroid Deflection | SAFE-LATER (nothing stranded) |
| BUILDING_HZ_SPACEGUARD (batch FW) | Weaponized Gravity Fields (132, optional) | Asteroid Deflection | SAFE-EARLIER |

TOGETHER (all ten): "nothing waits a column or more longer than today; 3 things become usable earlier than today".

Coordinator's decisions (2026-11-15): Spaceguard keeps its prerequisite and price (no edit to FW); the AA Missile
Defenses project stays on Guided Weapons; the re-homes stay proposals until the round-8 tool confirms them. Reviewer:
`r8-rev-threads-3`. r8-architect confirmed the 00:12 plan (Directed-Energy Deflection at 145,11, OR Photonic
Satellites, required by Planetary Defenses); a pending arrow-repair pass may move its cell, not its neighbours.

Notes for the coordinator (as first reported):
* Spaceguard (FW) keeps `PrereqInCityBuildings` Planetary Defense Command, so after the move it really arrives with
  Planetary Defenses (column 119, which Asteroid Deflection now leads to) - still 13 columns earlier than today and
  off the optional technology. Its iCost (68,130, priced for column 132) would be far above the column-98 World Wonder
  price (17,910); if the coordinator wants it priced and gated for its new home, that is an edit to batch FW (for
  example the in-city prerequisite Impact Warning Office or the re-homed Asteroid Deflection System). I did not touch
  FW.
* FORBIDDEN by the tool (not proposed): Walls, Great Wall of China, Castle, Himeji (named in the mod's Python),
  Citadel and Matsumoto (religious), Edinburgh Castle (palace / capital building). RISKY (not proposed): Earth Wall
  (would arrive after its replacement Walls), Guard Tower (would arrive before the Watch Tower it replaces), Flak Tower
  on Integrated Air Defense (obsolete on arrival: its ObsoleteTech Guided Weapons is column 84), Auto-Cannon Battery
  (after its replacement). SAFE but not proposed: Keep Tower, Moat, Castle Gatehouse, Castle Drawbridge (castle
  parts; they would arrive seven columns after the Castle they belong to, which stays on Engineering), Bombard Tower
  (a gun tower of Gunpowder), Imperial Fortress (it replaces the Star Fort; on the same technology the Star Fort would
  be pointless), Missile Battery (the city's tower line, not missile defence), Chain Home (HT; radar is the subject of
  Radar).
* `PROJECT_AA_MISSILE_DEFENSES` (live, Guided Weapons) is the subject of Missile Defense too, but the re-home tool and
  table take buildings, units and bonuses only. Proposed for the coordinator's judgement, not in the table.

## Quotations (verified against the source named)

* Fortification - The Epic of Gilgamesh, Tablet I, trans. Maureen Gallery Kovacs (1989): "Go up on the wall of Uruk
  and walk around, examine its foundation, inspect its brickwork thoroughly." Verbatim on ancienttexts.org
  (library/mesopotamian/gilgamesh/tab1.htm), which names Kovacs as translator.
* Castle Building - The Anglo-Saxon Chronicle, Peterborough, A.D. 1137, trans. James Ingram (1823), Project Gutenberg
  ebook 657: "for every rich man built his castles, which they held against him: and they filled the land full of
  castles." (first word capitalised in the game).
* Bastion Fortification - Machiavelli, The Prince, chapter XX, trans. W. K. Marriott (Gutenberg ebook 1232): "For this
  reason the best possible fortress is--not to be hated by the people," - used without "For this reason" and without
  the dash (the game text forbids long dashes).
* Integrated Air Defense - Stanley Baldwin, House of Commons, 10 November 1932 (Hansard; The Times 11 November 1932):
  "...that there is no power on earth that can protect him from being bombed. Whatever people may tell him, the bomber
  will always get through." Wording checked on en.wikipedia.org "The bomber will always get through" (which cites
  Hansard and The Times); the opening words "I think it is well also for the man in the street to realise" left out.
* Missile Defense - Ronald Reagan, Address to the Nation on Defense and National Security, 23 March 1983, text of the
  Reagan Presidential Library: "What if free people could live secure in the knowledge that their security did not
  rest upon the threat of instant U.S. retaliation to deter a Soviet attack, that we could intercept and destroy
  strategic ballistic missiles before they reached our own soil or that of our allies?" - shortened with "...".
* Asteroid Deflection - Carl Sagan, Pale Blue Dot (1994), p. 371, as given by en.wikiquote.org "Carl Sagan": "Since,
  in the long run, every planetary society will be endangered by impacts from space, every surviving civilization is
  obliged to become spacefaring" - cut at the dash, "..." added.
* Directed-Energy Deflection - P. Lubin, G. B. Hughes et al., "Directed Energy Missions for Planetary Defense",
  Advances in Space Research (2016), doi 10.1016/j.asr.2016.05.021; first sentence of the abstract on arxiv.org/abs/
  1604.03511: "Directed energy for planetary defense is now a viable option and is superior in many ways to other
  proposed technologies, being able to defend the Earth against all known threats." - cut after "technologies".
  Attributed to Philip Lubin as first author (the paper has 17 authors).

## Sources of the facts

English Wikipedia articles read as source text on 2026-11-15 (cited sources as they show them): Tower of Jericho
(c. 8000 BC, PPNA, 8.5 m, 22 steps, Kenyon 1952-58), Uruk (9 km wall, c. 3000 BC / Jemdet Nasr, King List "built the
walls of Uruk", up to 50,000 people c. 3100 BC, 600 ha c. 2800 BC), Longshan culture (rammed-earth walls in 20 towns in
Shandong, 2600-2000 BC), Tel Dan (mud-brick gate c. 1750 BC, three true arches, oldest complete free-standing mud-brick
arches known as of 2009), Roman roads ("thoroughly military in its aims and spirit"), Castle (9th-10th century, 864
Charles the Bald, Doue-la-Fontaine c. 950, Provence 12 / 30 / 100+, William's 36 castles 1066-1087, guns preferred by
the 1450s, angled bastion c. 1500), Castellan (duties, ban, Macon 980-1030, Bruges, Poland, French Revolution), Masada
(Herod 37-31 BC, storage complex, cisterns about 40,000 m3, siege 73-74, storerooms spared, Yadin found food remains),
Bastion fort (French invasions, spread 1530s-40s, Siena 1544, Vauban and Coehoorn), Fortezza da Basso (Sangallo the
Younger, Alessandro de' Medici, 1534-37), Palmanova (7 October 1593, nine-pointed star, hexagonal square, three gates,
Scamozzi with Savorgnan, first ring 30 years, 1658-90, 1806-13, 1622 pardoned criminals, UNESCO 2017), Fort Jesus
(1593-96, Cairati), Mazagan (1514 citadel, expanded 1541, held until 1769), Vauban (37 new fortresses, over 40 sieges,
1673 memorandum, Ceinture de fer), Louvois (improved his father's magazine system, 200,000 rations a day for up to six
months in 1672-78, portable ovens, succeeded his father 1666), Ecole royale du genie de Mezieres (1748, d'Argenson and
Chastillon, 542 engineers, royal 1776, Metz 1793, suppressed 1794), Gaspard Monge (draughtsman, defilement in two days,
descriptive geometry kept secret), Charles-Augustin de Coulomb (entered 1760, graduated 1761, Fort Bourbon 1764-72),
Lazare Carnot (Mezieres 1771-73), Dowding system (LADA 1917, Daventry 26 February 1935, Fighter Command 6 July 1936,
Biggin Hill trials, filter room, sector controllers, about 90 percent interception), Royal Observer Corps (29 October
1925, unpaid volunteers, Royal April 1941, fallout role 1955, 1,563 posts 1958-68, stand-down 1991 / 1995, Dowding's
words), Lockheed Have Blue (evade radar, first flight 1 December 1977, led to the F-117), Anti-ballistic missile (System
A 4 March 1961, A-35 1971, Safeguard 1975, ABM Treaty 1972 and 100 interceptors, Patriot 1991), Nike Zeus (K6 test 12
December 1962 against an Atlas D at Kwajalein, cancelled 1963), Boeing YAL-1 (11 February 2010), Railgun (SDIO 1984
shifted research goals), Ballistic Missile Early Warning System (sites, Thule IOC 30 September 1960, Fylingdales 17
September 1963, 15-25 minutes, golf balls, UEWR 1989-92, Clear SSPARS 2001), NORAD (12 September 1957), Cheyenne
Mountain Complex (18 May 1961, accepted 1966, fifteen buildings, more than a thousand springs, one inch, 25-ton door,
2008), Tower of London (1078, Gundulf, by 1100, Richard I, Henry III c. 1238, Edward I by 1285, uses, Yeoman Warders
since 1509, UNESCO 1988), Asteroid impact avoidance (Spaceguard Survey 1992, NASA goal 1998, IAWN approved October 2013,
Lu and Love), Double Asteroid Redirection Test (launch 24 November 2021, impact 26 September 2022, 6.6 km/s, 610 kg at
launch, APL, Dimorphos about 160 m, period cut by 32-33 minutes, Hera October 2024), Minor Planet Center (1947,
Cincinnati, Herget, Smithsonian 1978), Planetary Defense Coordination Office (January 2016). Non-Wikipedia: UCSB
Experimental Cosmology Group page "Directed Energy Planetary Defense" (DE-STAR name, phased array of kilowatt-class
lasers powered by photovoltaics, about 3000 K, DE-STARLITE stand-on, Hughes et al. SPIE August 2013); arXiv abstracts
1604.03511, 1601.03690 (phased-array laser in Earth orbit) and 1809.09196 (Starlight and Starshot); the Wikipedia
article "Asteroid impact avoidance" for the array growing to about 1 km and small arrays for debris; the live pedia of
Photonic Satellites (laser-linked satellites) for the neighbour sentence. Great people: dates from their Wikipedia
articles (Gundulf, James of St George, Sangallo, Sanmicheli, Cairati, Scamozzi, Coehoorn, Ashmore, Dowding,
Watson-Watt with his memorandum of 12 February 1935, Herget); Lazare Carnot's 1753-1823 from memory.

## What I am unsure of

* The web-search budget of the session ran out early; everything above was verified by fetching the pages directly.
  Not separately verified: Michel Le Tellier's title "secretary of state for war" (known, not fetched); that the
  Cheyenne Mountain work moved "to a base nearby" (the article says NORAD relocated in 2008 and Peterson manages the
  complex); "the knights who rode in Tournaments were its garrison" and "the angled bastion ... left no ground before
  the wall unseen" (general descriptions); Gary Hughes as co-leader of the DE-STAR group (he is first author of the
  2013 paper and co-author of the 2016 one).
* Re-home verdicts come from proxy technologies (see above).
* Balance: Siege Granary (+10 percent food kept for 200) stacks with the Granary - deliberately the same size as the
  Granary's own; Walls of Uruk gives +1 happiness in every walled city (strong in a wide early empire, fades when
  High Walls obsolete at Rifling); Cheyenne Mountain's -10 percent war weariness everywhere follows Sol Defense
  Command's -10. `PrereqAmountBuildings` of the capstone scales with map size (no `bForceNoPrereqScaling`, as round 7).
* The space buildings' cost follows the cost table (R8-B13), which is cheaper than the FutureBuildings house style
  for the same columns (Kinetic Impactor Yard 2,985; Laser Ablation Station 6,655).
