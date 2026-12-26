# Review of batch FS (round 17 "Mosaic") - reviewer r17-rev4, 2026-12-19

Brief `R17\REVIEW_BRIEF_R17.md`; rulings applied: DECISIONS_R17 4, 7, 8, 10, 11 and 12 (the FS rulings).
All changes went through `_work\gen_fs.py` (reviewer lines are marked `reviewer r17-rev4`). No Type and no art id
renamed. Sources fetched by the reviewer: `_work\src\rev\` (Breakthrough_Starshot, Philip_Lubin,
Expressionist_architecture, Modern_architecture, Wikipedia search results); the author's `_work\src` re-read for
every other claim.

## 1. Rebuild and re-check (last lines)

| check | before | after |
|---|---|---|
| gen_fs.py | 38 buildings (REG 27, NW 9, WW 2), 40 art rows | same; no TEXT window line |
| names --batch FS | 0 clash(es) | 0 clash(es) (claim "Alpine Architecture (proposal)" released, "Taut's Alpine Architecture" claimed) |
| validate_r17 | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| cost_r17 check | 1 PRICE / WEAK line (Alpine Architecture WEAK, 113 < 180) | the same line, LEFT by decision 12 |
| value_r17 | 38 buildings, 0 flagged, production 0.52 | 38 buildings, 0 flagged, production 0.56 |
| verify_fs | 0 fault(s) | 0 fault(s) |

Note: between the author's run and mine, batch FO staged `BUILDING_HZ_NEUROPROSTHETICS_CLINIC` (INF col 142, 2985:
health 3, happiness 2, research 5, Doctor 1), which made the Rehabilitation Robotics Centre DOMINATED (see 3).

## 2. Against the plan

29 plan rows, need 38, staged 38; each item's PrereqTech = its row's technology, no further TechTypes; all general
(no religion / corporation / civic / resource gate; two `bPrereqPower` Earth plants, colony cores for the
Moon / Mars / Venus items). Every need-2 row has one ordinary + one wonder (Nanopunk, Biopunk, Crystalpunk WW,
Cyberpunk, Solid-State Greenhouse, Soil Genesis, Spacepunk WW, Artificial Lunar Atmosphere, Atmospheric Freeze-Out).
Wonders 11 of 38. No ObsoleteTech (as the live neighbours of these columns).

## 3. Worth, placement, gates (XML read against live neighbours, `showtags.py`)

Placement: Earth technologies -> Earth; Torpor, Spacepunk, Off-World Heritage, Low-Energy Transfers, Engineered
Radioresistance, Deep-Space Parallax, Red Dwarf Habitability -> CISLUNAR + SOLAR_SYSTEM (the technologies' own
buildings are there; Red Dwarf's Terminator Lab is EAR+CIS+SOL, the new item takes the orbital part); Super-Greenhouse
Gases, Solid-State Greenhouse, Soil Genesis -> MARTIAN (Super-Greenhouse Works, Aerogel Warming Canopy, Ecopoiesis Test
Beds are MARTIAN with the same `BUILDING_SPACE_COLONY_MARTIAN` gate); Artificial Lunar Atmosphere -> LUNAR + lunar base
(as Lunar Cell Vault); Freeze-Out -> VENUSIAN + `BUILDING_SPACE_COLONY_VENUS`. The three colony cores are `bAutoBuild`
in their map category, so every city of that kind meets the gate. (The live Venus Magnesium Mine asks for the
Venus Surface City, a Plasteel-gated P2K chain; the Dry Ice Quarry keeps the plain colony core - an ordinary Venus city
can build it.) Space caps of ROUND9_GUIDE 5 hold (validator R11-SPACE); no food, no property in space.

Changes:
- **Radioprotectant Pharmacy** was the live Radioresistance Clinic of the same technology (health 4, happiness 1,
  Doctor slot) with more commerce. Now a drug works, as its text says ("stocks and makes"): health 3, production 14,
  gold 30, research 30, no happiness, no slot (102.4 per turn, 9.02 per 1,000; band 8.7-27.7). Production share
  15 / 27.
- **Rehabilitation Robotics Centre**: DOMINATED by FO's Neuroprosthetics Clinic (a staged round-17 building, cheaper
  and earlier, same shape). Given Great Doctor 1 (MIT-Manus is a research system; the live Emergency Preservation
  Unit carries Great Doctor 1 in the next era): 42.35 per turn, 11.56 per 1,000 (band 5.5-14.8). The overlap of
  concept is FO's to settle; I review FO next and will look at the clinic there.
- **Crime (decision 12)**: restored small, fitting crime effects (cybercrime is what both exist to stop) and took
  out filler gold instead: Bug Bounty Office gold 15 -> 10, crime -2 (64.1 per turn, 11.76; band 5.0-17.0);
  Computer Emergency Response Team research 30 -> 25, gold 20 -> 10, crime -3 (107.2, 9.83; NW band 5.2-10.8).
  The model scores crime high at TRA (-2 about 38 per turn): keep these small.
- Kept, judged: Slow Cargo Terminal is the same shape as the live Transfer Planning Office (production, gold,
  research) but about four times its value at the same price - the live office is weak (audit flag DOMINATED); a
  freight terminal rightly earns production and gold. Spacecraft Conservation Workshop vs Landing Site Reserve
  (same technology): both culture + happiness, the workshop adds production and research - different enough.
  Exosphere Watch Station's +10 production is a thin fit for an instrument station; left (harmless, in band).
  Height Datum Office's +2 health ("safe dikes and drains") left.

## 4. Theme and decision 12

- **Alpine Architecture** (Crystalpunk, WW): accepted by decision 12 and a good fit (the tech's pedia points at the
  "crystal spires" utopia; Taut's portfolio is its real ancestor). Renamed **"Taut's Alpine Architecture"** after the
  live form of a person's unbuilt vision ("Glaser's Powersat", "Oberth's Mirror"); "(proposal)" is the round-14 tag for
  engineering proposals and would have presented it as one. Pedia rewritten: a portfolio of drawings, sketched from
  1917, published at Hagen in 1919 (de.wikipedia: Folkwang-Verlag, Hagen 1919), "never an engineering study", theme =
  union of architecture and nature as a work of peace (de.wikipedia "Verschmelzung von Architektur und Natur als
  Friedenswerk"), remained on paper (Expressionist architecture page). "The high peaks of the Alps as the setting
  for an architecture of glass and light" is the reviewer's join of the title with the sourced glass doctrine of
  Taut and Scheerbart (Expressionist architecture: "an architecture that flooded every building with multicolored
  light"; Zarathustra's mountain retreat as inspiration). Two near-verbatim Wikipedia phrases removed.
- **WEAK line** (cost check, round 14's bar 180 vs value 113.1): left by decision 12; value tool passes (3.76 per
  1,000, TRA WW band 3.1-4.9).
- **Project Dragonfly (study)** (Spacepunk, WW): KEPT as a World Wonder. The i4is page states that the design of the
  University of California, Santa Barbara team from the Dragonfly competition "has subsequently been selected as the
  baseline system architecture for Breakthrough Starshot"; Starshot's own page lists Dragonfly as the feasibility study
  of a small laser-propelled probe. A study whose design became the baseline of the largest laser-sail programme
  carries the item; the Spacepunk pedia names Icarus Interstellar's vision, and i4is is the same small-society
  interstellar-study tradition (Daedalus, Icarus). Pedia rewritten to say so; Andromeda sentence dropped. The arXiv
  query for the TU Munich paper (Acta Astronautica 2016) was rate-limited - not used in the text (UNVERIFIED, not needed).
- Punk technologies (alt-timeline genres) each got real institutions of the genre's subject: Nanopunk (nanotoxicology,
  NNI), Biopunk (community lab, parts registry - the pedia's open-biology theme), Cyberpunk (bug bounty, CERT),
  Spacepunk (Daedalus pellets, Dragonfly). Good.

## 5. Facts (checked against `_work\src` and `src\rev`)

Confirmed as written: nanofiltration (pores, softening, no sodium); nanotoxicology (routes, inhalation, translocation);
NNI (21 Jan 2000 Caltech, FY2001 funding, Act 3 Dec 2003); Genspace (2009, 2010, BSL-1 December); Registry (2003, over
84,000 parts as of 2026, recipients); MIT-Manus, Hardiman, 1980s shift; opal spheres 150-300 nm, Sanders mid-1960s,
Gilson 1974; SARTRE (Sept 2009, Jan 2011 Gothenburg, Jan 2012 Barcelona, 90 km/h, 6 m); hydrothermal (Schafhaeutl
1845, Bunsen 1848 200 C / 15 atm); Taut (Koenigsberg 1880, Glass Pavilion 1914, Scheerbart dedication, pacifist);
Hunter and Ready 1983 VRTX, Hack the Pentagon March 2016; CERT/CC (Nov 1988, DARPA, Pittsburgh, 200 professionals);
fluorinated gases 170 kt / 70 K, fluorine on Mars; Kistler / Learned 1931; Smith-Lever 1914; seL4 (2006, proof 2009,
"claimed first"); Safar (Vienna 1924, 1957 book, 1958 ICU, 1961 Pittsburgh, 1979 centre, renamed 1994, died 2003);
crusts, Xanthoria 18 months ESA; Dokuchaev (1883, five factors, died 1903); electromethanogenesis (2008, 44 -> 130);
NAP (1675, 1683-84, 2.67 m, 1885-94, 1879, 1955, 22 m pile); lemur seven months; PUREX ORNL 1949, TRUEX Argonne,
DIAMEX CHON; Daedalus (1973-78, BIS, Bond, 5.9 ly, 250 pellets/s, ~12 percent c, 50 years, Jupiter He-3 20 years);
lunar exosphere (< 10 t, 0.3 nPa, radon / helium decay, He and Ne from solar wind, neon Aug 2015); Birch 1991; Bullock
/ Grinspoon carbonate sink; Udvar-Hazy (2003, Discovery, 2010 wing, windows); Hiten (Belbruno / Miller, 2 Oct 1991,
five months vs three days), CAPSTONE (about four months, 10-15 percent more mass); Nuclear Waste Fund (1 mill/kWh,
$750 million a year, stopped late 2013); Hermite 26 K LRO 2009; amifostine (cisplatin kidneys, head and neck
xerostomia); Gdansk pulsar clock (2011, Gdansk Museum, Hevelius 400th birthday, Brussels repeater 5 Oct 2011);
Hipparcos (1989-93, 118,200 stars, 1997, ~1 mas), Gaia (19 Dec 2013, off 27 Mar 2025, ~1 billion objects); Proxima
(flares from 10 s, 27 MK, 6 May 2019 brightest, b confirmed 2016), Evryscope (May 2015, Cerro Tololo, Chile);
Franklin codicil 1789, 1,000 pounds, loans to young workmen, three quarters to public works, school opened 1908.

Rewritten:
- CERT: "On 3 November 1988" -> "In early November 1988" (the CERT page has 3 November; the release date is
  commonly given as 2 November - UNVERIFIED here, so the text no longer depends on the day) and Richard Pethia's name removed (a living private person; "its first director, who led it until 2016").
- Hibernation Institute: "bears ... body temperature falls by only 3 to 5 degrees" not in the source -> "the word was
  long kept for deep sleepers such as ground squirrels; it now takes in bears as well ...".
- Synthetic Opal Works (author UNVERIFIED): the settling method replaced by the sourced "told from natural opal by the
  very regularity of their colour patches"; "one of the oldest products of structural colour" removed.
- Hydrothermal Crystal Works: "its one great drawback" -> "one drawback of the method" (the source lists two).
- Exosphere Watch Station: "seven months" -> "from October 2013 to April 2014" (LADEE page dates).
- Cold Trap Station: the 2016 Hermite A ice claim was disputed by a 2018 study - the text now says so (decision 10).
- Slow Cargo Terminal: the Hagoromo radio failed in 1990, not 1991 - sentence re-ordered so no wrong year is implied.
- Radioprotectant Pharmacy: "one of the few drugs" -> "a drug that helps shield healthy tissue from radiation and
  from some cancer drugs".
- Astrometric Catalogue Office: Gaia "is building" -> "gathered the data for" (switched off March 2025).
- Generic sentences the author flagged (what a community lab / parts registry does) are descriptions of a kind of
  institution, framed as such ("Labs of this kind ..."); left.

## 6. Text rules

ASCII, no percent sign, no ':' in a Description (validator R11-TEXT / R13-COLON pass); word windows pass (generator).
Living persons named only as authors of published work or holders of public office (Clinton, Bond, Belbruno, Miller,
Vondrak, Bullock, Grinspoon); Pethia removed. No brand as an item name.

## 7. Art requests (`_work\art_FS.tsv`, 40 rows)

Every row has a one-line shape / material / setting brief. Fixed: Long-Term Trust Office (iron-bound money chest) had
the same box silhouette as the Nuclear Waste Fund Office (steel strongbox) -> a sealed parchment will with an oak
sapling growing from coins; Radioprotectant Pharmacy -> a pill press (it is now a works). Splash rows for the two World
Wonders unchanged (Alpine subject name follows the new display name).

## 8. Open

- FO's Neuroprosthetics Clinic vs FS's Rehabilitation Robotics Centre: same concept seven columns apart - to settle in
  the FO review.
- The cost check's WEAK line for Taut's Alpine Architecture stays (decision 12).

## Decision 16 (2026-12-19)

All 9 National Wonders now carry `MovieDefineTag` ART_DEF_MOVIE_<key> and a `splash` row in `art_FS.tsv` (one-line
brief of what the place looks like, palette, "National Wonder splash; no readable text."), through `gen_fs.py`
(`NW_SPLASH` table; the emitter's wonder conditions now take NW as well as WW). After: 11 movie tags, 11 splash rows;
validator ERRORS 0 WARNINGS 0; value 38 buildings, 0 flagged, production 0.56; verify_fs 0 faults; names 0 clashes;
cost the same single WEAK line (Alpine). Nothing else changed.
