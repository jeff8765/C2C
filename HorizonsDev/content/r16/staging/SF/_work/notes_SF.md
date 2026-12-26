# Batch SF - the 18 stories of the swarm (round 16 "Sunward")

Author `r16-story`, 2026-12-07. Generator `_work\gen_sf.py` (ONE table `STORIES`), verifier `_work\verify_sf.py`,
art `_work\art_SF.tsv`, sources `_work\web\` (fetched by `_work\fetch_sf.py`; first line of each page = revision
time). Files: `Modules\Horizons\Horizons_SF_CIV4EventTriggerInfos.xml` (18), `..._CIV4EventInfos.xml` (36),
`XML\GameText\Modules\Horizons\Horizons_SF_CIV4GameText.xml` (54 keys).
State: `validate_r16.py staging\SF` -> ERRORS 0 WARNINGS 20 (all R11-FIX: ST's markers not staged yet);
`verify_sf.py` -> 0 problems; `names_r16.py --batch SF` -> 0 clashes; 14 names claimed (see "Names").

## The list (Types are the plan's; choices `EVENT_HZ_SW_<KEY>_1..2`, text `TXT_KEY_EVENT_TRIGGER_HZ_SW_<KEY>_1`)

All: `iWeight -1`, not recurring (once per player), `bPickCity 1` = the capital, `iNumBuildings 1`, no world news
(the pulse already sends a message at every stage). "free" = no gold cost and no culture.

| Trigger | Name | Gate (XML) | hzSunwardStory | Choices (Normal speed) |
|---|---|---|---|---|
| BERTHS | The Survey of the Stations | Palace + Swarm Orchestration | berths | free: 1 Great Scientist / -15,000 gold: 2 Great Scientists |
| FIRST_FIELD | The First Field | FIRST_FIELD | - | culture 10,000 / free: 1 GS |
| TENTH_FIELD | Close to the Fire | FIRST_FIELD | tenth | free: 1 Great Engineer / -15,000 gold: 2 GE |
| FIRST_CUT | The First Cut | Palace + Mercury Disassembly | cut1 | free: 1 GE / free: 1 GS |
| MASS_DRIVER | The Driver Sings | Palace + Mercury Disassembly | cut2 | free: +10,000 gold / free: mass for one field (`PythonCallback hzSunwardGiveMass`, SW) |
| HOLLOW | The Worked World | Palace + Mercury Disassembly | cut3 | culture 12,000 / free: 15 turns +1 happy |
| GLITTER | Glitter | STAGE_1 | - | culture 10,000 / free: 1 GS |
| ARCS | Arcs | STAGE_2 | - | free: 1 GS / free: +10,000 gold |
| RINGS | Rings | STAGE_3 | - | culture 12,000 / free: 1 GE |
| VEIL | The Veil | STAGE_4 | - | free: 1 GS / culture 12,000 |
| ENTIRE | The Dimmed Sun | STAGE_5 | - | culture 15,000 / free: 2 GS (no golden age: the Epilogue gives it) |
| KEYSTONE | The Keystone | KEYSTONE | - | free: 20 turns +1 happy / free: 2 GS |
| DIAL | The Dial | FIRST_FIELD | dial | free: 1 GS / free: 1 GE |
| SAILS | Sails in the Beam | FIRST_FIELD | sails | culture 10,000 / free: 1 GS |
| MIRRORS | Mirrors over Mars | any BEAM_M_B1..B16 | mirrors | culture 10,000 / free: +2 health |
| SHADE | A Shade for Venus | any BEAM_M_B1..B16 | shade | free: 1 GS / culture 10,000 |
| RIVAL | A Rival Field | Palace + Swarm Orchestration | rival | free: 1 Great Spy / free: +10,000 gold |
| CROWDED | The Crowded Sun | STAGE_3 | crowded | free: 1 GS / free: 1 GE |

The 11 rule keys are exactly those of the staged `SW\Python\Contrib\HzSunwardData.py` `STORIES` (checked
2026-12-07 against the staged SW). Great specialists are settled (`FreeSpecialistCounts`, the AX / LP form).

## Numbers

Band of round 15's LP (installed, same columns): culture 8,000-15,000; -15,000 gold (speed-scaled) for 2 settled great
specialists; 1 free specialist; happy turns 10-15. SF stays inside it; gifts of gold (+10,000, `bGameSpeedScale`)
are new to the band and small at columns 171-188. Culture and happy turns do not scale with speed (gotchas note).

## Departures from the plan rows (no Type changed)

1. **"research" is a settled Great Scientist, never `iTechPercent`.** Plan H allows "a percentage of the current
   technology, at most 10"; PRIMER 4.12 forbids `iTechPercent` outright and rounds 13-15 kept that. The coordinator
   may overrule; the generator would need an `ObsoleteTechs`-free percent of at most 10 (the int32 risk is fixed in
   the engine since rebuilt5 and the capstone falls to 650,000).
2. **"production in the capital" is a settled Great Engineer**; "great people points" (Keystone) is 2 settled GS;
   "espionage against them" (Rival) is a settled Great Spy (no `bPickPlayer`: the rule names no rival civilization,
   so the engine would pick a random met one; LP's open question 1, same answer).
3. **"mass for one field" (The Driver Sings)** = `<PythonCallback>hzSunwardGiveMass</PythonCallback>` on choice 2, as
   `r16-py` offered in INTERFACE_CHANGES_R16 (2026-12-07; staged SW `giveMassCallback`, HzSunward.py ~1861). The
   popup hover shows no effect for a callback, so the label says it ("..., mass for one field"). An AI that takes it
   gets mass it never uses (AIs nearly always take the gold choice anyway).
4. **"food in the capital" (Mirrors) is +2 health**: `iFood` is replayed on every recalculation (gotchas note).
5. **Tech-only plan gates (BERTHS, FIRST_CUT, MASS_DRIVER, HOLLOW, RIVAL)** add `BuildingsRequired BUILDING_PALACE` so
   that `bPickCity` picks the capital (LP's Rival Sail form); the plan technology is in `AndPreReqs`.
6. **Mirror gate**: the plan names `BEAM_M_B1`, but that bit is held only while the mirror value M is odd
   (PYTHON_SPEC 6: binary markers); staged as any of the five `BEAM_M_B1..B16` = "mirror points above zero". Not
   written to INTERFACE_CHANGES: Types unchanged, the rule is SW's own.
7. **Plan anchors not used as given** (the texts follow the fetched pages): "Mass Driver 1 threw its bucket at 33 g
   along two metres of track" - the two metres are on no fetched page, and the 33 g episode is already told by a live
   text (Horizons BI); the story uses O'Neill's 1974 proposal and the 2013 paper's nine megajoules per kilogram
   instead. Goldstone 1975: the page says 30 kW (plan 34 kW). Tabby's Star "deeper in blue than in red (2018)" is not
   on the fetched page; the text uses NASA's October 2017 report of an uneven ring of dust. Dyson's "near 10
   microns" is not on a fetched page: not used. IRAS and WISE: only the IRAS-based Fermilab search is on the pages;
   WISE is not named. Statite: the patent is already told by a live text (BQ); the story names only the statite.

## Stage stories and late joiners (for the reviewer)

The staged SW gives a player ALL stage markers 1..st (HzSunward.py ~1056-1060, 1117-1120; INTERFACE_CHANGES line of
r16-py: "CUMULATIVE ... a stage story never misses its gate"). A player who first learns
Swarm Orchestration when the world is already at, say, Rings gets Glitter, Arcs and Rings in one burst, and the
Glitter text ("the Sun now glitters at its edge") is then stale. Nothing breaks. A clean fix is a rule key per stage
in SW (`hzSunwardStory` true only while `st == k`) plus `PythonCanDo` on the five stage triggers - a coordinator
decision (an SW change); the generator needs one line per trigger.

## Names

Claimed for SF (names_r16 `--mine`): 14. NOT claimed: Glitter, Arcs, Rings, The Veil - exact matches of SW's stage
name texts (`TXT_KEY_HZ_SW_STAGE_1..4`), as the plan intends (the stage story bears the stage's name; a trigger has
no display name in the game). "The First Field" is a plan name next to ST's "First Collector Field": no clash.

## Already told elsewhere in the pack (grep of every live GameText, 2026-12-07)

Znamya 2 (BX, TD, LB: the 4 February 1993 spot), Oberth 1923 (BX, TD), the GEO slots and Bogota (BZ), the 2009
collision (DS, CH, UE), Goldstone 1975 (DS: "tens of kilowatts"), Parker Solar Probe (RS, RZ), Mass Driver 1 (BI),
the statite patent (BQ), Birch 1991 (KS: the freeze-out), Forward 1984 near Mercury (AO), Tabby's Star (core
building). Each SF story uses a different detail: Znamya's clouded morning and the torn Znamya 2.5 of 1999; the
article II wording and the abandoned claims; the 11.7 km/s and 789 km and the 400 warnings a week; the 26 m dish,
30 kW and 80 percent; Parker's shield; O'Neill's 1974 proposal and Mercury's nine megajoules; the shade's width,
the solar wind and light pressure; the braking mirror; Kepler's 22 percent and NASA 2017. A reviewer may prefer
fresher anchors for Mirrors and Rival.

## Sources (fetched 2026-12-07 by fetch_sf.py into _work\web; Wikipedia revision time in each file's first line)

| Story | Fact used | Source |
|---|---|---|
| Survey | Forward coined "statite": a sail that hovers on light pressure; GEO: all geostationary satellites on one ring; slots allocated by the ITU | Statite; Geostationary orbit; Bogota Declaration |
| First Field | IKAROS: launched 21 May 2010, sail unfurled 10 June 2010, thin-film solar cells in the sail, 80 liquid-crystal panels for attitude; first solar sail between planets | IKAROS |
| Close to the Fire | Parker: 24 Dec 2024, 6.16 million km above the surface; shield 11.4 cm, carbon-carbon panels, carbon foam core, about 1,370 C; 191 km/s, fastest object ever built | Parker Solar Probe |
| First Cut | MESSENGER: orbit 18 March 2011, 100 percent map 6 March 2013, impact 30 April 2015; Caloris about 1,550 km, mountains about 2 km | MESSENGER; Caloris Planitia |
| Driver Sings | O'Neill proposed the mass driver 1974; baseball-sized chunks of lunar ore; 2013 paper: about 9 MJ per kg to escape velocity on Mercury | Gerard K. O'Neill; Armstrong and Sandberg, Acta Astronautica 89 (2013) 1-13 (Crossref + full text via web.archive.org of the authors' institute PDF, `web\eternity.txt`) |
| Worked World | 2013 paper: start from a 1 km2 array on Mercury, feedback loop, Mercury gone in 31 years and 85 days, most mass in the last 4 years (authors living: not named) | same paper, section 4.2 |
| Glitter | Dyson, Science 131, 1667-1668, 3 June 1960; waste heat as infrared | Crossref 10.1126/science.131.3414.1667; Freeman Dyson; Dyson sphere |
| Arcs | 9.08 uN per m2 on a perfect reflector at 1 AU (1361 W/m2); IKAROS 196 m2, 1.12 mN measured | Solar sail; Radiation pressure; IKAROS |
| Rings | L = 3.828e26 W (IAU 2015 B3); Earth intercepts 1.74e17 W, 1 in 2.2 billion | Solar luminosity; census C6 arithmetic (checked) |
| The Veil | Fermilab IRAS search: 17 ambiguous candidates, four "amusing but still questionable" (2006); Dyson's "little joke", sky crawling with infrared sources | Dyson sphere |
| Dimmed Sun | KIC 8462852 in Cygnus; up to 22 percent dip 28 Feb 2013 in Kepler data; citizen scientists, 2015; NASA 4 Oct 2017 "uneven ring of dust"; no hypothesis explains all (as of 2024) | Tabby's Star |
| Keystone | Kardashev 1964, Byurakan conference; Type I about 4e12 W (Earth, 1963); Type II about 4e26 W | Kardashev scale; Nikolai Kardashev (1932-2019) |
| Dial | 1975: 30 kW DC over 1.5 km, 26 m dish, 7.3 x 3.5 m rectenna, 80 percent RF to DC, JPL; tens of kW at Goldstone 1975 | Wireless power transfer |
| Sails | Forward, "Roundtrip interstellar travel using laser-pushed lightsails", J. Spacecraft and Rockets 21 (1984) 187-195; gigawatt lasers for years, solar arrays near Mercury, braking sail as precision mirror | Crossref 10.2514/3.8632; Solar sail; Robert L. Forward (1932-2002) |
| Mirrors | Oberth 1923; Znamya 2: 20 m, 4 Feb 1993, clouds, few saw the flash; Znamya 2.5: 5 Feb 1999, caught on an antenna and ripped | Space mirror (geoengineering); Znamya (satellite) |
| Shade | Birch, "Terraforming Venus Quickly", JBIS 44 (1991) 157: slatted mirrors near Venus L1; shade four times Venus's diameter; blocks the solar wind; a parked shade drifts under light pressure | Terraforming of Venus (+ raw wikitext citation, `web\venus_raw.txt`); Paul Birch (writer), 1956-2012 |
| Rival | Outer Space Treaty 1967, article II wording; Bogota Declaration 1976, eight states, no wider support, largely abandoned | Outer Space Treaty; Bogota Declaration |
| Crowded | 10 Feb 2009, 11.7 km/s, 789 km above the Taymyr Peninsula; first hypervelocity collision of two satellites; June 2007: 400 close-approach notices a week within 5 km for one constellation | 2009 satellite collision |

Living persons: none named (the 2013 paper's authors, C. McInnes, the Goldstone engineers, the Znamya engineer and
the Planet Hunters lead are left unnamed). Named, all dead: Forward, O'Neill, Dyson, Kardashev, Oberth, Birch. No
brand (the Iridium and Kosmos satellites are not named).
