**Review 2026-11-28 (r11-rev-t5): read `_work/review_LB.md` first - it supersedes the values, the capstone and the doubts below.**

# Batch LB - the Beacon (round 11 "Grandeur", thread of artificial light)

Author `r11-lb`, 2026-11-28. Generator `_work\gen_lb.py` (one table; every XML / tsv / json file is written from it),
checker `_work\verify_lb.py`, fact check `_work\factcheck_LB.md`. Run from `HZ`:

    python staging\LB\_work\gen_lb.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\LB\_work\verify_lb.py     quotas, prices, values, space caps, texts, sources
    python tools\validate_r11.py staging\LB  ERRORS: 0
    python tools\names_r11.py --batch LB     0 clashes

STATUS 2026-11-28: complete and PROVISIONAL. verify_lb 0 problems; names 0 clashes; validate_r11 ERRORS 0 (18
warnings, listed below). The tradition promotion is staged by NA, so the capstone carries its `FreePromoTypes`.

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` held ONE of the seven LB technologies when this batch was written: Street Lighting
(RENAISSANCE, new grid 76, cost_col 60, OR Pleasure Gardens, required by Refining). The other six take a PROVISIONAL
cost_col = the middle cost_col of the live technologies of the draft era (Industrial 67, Atomic 79, Information 92,
Transhuman 115). `weave\plan_by_thread_r11.tsv` and the `.final` marker did not exist. No LB `spare` row was placed
(Argand Lamp, Laser Ranging, Circadian Lighting stay spare; Circadian Lighting's subject is partly carried by the
Habitat Grow-Light Decks / live Habitat Daylight Office).

When the plan is complete: re-run the generator (prices follow), then the verifier (wonder values are judged per
era). The texts name NO neighbour technology cell (THREAD_NOTES 3); the tech strategies name only LB's own items. If
a technology is dropped, the generator stops with a message: move its buildings to the nearest LB technology. If the
plan puts Arc Lighting at the first or last LB position, the capstone must move to a middle technology (verify checks).

## What I made

Two of seven technologies carry a whitelist effect: Street Lighting `iHappiness:1`, Lighthouse Optics
`iGlobalForeignTradeModifier:5` (sea trade by night).

| name | Type | class | technology | effect (one line) |
|---|---|---|---|---|
| Street Lanterns | BUILDING_HZ_STREET_LANTERNS | REG | Street Lighting | +1 happiness, +5 percent gold, crime -6 |
| Lanterns of La Reynie | BUILDING_HZ_LANTERNS_OF_LA_REYNIE | WW | Street Lighting | +3 gold, +4 culture (doubles), +2 happiness, every Street Lanterns +1 happiness (player-wide), crime -20, tourism 3, Great Detective 2; pop 7, Street Lanterns |
| Lighthouse Depot | BUILDING_HZ_LIGHTHOUSE_DEPOT | REG coastal | Lighthouse Optics | +10 percent trade route yield, +2 research |
| Cordouan Lighthouse | BUILDING_HZ_CORDOUAN_LIGHTHOUSE | WW coastal | Lighthouse Optics | +5 culture (doubles); every Lighthouse / Ocean Administration +2 gold, every Lighthouse Depot +1 gold +1 research; tourism 4, Great Engineer 2; pop 8, Lighthouse Depot |
| Arc Light Station | BUILDING_HZ_ARC_LIGHT_STATION | REG | Arc Lighting | +5 percent production, crime -8 |
| Moonlight Towers | BUILDING_HZ_MOONLIGHT_TOWERS | WW | Arc Lighting | +4 culture (doubles), +3 happiness, +10 percent production, every Arc Light Station +1 happiness, crime -25, tourism 3, Great Engineer 2; pop 10, Arc Light Station |
| Lighthouse Board | BUILDING_HZ_CAPSTONE_BEACON | NW capstone | Arc Lighting | every Street Lanterns +1 gold +1 research +1 culture, every Lighthouse Depot +2 gold +1 research, every Arc Light Station +2 gold +1 research; +2 gold +3 research, Great Scientist 2, tradition BEACON; needs 3 Street Lanterns, 2 Lighthouse Depots, 2 Arc Light Stations |
| Neon Sign Works | BUILDING_HZ_NEON_SIGN_WORKS | REG | Gas-Discharge Lamps | +1 happiness, +4 gold, +3 culture, tourism 3; power |
| Laser Cutting Shop | BUILDING_HZ_LASER_CUTTING_SHOP | REG | Laser Machining | +10 percent production, +2 research; power |
| LED Street Lighting | BUILDING_HZ_LED_STREET_LIGHTING | REG | Solid-State Lighting | +1 happiness, -5 percent maintenance, crime -12; power |
| Habitat Grow-Light Decks | BUILDING_HZ_HABITAT_GROW_LIGHT_DECKS | REG orbital | Orbital Reflectors | +3 health, +8 research |
| Reflector Control Center | BUILDING_HZ_REFLECTOR_CONTROL_CENTER | REG orbital | Orbital Reflectors | +1 happiness, +24 gold, +12 research |
| Lunetta | BUILDING_HZ_LUNETTA | WW near-Earth | Orbital Reflectors | +3 happiness, +1 health, +70 gold, +55 culture, tourism 15; every LED Street Lighting +3 gold +1 research +1 culture, every Street Lanterns +2 gold +1 culture, every Reflector Control Center +3 gold +2 research; pop 26, cislunar terrain |

Counts: technologies 7 (Renaissance 1, Industrial 2, Atomic 2, Information 1, Transhuman 1); ordinary 8 (= T + 1; 6
Earth, 2 orbital on the last technology), World Wonders 4 (= round(7 / 2): Renaissance 1, Industrial 2, Transhuman 1,
one per technology), National Wonder 1 (the capstone), units 0. Nothing obsoletes (no XR folding needed). Nothing adds
food or population; the grow-light decks use health (brief: "health or growth percent"; R9-E8 refuses growth percent
in round 11's validator, so health it is).

Values (verify_lb, `wonder_rebalance.value()`, provisional columns): La Reynie 35.5 / need 14.2, Cordouan 40.0 / 26.0,
Moonlight Towers 53.7 / 26.0, Lunetta 207.0 / 194.9, capstone 56.2 / 53.7 (1.5 x Industrial median x investment
6,360 = own 1,540 + 3 x 580 + 2 x 770 + 2 x 770). La Reynie and Moonlight Towers sit well above the median: the
reviewer may trim (e.g. La Reynie's +3 gold, Moonlight's production percent) if the round wants wonders nearer it.

Precedents for the strong lines (THREAD_NOTES 9): Cordouan's per-lighthouse gold follows the live pattern of
GlobalBuildingExtraCommerces on wonders (and the Great Lighthouse / Bell Rock already pay coastal trade routes - so
Cordouan deliberately does NOT add coastal trade routes, unlike the Tower of Hercules issue in decision 10);
Lighthouse Optics' `iGlobalForeignTradeModifier:5` is on the tech whitelist. Lighting buildings' crime lines follow
the live lamp chain (Oil Lamps -4, Gas / Electric / OLED Lamps -5 per turn); ours are -6 / -8 / -12, wonders -20 / -25.
The lamp chain itself (Oil Lamps -> Gas Lamps -> Electric Lamps -> OLED Lamps) is left alone; Street Lanterns /
LED Street Lighting are municipal lighting, not a fifth lamp.

### Space buildings and the round-9 caps (ROUND9_GUIDE 5, by hand; verify_lb checks them)

Transhuman caps (commerce 60 / production 15 / happiness + health 5, one percent modifier <= 3, no food, no
per-citizen): Grow-Light Decks 8 commerce, 3 health, no percent; Reflector Control Center 36 commerce, 1 happiness, no
percent. Both `CISLUNAR + SOLAR_SYSTEM`, hurry 10000, conquest 66. Lunetta (space WW): `MAPCATEGORY_CISLUNAR` +
`PrereqOrTerrain TERRAIN_CISLUNAR_SPACE` + population gate 25, the exact shape of the live Oberth's Mirror (BX);
flat commerce 125 <= 12 x 60; no percent; asset 20; its GlobalBuildingExtraCommerces are <= 5 per copy (R9-GB1).

Validator warnings accepted (18): 7 x "iCost not checked" (technologies not in the final plan yet); 10 x
"R11-SPACE / R9-GB2 partner is neither a building of batch LB nor ... orbital" - Lunetta's bonuses point at Earth
lighting on purpose (the Lunetta lights Earth's towns from near-Earth orbit; the Reflector Control Center IS an LB
orbital building, the warning seems to read an older list) - and the R9-W6 warning on `TERRAIN_CISLUNAR_SPACE`, which
the live Oberth's Mirror uses as its gate too.

### Units

None. Candidates weighed: Lightship (UR does not hold one; a moored, unarmed vessel whose only game role would be
vision - no live role clone fits without an explore AI that would wander it about), Lamplighter (a worker that does
nothing a worker does), Lidar Survey Aircraft (belongs to the spare Laser Ranging), Searchlight Battery (a building
idea). THREAD_NOTES 8 / decision 10 (RJ RK ...): a thread may have no unit.

### Re-homes (`rehome_LB.tsv`; verdict by hand)

One: BUILDING_MARTIAN_ORBITAL_MIRROR_ARRAY (core Pepper2000, Photonic Satellites, new grid 159) -> Orbital
Reflectors. SAFE-LATER if the plan puts Orbital Reflectors at 160-168 (d <= +9); its dependant Terraformed Mars
(Planetary Terraforming, 171) still comes after. Considered and NOT proposed: Laser Drilling (a mining building on
Weaponized Lasers, not the drilling of dies), Bell Rock Lighthouse (would go to the spare Argand Lamp), the live lamp
chain (the player owns Oil Lamps' era).

## Names

All passed `names_r11.py --mine LB` free (near misses only: "Lighthouse" building inside three names; "Moon" map;
"Street Lighting" tech inside "LED Street Lighting" - our own technology). Searched first: lamp, lantern, lighthouse,
lightship, beacon, neon, laser, light, mirror, reflector, Fresnel, Cordouan, Soletta, Lunetta, Znamya, arc,
searchlight, lumin, candle, torch, fluorescent, sodium, lidar. Taken elsewhere and avoided: Piccadilly Lights (live,
Advertising), Laser Ranging Station (live), Oberth's Mirror (BX: Oberth 1923 + Znamya 2), The Winter Soletta, The
Martian Polar Mirror, Habitat Daylight Office (ISS circadian LEDs 2016), Statite Daylight Array, Night Lights Survey,
The Great Fresnel Lens, Bell Rock Lighthouse, the Tower of Hercules (PF). Cordouan was in no batch (NA's notes cite it
only as the source of the BEACON tradition). PH left the Lunetta to this thread.

## For other batches

- Stories (EC holds LB's two): the medal of 1669 for the lighting of Paris; the 1878 Paris electric candles; Austin's
  moonlight towers lit in May 1895; Znamya 2's light spot over Europe (4 February 1993); Rjukan's sun mirrors (2013).
- Projects (JB): "Night Lights of the World" or a Znamya-type mirror test; a coastal "Light the Coast" quest.
- Civics (ID): a lighting ordinance in a city-services category (crime down, upkeep up).
- Promotions (NB): "Lighthouse Pilot" (coastal movement) for ships.

## Doubts

- Moonlight towers: sources disagree whether Austin bought new or secondhand towers and whether 15 or 17 survive;
  the text says neither (bought in 1894, "more than half survive").
- Cordouan: Teulere's raising is dated 1782-1789, 1786-1789 or 1783-1790 and given as 20 or 30 metres; the text says
  "in the 1780s ... some twenty metres". The tower's present height is not stated.
- The 1669 medal's legend "Urbis securitas et nitor" rests on one French history article plus general knowledge;
  the reviewer may replace the quotation with another primary document if a second source is not found.
- Lunetta: Ehricke's Lunetta as "low-level lighting of urban and rural areas" is confirmed (Glasgow paper on orbital
  reflectors); its brightness is not stated in the text.
- Lighthouse Optics' tech effect `iGlobalForeignTradeModifier:5`: the coordinator may prefer no effect there; two of
  seven techs with effects is within the two-thirds-empty rule.

## Sources

Fact check details and corrections: `_work\factcheck_LB.md`. Web searches 2026-11-28 (the page-fetch helper returned
no report twice; the facts were checked by search results instead).

- Street Lighting, Street Lanterns, Lanterns of La Reynie: en.wikipedia.org/wiki/Gabriel_Nicolas_de_la_Reynie
  (lieutenant general of police March 1667 - January 1697; born Limoges); the ordinance of 2 September 1667, the
  "boues et lanternes" tax and the 1669 medal "Urbis securitas et nitor" (pariszigzag.fr article on Louis XIV's
  lighting; Louvre print "la Surete et proprete de Paris"); en.wikipedia.org/wiki/Street_light and
  en.wikipedia.org/wiki/Jan_van_der_Heyden (Amsterdam lamps 1669; London, Edmund Heming 1680s).
- Lighthouse Optics, Lighthouse Depot, Cordouan Lighthouse: cordouan.culture.gouv.fr (Louis de Foix 1584, first lit
  1611, Teulere's raising, Fresnel lens 1823); en.wikipedia.org/wiki/Fresnel_lens; UNESCO World Heritage List
  (Cordouan, inscribed 2021); General Lighthouse Depot, Staten Island, in operation from 1864 (uslhs.org; Wikipedia
  St. George Coast Guard Station gives 1862, us-lighthouses.com 1863 - text says "from the 1860s"); Longfellow, "The
  Lighthouse", The Seaside and the Fireside (1850) - americanliterature.com, hwlongfellow.org.
- Arc Lighting, Arc Light Station, Moonlight Towers, Lighthouse Board: South Foreland arc light trial from 8 December
  1858 (Faraday's report to Trinity House 29 April 1859, epsilon.ac.uk; Wikipedia South Foreland Lighthouses);
  en.wikipedia.org/wiki/Arc_lamp, en.wikipedia.org/wiki/Yablochkov_candle (1876; Avenue de l'Opera 1878), Brush's
  Cleveland Public Square lights April 1879 (Arc lamp article; from memory of the standard histories - VERIFY);
  Moonlight towers: en.wikipedia.org/wiki/Moonlight_towers_(Austin,_Texas), KVUE, Atlas Obscura (lit 3 May 1895), Not
  Even Past (bought new, not secondhand), Community Impact (National Register 1976); US Lighthouse Board 1852-1910,
  Bureau of Lighthouses 1910, Coast Guard 1 July 1939 (nps.gov history of lighthouses; history.uscg.mil); Statue of
  Liberty light 1886-1902 (history.uscg.mil "Statue of Liberty Light", lighthousefriends.com); Joseph Henry on the
  board and the oils (Wikipedia United States Lighthouse Board); R. L. Stevenson, "A Plea for Gas Lamps" (1878;
  Virginibus Puerisque 1881; robert-louis-stevenson.org; readbookonline full text).
- Gas-Discharge Lamps, Neon Sign Works: en.wikipedia.org/wiki/Neon_sign, Georges_Claude (Paris motor show December
  1910), Geissler tube (1857), mercury-vapor lamp (Cooper Hewitt 1901), sodium-vapor lamp (1932), fluorescent lamp
  (1938), helium-neon laser (December 1960) - standard histories (Wikipedia articles of those names); Chesterton,
  What I Saw in America (1922), Project Gutenberg text 27250 ("What a glorious garden of wonders this would be, to any
  one who was lucky enough to be unable to read").
- Laser Machining, Laser Cutting Shop: TWI "The early days of laser cutting" (Houldcroft, May 1967 trials; Sullivan and
  Houldcroft, "Gas-jet laser cutting", August 1967); Wikipedia Laser cutting (diamond dies drilled 1965); Wikipedia
  Carbon-dioxide laser (Patel, Bell Labs, 1964); Wikipedia Selective laser sintering (Deckard and Beaman, University of
  Texas at Austin, 1980s); Wikipedia Laser (Gould's 1959 paper title, first published use of "laser").
- Solid-State Lighting, LED Street Lighting: Wikipedia Light-emitting diode (Holonyak 1962 at General Electric,
  Syracuse; Akasaki and Amano p-type GaN 1989; Nakamura 1993); nobelprize.org Physics 2014 prize motivation.
- Orbital Reflectors, Habitat Grow-Light Decks, Reflector Control Center, Lunetta: Oberth, Die Rakete zu den
  Planetenraeumen (1923) as in BX's Oberth's Mirror; Ehricke's Lunetta / Soletta / Powersoletta (eprints.gla.ac.uk
  253463 and 298815, University of Glasgow SOLSPACE papers; NASA NTRS 19820025545); Znamya 2 (4 February 1993, 20 m,
  spot about 5 km wide from southern France to western Russia) and Znamya 2.5 (February 1999, entangled, de-orbited) -
  en.wikipedia.org/wiki/Znamya_(satellite), Smithsonian; Viganella mirror 2006 and Rjukan 2013 (Wikipedia articles of
  the two villages); Veggie: NASA Veggie fact sheet (red, blue and green LEDs; built by Orbital Technologies Corp.,
  Madison, Wisconsin; lettuce eaten 10 August 2015), NPR 10 August 2015; Genesis 1:16 (King James Version);
  Ehricke's career (Peenemuende, Centaur) - Wikipedia Krafft Arnold Ehricke.

## Review (2026-11-28)

- Precedent for Lighthouse Optics' `iGlobalForeignTradeModifier:5` (DECISIONS_R11 13): the live round-7 technologies
  TECH_HZ_LAW_OF_NATIONS (+10, Renaissance, new grid x 68) and TECH_HZ_MARINE_CHRONOMETER (+10, Renaissance, x 71) carry
  the same tag at twice the value; Lighthouse Optics is Renaissance (x 77). Kept.
- The 1669 medal legend "Urbis securitas et nitor" is confirmed by fr.wikipedia (Eclairage public; and the La Reynie
  article), which describes the medal (Paris as a woman with a radiant lantern and a purse; exergue M. DC. LXVIIII);
  kept as the technology's epigraph, the translation now outside the quotation marks.
- Reviewer's sources: helper reports `content/r11/research/factfetch/fetch_025_a683a57279.md` and `fetch_034_...`;
  pages fetched by the reviewer: en.wikipedia raw (Gabriel Nicolas de la Reynie, United States Lighthouse Board,
  Moonlight towers (Austin, Texas), Geissler tube, Mercury-vapor lamp, Sodium-vapor lamp, Fluorescent lamp,
  Helium-neon laser, Plants in space), fr.wikipedia (Eclairage public), en.wikisource (A Plea for Gas Lamps; What I saw
  in America / A Meditation in Broadway), nobelprize.org (physics 2014). Details in `_work/review_LB.md`.
