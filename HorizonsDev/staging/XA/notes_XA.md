# Batch XA - "the Almanac" (round 8 "Crescendo") - author notes

Author `r8-xa`, 2026-11-14. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family "World, projects, Almanac"), ROUND8_GUIDE
sections 1-3, 4.2, 12.6, 14, 15. 30 ordinary buildings and 10 World Wonders on LIVE technologies for the seven themes
the guide gives XA: G03, G07, G16, G24, G25, G47 (buildings only), G60.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_XA_CIV4BuildingInfos.xml` | 40 BuildingInfos (generated) |
| `XML\GameText\Modules\Horizons\Horizons_XA_CIV4GameText.xml` | 120 texts: name, pedia, strategy (generated) |
| `art_XA.tsv` | 50 rows: 40 icons + 10 wonder splashes (generated) |
| `_work\gen_xa.py` | the generator: ONE table holds every name, number and text |
| `_work\verify_xa.py` | the batch checker (rules in its docstring) |
| `_work\table_XA.md` | the table below, written by the generator (the checker reads the theme tags from it) |

No techs, re-homes, great-people names or hints: section 12.6 asks for none.

## Proof

* `python tools\hz_validate.py staging\XA` -> `new buildings: 40 (WW 10, NW 0, regular 30) ... ERRORS: 0   WARNINGS: 0`
* `python staging\XA\_work\verify_xa.py` -> `verify_xa: 40 buildings (REG 30, WW 10), themes G03=4+1 G07=4+2 G16=4+2
  G24=3+1 G25=5+1 G47=5+2 G60=5+1, 4 notes, 0 problems`. Its name check compares every display name with all 19,377
  names of `names_existing_r8.tsv` and with the 5,370 names of the other staged batches' GameText files.

## What was made

Costs: the mod's cost table at the technology's frozen cost column (`content\r7\cost_columns.tsv`), x1 ordinary,
x6 World Wonder. Every technology is a live, enabled core technology (none of round 7's or round 8's).

| name | class | theme | technology (cost column) | iCost | effect |
|---|---|---|---|---|---|
| Splint Binder | REG | G03 | TECH_BINDING (5) | 30 | +1 health, -1 gold, units of people heal +3 here; needs a storage pit or barter post (or successors) |
| Birch Tar Healer | REG | G03 | TECH_ADHESIVES (8) | 45 | +1 health, disease -3 per turn; needs forest near the city |
| Bow-Drill Tooth Healer | REG | G03 | TECH_BEAD_MAKING (10) | 56 | +1 health, +1 happiness; needs a Beadworker (or its successors) |
| Trepanation Hut | REG | G03 | TECH_SHAMANISM (14) | 80 | +1 health, +1 research, +1 culture, education +2; needs a Healer's Hut (or successors) |
| Shanidar Cave | WW | G03 | TECH_NATUROPATHY (9) | 300 | +1 health here and +1 in the area, +2 culture (doubles), units of people heal +5, Great Doctor points; needs pop 3 and a Splint Binder or Healer's Hut |
| Calendar Priests' House | REG | G07 | TECH_PRIESTHOOD (26) | 160 | -1 gold, +2 research, education +3; needs a Stargazer's Hut |
| Parapegma Stone | REG | G07 | TECH_CALENDAR (35) | 234 | +1 food, +1 culture; obsolete with Printing Press |
| Calendar Stave Carver | REG | G07 | TECH_CROP_ROTATION (44) | 320 | +5 percent food, +1 culture; obsolete with Compulsory Education |
| Almanac Office | REG | G07 | TECH_PRINTING_PRESS (51) | 410 | +3 gold, +1 culture, education +3; needs Paper and a Printer's Workshop (or successors) |
| Thirteen Towers of Chankillo | WW | G07 | TECH_CALENDAR (35) | 1404 | +2 food, +1 research, +3 culture (doubles), Great Scientist points; needs pop 4 and a Calendar Priests' House, Parapegma Stone or Stargazer's Hut |
| The Reckoning of Time | WW | G07 | TECH_THEOLOGY (42) | 1800 | +4 research, +3 culture (doubles), education +8, every Calendar Priests' House +1 research and every Calendar Stave Carver +1 culture, Great Scientist points; needs pop 5 and a Library, School of Scribes or Church School |
| Gamelan Forge | REG | G16 | TECH_SMITHING (42) | 300 | +1 happiness, +2 culture, 1 free Percussion Instruments; needs Bronze Wares and a Forge (or successors) |
| Organ Builder's Workshop | REG | G16 | TECH_ACOUSTICS (49) | 380 | +1 gold, +2 culture, 1 Engineer slot; needs Tin Ingots or Tin Wares |
| Harpsichord Workshop | REG | G16 | TECH_FREE_ARTISTRY (52) | 425 | +2 gold, +3 culture, 1 Artist slot; needs Prime Timber; obsolete with Romanticism |
| Piano Manufactory | REG | G16 | TECH_ROMANTICISM (62) | 630 | +3 gold, +2 culture, 1 free String Instruments; needs Prime Timber and Iron or Steel Wares |
| Cremona Violin Makers | WW | G16 | TECH_HUMANISM (51) | 2460 | +5 culture (doubles), every String Instrument Maker +1 culture, Great Artist points; needs pop 6 and a String Instrument Maker |
| Cristofori's Pianoforte | WW | G16 | TECH_SCIENTIFIC_METHOD (55) | 2850 | +1 happiness, +4 culture (doubles), every Harpsichord Workshop +1 culture, every Piano Manufactory +2 gold, Great Engineer points; needs pop 6 and a Harpsichord Workshop |
| Anatomy Theatre | REG | G24 | TECH_ANATOMY (49) | 380 | +2 research, +2 culture, 1 Doctor slot, education +4, tourism +2; needs an Anatomy Lab |
| Anatomical Wax Workshop | REG | G24 | TECH_ENLIGHTENMENT (56) | 495 | +3 research, +1 culture, education +5, tourism +3; needs Wax and an Anatomy Lab, Anatomy Theatre or University |
| Dissecting Room | REG | G24 | TECH_MEDICINE (67) | 770 | +4 research, 1 Doctor slot, education +5, crime -5; needs a Hospital or a University |
| Vesalius' Fabrica | WW | G24 | TECH_PRINTING_PRESS (51) | 2460 | +10 percent research, every Anatomy Lab +2 research, education +10, Great Doctor points; needs pop 6 and an Anatomy Lab or Anatomy Theatre |
| Akhi Lodge | REG | G25 | TECH_GUILDS (45) | 332 | +1 happiness, +1 production, +1 culture, education +3; obsolete with Industrial Lifestyle |
| Masterpiece Hall | REG | G25 | TECH_CHARTERS (47) | 356 | +5 percent production, +2 culture, education +2; needs an Akhi Lodge, Guild Hall or Apprentice Workshop; obsolete with Assembly Line |
| Journeymen's Hostel | REG | G25 | TECH_RENAISSANCE_LIFESTYLE (50) | 395 | +1 production, +2 research, education +3; needs a Masterpiece Hall, Akhi Lodge or Guild Hall |
| Mechanics' Institute | REG | G25 | TECH_STEAM_POWER (62) | 630 | +3 research, +1 culture, 1 Engineer slot, education +8; needs a Library |
| Trade School | REG | G25 | TECH_MACHINE_TOOLS (64) | 680 | +5 percent production, education +6, crime -3 |
| Conservatoire des Arts et Metiers | WW | G25 | TECH_REPLACEABLE_PARTS (59) | 3330 | +5 research, +3 culture (doubles), every Mechanics' Institute +2 research and every Trade School +1 gold +1 research, education +10, Great Engineer points; needs pop 8 and a University |
| Cooperative Store | REG | G47 | TECH_LABOR_UNIONS (67) | 770 | +1 happiness, +2 gold, crime -3; needs a Trading Post (or successors) |
| Cooperative Dairy | REG | G47 | TECH_AGRICULTURAL_ENGINEERING (66) | 740 | +2 food, +1 gold; needs Cow or Milk |
| Union Hiring Hall | REG | G47 | TECH_INDUSTRIALISM (72) | 950 | +1 happiness, +5 percent trade route yield, crime -10; coastal, needs a Harbor (or successors) |
| Fair Trade Cooperative | REG | G47 | TECH_GLOBALIZATION (77) | 1180 | +1 happiness, +10 percent trade route yield, +3 gold; needs Coffee, Cocoa, Tea, Sugar or Banana |
| Platform Cooperative | REG | G47 | TECH_ONLINE_COMMUNITY (90) | 2105 | +1 happiness, +6 gold; needs power |
| Rochdale Pioneers | WW | G47 | TECH_LABOR_UNIONS (67) | 4620 | +2 happiness, +4 gold, +3 culture (doubles), every Cooperative Store +2 gold and every Cooperative Dairy +1 gold, Great Merchant points; needs pop 8 and a Cooperative Store |
| Maison du Peuple | WW | G47 | TECH_CIVIL_ENGINEERING (68) | 4800 | +2 happiness here and +1 in the area, +5 culture (doubles), Great Statesman points; needs pop 10 and a Cooperative Store or the Labor Union |
| Venture Capital Firm | REG | G60 | TECH_APPLIED_ECONOMICS (75) | 1080 | +3 gold, +2 percent gold, +2 percent research, 1 Merchant slot; needs a Bank |
| Startup Incubator | REG | G60 | TECH_MANUFACTURING (77) | 1180 | +3 production, +2 gold, 1 Engineer and 1 Merchant slot; needs a Factory |
| Garage Workshop | REG | G60 | TECH_PERSONAL_COMPUTERS (81) | 1410 | +3 gold, +5 research, 1 Engineer slot; needs Computers |
| Coworking Space | REG | G60 | TECH_CLOUD_COMPUTING (89) | 2005 | +5 gold, +3 research, +2 culture; needs power |
| Crowdfunding Platform | REG | G60 | TECH_DIRECT_MERCHANDISING (93) | 2405 | +4 gold, +6 culture; needs power |
| Halle Freyssinet | WW | G60 | TECH_VIRTUAL_SOCIETY (93) | 14430 | +10 percent gold and research, every Startup Incubator +3 gold and every Coworking Space +2 research, Great Merchant points; needs pop 12 and a Startup Incubator or Coworking Space |

Eras: Prehistoric 5, Ancient 1, Classical 2, Medieval 7, Renaissance 8, Industrial 8, Atomic 5, Information 4.

## Decisions

* **Live near-hits, built next to rather than repeated** (found in `names_existing_r8.tsv` and `tools\hz_refs.json`;
  the closest - healers, stargazer, instrument makers, Organ Hall, Anatomy Lab, Mortuary, guild buildings, Labor Union,
  Credit Union, Welfare Office, Makerspace, Science Park, Silicon Valley - read with `content\r3\showb.py`):
  Healer's Hut, Healing Clay, Wild Herbs Gatherer, Mud Bath, Sweat Lodge (so no clay or herb building for G03; the
  Trepanation Hut and Shanidar build on the Healer's Hut chain); Unit Bonesetter (round 2) - the Splint Binder is the
  building, not a second unit; Nabta Playa (round 1) and Stonehenge exist, so G07 starts with the temple calendar keepers;
  String / Brass / Percussion Instrument Maker (Ancient generic makers) - G16 is the named, later crafts, and the
  Cremona wonder strengthens the live String Instrument Maker; Organ Hall (the venue) vs the Organ Builder's Workshop
  (the craft); round 7's Synthesizer Workshop and Cologne Studio, so no electronic instrument maker; Anatomy Lab and
  Mortuary (the Anatomy Theatre REQUIRES the Anatomy Lab, the Fabrica strengthens every Anatomy Lab); round 7 TM's
  Royal College of Surgeons, so no Hunterian Museum (it belongs to that college); Apprentice Workshop and Guild Hall
  (civic-gated - the G25 buildings accept them but never require them alone); Labor Union (NW) and Credit Union, so no
  union hall and no credit union in G47; round 7's Creamery, so the Danish building is the "Cooperative Dairy";
  round 7 TI's civics Cooperatives and Friendly Societies are civics, the XA buildings do not repeat them; Silicon
  Valley, Science Park (round 7 TU) and Makerspace, so G60 is the garage, the incubator, the venture firm, coworking,
  crowdfunding and Station F's hall.
* **Who owns what (guide 4.6)**: nothing here is a museum of art, a library, a hospital, a school of theology, a
  housing estate or a company town (CO's G46: New Lanark was avoided). Calendar *buildings* only: I told r8-ja (projects,
  "a calendar reform" is their example) my G07 names and left the Julian and Gregorian reforms to them. r8-ja answered:
  no clash; JA holds PROJECT_HZ_JULIAN_CALENDAR "Julian Calendar Reform" (TECH_CALENDAR), PROJECT_HZ_ASTRONOMICAL_DIARIES
  "Astronomical Diaries of Babylon" (TECH_ASTROLOGY) and PROJECT_HZ_MEASURE_OF_THE_EARTH. No XA name uses the Julian
  reform; the Calendar Priests' House pedia mentions the Babylonian diaries only as one line of context for the temple
  calendar keepers (the project is about the diaries themselves). `content\r8\research\coordinator\names_r8.py --batch
  XA --exact` -> `batch XA: 0 clash(es)`.
* **Era tolerance**: four buildings sit one era outside their theme's span in pack_topics (the checker reports them as
  NOTE): the Anatomy Theatre on TECH_ANATOMY (the obvious technology, last Medieval column, the theatres are 1595 on);
  the Venture Capital Firm (1946), Startup Incubator (1959) and Garage Workshop (1939 / 1970s) in the Atomic era,
  where their history actually happened.
* **Continuous gates**: no wonder carries a `Bonus` / `PrereqBonuses` gate (they would switch the wonder off when a
  manufactured good runs out); wonders use construction-only `PrereqOrBuildings` / `PrereqInCityBuildings` and the
  live wonders' `iPrereqPopulation`. OR lists name the live replacement chains (Healer's Hut -> ... -> Healthcare
  Megacomplex, Beadworker -> Beadmaker's Workshop -> Factory (Beads), Harbor -> ... -> Ocean Administration, Printer's
  Workshop -> Factory (Books)), because a replaced building no longer satisfies a prerequisite.
* **Player-wide effects only on wonders** (`GlobalBuildingExtraCommerces` on six wonders, each naming buildings of the
  same theme); ordinary buildings are local only (the checker enforces it).
* **Obsolescence**: early ordinary buildings obsolete as live ones of their kind do (the prehistoric healers at
  Medicine / Antibiotics, the stone and stave calendars at Printing Press / Compulsory Education, the harpsichord at
  Romanticism when the Piano Manufactory arrives, the guild buildings at Industrial Lifestyle / Assembly Line). No
  wonder obsoletes.
* **No living private persons** named: the 2014 coiner of "platform cooperativism", the 2005 founder of coworking and
  the scholars who identified Chankillo and the Mehrgarh drilling are deliberately unnamed. Firms and labels appear
  only in the history texts (Max Havelaar, Station F, Digital Equipment), never as item names.

## Unsure / worth a second look

1. **Shanidar Cave at Naturopathy (column 9, cost 300)**: a cheap early wonder with health, area health and healing;
   Divje Babe Flute (round 1) is the model. `iAreaHealth` copies the live Labor Union's use.
2. **Venture Capital Firm**: was +5 / +5 percent; set to +2 / +2 percent plus a flat +3 gold after the review
   (finding 1: live neighbours of columns 68-84 give 1-2 percent).
3. **Calendar Priests' House** obsoletes at Astronomy while the two calendar wonders accept it as a prerequisite:
   obsolete prerequisites are waived (DLL fact, memory `c2c-xml-validation-gotchas`), so the wonders stay buildable.
4. **Gamelan text**: Wikipedia dates Kanjeng Kyai Guntur Sari to 1566 "in the Mataram kingdom", but the Mataram
   sultanate dates from the 1580s, so the text names the set and its Sekaten use without the year.
5. **Trade School**: "Voorhees" (Enders M. Voorhees) confirmed by the review; the CUNY archive's "Vorhees" is a typo.

## Review (r8-rev-world, 2026-11-15: ACCEPTED WITH FIXES, `content\r8\review\REVIEW_XA.md`) - all three fixes made

1. Venture Capital Firm: +3 gold, +2 percent gold, +2 percent research, Merchant slot (was +5 / +5 percent).
2. Birch Tar Healer: only Campitello is dated to 200,000 years; Konigsaue (about 45,000 years) is now "later".
3. Trade School: Voorhees "merged in 1971 into the college that is today the New York City College of Technology"
   (the name dates from 2002).

Re-run after the fixes: `gen_xa.py` -> 40 buildings; `verify_xa.py` -> 0 problems, 4 notes; `hz_validate.py
staging\XA` -> ERRORS: 0 WARNINGS: 0; `content\r8\tools_wip\validate_r8.py staging\XA` -> ERRORS: 0 WARNINGS: 0;
`names_r8.py --batch XA --exact` -> 0 clashes.

## Sources (every date, number and name in the texts)

* Splint Binder: G. Elliot Smith, "The most ancient splints", BMJ 1908 i 732-734 (cited in Acta Orthopaedica 2014,
  doi 10.3109/17453674.2014.950468 - two Fifth Dynasty graves at Naga ed-Deir with splints in situ); Shanidar 1 healed
  fractures: en.wikipedia.org/wiki/Shanidar_Cave.
* Birch Tar Healer: en.wikipedia.org/wiki/Birch_tar (200,000 years at Campitello, Konigsaue later - about 45,000 years
  per the review, Otzi's hafting, antiseptic
  phenol derivatives, Vishnevsky liniment, Kierikki gum); Huseby Klev 9,890-9,540 years, children's tooth prints:
  livescience.com/65500 and scimex.org (2024 study); Otzi's birch polypore on thongs and whipworm: Capasso 1998
  (UPI 3 Dec 1998 report; mentalfloss Otzi facts).
* Bow-Drill Tooth Healer: Coppa et al., "Early Neolithic tradition of dentistry", Nature 440:755-756 (2006): eleven
  molar crowns, nine adults, 7,500-9,000 years, holes 0.5-3.5 mm, smoothing; flint drill heads with lapis, turquoise and
  carnelian beads (dawn.com 188339, nbcnews wbna12168308); en.wikipedia.org/wiki/Mehrgarh.
* Trepanation Hut: en.wikipedia.org/wiki/Trepanning (1,500 skulls, 5-10 percent, flint and obsidian, scraping, purposes);
  Ensisheim, Les Octrois tomb 44, 5100-4900 BC, two trepanations, the front one fully healed: archive.archaeology.org
  9709 newsbriefs, nature.com/articles/36023.
* Shanidar Cave: en.wikipedia.org/wiki/Shanidar_Cave (Bradost, Zagros, Great Zab, Solecki 1951-1960, Shanidar 1
  injuries, Shanidar 4 pollen and Meriones burrows, 2014-2015 work, Shanidar Z mid-forties woman).
* Calendar Priests' House: en.wikipedia.org/wiki/Babylonian_calendar (crescent, decree, 499 BC rule, 235 months in 19
  years); Babylonian astronomical diaries 652-61 BC: en.wikipedia.org/wiki/Babylonian_astronomical_diaries,
  livius.org; Egyptian civil year and Sirius: standard (Egyptian calendar).
* Parapegma Stone: en.wikipedia.org/wiki/Parapegma (pegs, star phases, Ptolemy's Phaseis); Miletus fragments, 2nd c. BC,
  German excavations from 1899, Berlin Antikensammlung: Bevan, Jones and Lehoux, ZPE 212 (2019); the Miletus
  inscription with the solstice of 432 BC (Skirophorion 13, archon Apseudes): encyclopedia.com "Meton", Diodorus
  XII.36.
* Calendar Stave Carver: en.wikipedia.org/wiki/Runic_calendar (Golden Numbers, Nykoping 13th c., primstav 1457, 16th-17th
  c. majority, use into the 19th c.).
* Almanac Office: en.wikipedia.org/wiki/Almanac (Mainz 1457, 400,000 a year, second only to the Bible, Franklin
  1732-1758); English Stock and the 1603 grant, Carnan 1775: stationers.org archive news, amdigital.co.uk "Thomas
  Carnan vs the Stationers' Company".
* Thirteen Towers of Chankillo: en.wikipedia.org/wiki/Chankillo (Casma, 13 towers, 300 m, c. 250 BC, solstice
  sunrises, a day or two, 2007 Science paper, UNESCO 2021).
* The Reckoning of Time: en.wikipedia.org/wiki/The_Reckoning_of_Time and /Bede (725 / about 723, computus, tides,
  chronicle ch. 66, Jarrow); en.wikipedia.org/wiki/Anno_Domini (Dionysius 525, Bede's use and spread of AD).
* Gamelan Forge: en.wikipedia.org/wiki/Gamelan (Borobudur 8th c. relief instruments, Majapahit, Guntur Sari and Guntur Madu at Sekaten, UNESCO
  15 Dec 2021); bronze 10 copper : 3 tin (Lindsay 1979, quoted in Spiller, Gamelan: The Traditional Sounds of
  Indonesia); hot forging, five days for a large gong, spiritual danger: thejakartapost.com 2012-07-11 "Forging gamelan
  in Central Java", omeka-s.grinnell.edu MusicalInstruments.
* Organ Builder's Workshop: en.wikipedia.org/wiki/Pipe_organ (Winchester 400 pipes, two players, 70 blowers; Halberstadt
  1361, 20 bellows, 10 men, fist keys, first chromatic layout; Schnitger, Silbermann).
* Harpsichord Workshop: en.wikipedia.org/wiki/Ruckers (Mechelen, Guild of St Luke 1579, Joannes b. 1578, Andreas b.
  1579, about 35 by Joannes, ravalement, Taskin).
* Piano Manufactory: en.wikipedia.org/wiki/Broadwood_and_Sons (Shudi 1728, Broadwood joiner, partner, about 2,500 a year
  in the 1850s, Beethoven's six-octave piano 1817).
* Cremona Violin Makers: en.wikipedia.org/wiki/Amati (Andrea d. 1577, violin family, 38-instrument French court set, 14
  survive; Nicolo, pupils); en.wikipedia.org/wiki/Antonio_Stradivari (1,116 made, about 650 survive, golden period
  1700-1725, d. 1737); UNESCO 2012: en.wikipedia.org/wiki/Traditional_violin_craftsmanship_in_Cremona.
* Cristofori's Pianoforte: en.wikipedia.org/wiki/Bartolomeo_Cristofori (1655 Padua, 1688 Ferdinando, 1700 inventory
  wording, escapement and check, Maffei 1711, pianos of 1720 / 1722 / 1726 in New York, Rome, Leipzig).
* Anatomy Theatre: en.wikipedia.org/wiki/Anatomical_Theatre_of_Padua (January 1595, Fabrici, funnel, de Brosses 1739 up
  to 500 students); en.wikipedia.org/wiki/Anatomical_theatre (Leiden 1596, Bologna 1637, Uppsala 1663 Rudbeck). Winter
  dissections, paying public and the Leiden skeletons with mottoes: standard history of the Leiden theatre (not
  re-fetched; the Leiden article URL returned 404).
* Anatomical Wax Workshop: en.wikipedia.org/wiki/Clemente_Susini (Fontana 1771, Leopold, chief modeller 1782, more than
  2,000 models, Joseph II 1780, 1781-1786, mules, 1,192 at the Josephinum).
* Dissecting Room: en.wikipedia.org/wiki/Anatomy_Act_1832 (Murder Act 1752, resurrectionists, West Port murders and the
  1828 committee, unclaimed bodies from hospitals, prisons, workhouses, inspectors, end of the trade).
* Vesalius' Fabrica: en.wikipedia.org/wiki/De_humani_corporis_fabrica (June 1543, Basel, Oporinus, seven books, age 28,
  250+ illustrations, Titian's studio, about 300 errors of Galen, the letter to Oporinus, 700+ copies).
* Akhi Lodge: en.wikipedia.org/wiki/Akhiya and /Futuwwa (brotherhoods, leader chosen by members, evening pooling of
  earnings, Ibn Battuta 1333 and his praise, Ahi Evran d. 1261 at Kirsehir, patron of tanners and craftsmen, Ottoman
  reorganisation into guilds).
* Masterpiece Hall: en.wikipedia.org/wiki/Masterpiece (Nuremberg goldsmiths 1531-1572: columbine cup, steel seal die,
  set gold ring; Aberdeen 1579 "masterstik"; London Goldsmiths' Company, supervision in its hall, still required).
* Journeymen's Hostel: en.wikipedia.org/wiki/Journeyman_years (three years and a day, 50 km, unmarried and free of debt,
  dress, return with the same sum, Gesellenherberge); en.wikipedia.org/wiki/Compagnons_du_Devoir (Tour de France,
  six months to a year, cayenne kept by a mere).
* Mechanics' Institute: en.wikipedia.org/wiki/Mechanics%27_institute (Edinburgh 16 Oct 1821, chemistry, 452 within a
  month, Glasgow and London 1823, Birkbeck, over 700 in England by 1850, Hobart 1827, libraries, industrialists).
* Trade School: CUNY Academic Works, New York Trade School Photographs (founded 1881 by Richard Tylden Auchmuty,
  1831-1893; Morgan endowment; state charter; renamed 1961; merged 1971 into New York City Community College, named
  New York City College of Technology in 2002 - review finding 3).
* Conservatoire des Arts et Metiers: en.wikipedia.org/wiki/Conservatoire_national_des_arts_et_m%C3%A9tiers (10 Oct 1794,
  Gregoire's wording, Saint-Martin-des-Champs, opened 1802, 25 Nov 1819 chairs: Dupin, Clement, Say; Foucault
  pendulum).
* Cooperative Store: the Rochdale principles as below; adulteration and cash trading are the Pioneers' stated reasons
  (sheffield.coop wiki "Origins", archive.grocer.coop "Co-op Principles Then and Now").
* Cooperative Dairy: en.wikipedia.org/wiki/Hjedding_Dairy_Museum (10 June 1882, Olgod, moved 1905, museum 1948, steam
  engine, separator); separator 1878/9 and spread: muse.jhu.edu article 757219; "hundreds" rests on the figure of 676 by
  1890 (Southland News 16 Jan 1925, paperspast) - deliberately not printed as a number.
* Union Hiring Hall: historylink.org files 1278 and 1391, foundsf.org "The Hiring Hall", libcom.org (Brecher): the
  shape-up, the 1934 strike (9 May - 31 July, 83 days), the San Francisco general strike, the arbitration award with
  union dispatchers elected yearly.
* Fair Trade Cooperative: en.wikipedia.org/wiki/Stichting_Max_Havelaar (15 Nov 1988, UCIRI coffee, Solidaridad);
  fairtrade.net obituary of Frans van der Hoff (UCIRI the first fair-trade coffee producers' organisation). The year of
  UCIRI's founding is written as "the early 1980s" because I could not confirm 1983.
* Platform Cooperative: en.wikipedia.org/wiki/Platform_cooperative (2014 coinage, New School conference November 2015,
  Barcelona programme 2015, definition).
* Rochdale Pioneers: en.wikipedia.org/wiki/Rochdale_Society_of_Equitable_Pioneers; moneyweek.com "21 December 1844";
  28 founders mostly weavers, registration 24 Oct 1844, 31 Toad Lane, butter, sugar, flour, oatmeal, earlier failures
  (1833), principles, ICA 1937, museum.
* Maison du Peuple: en.wikipedia.org/wiki/Maison_du_Peuple_(Brussels) (Horta, 1896-1899, opened 2 April 1899, white cast
  iron, functions by floor, hall for over 2,000, demolished 1965, protest of over 700 architects). Belgian Workers'
  Party founded 1885: standard.
* Venture Capital Firm: en.wikipedia.org/wiki/American_Research_and_Development_Corporation (1946 Boston, Doriot,
  Flanders, Compton, first true VC firm, 1957 70,000 dollars for 70 percent of DEC, 355 million by 1971).
* Startup Incubator: en.wikipedia.org/wiki/Business_incubator; thebatavian.com and nyrej.com (Mancuso obituary): Massey-
  Harris closure, 18 percent unemployment, 1959, short leases and shared services, the chicken remark, first incubator.
* Garage Workshop: en.wikipedia.org/wiki/HP_Garage (367 Addison Avenue, 1938-1939, audio oscillator HP 200A, coin toss,
  Disney's eight oscillators for Fantasia, landmark No. 976 in 1987).
* Coworking Space: en.wikipedia.org/wiki/Coworking (1990s hackerspaces, San Francisco 2005, doubling 2006-2015, 2017
  counts US 3,205 and Asia 3,975).
* Crowdfunding Platform: en.wikipedia.org/wiki/Crowdfunding (1885 pedestal: over 160,000 donors, 0.15 to 250 dollars,
  over 100,000 dollars; Marillion 1997, 60,000 dollars; 89 million in 2010, 2.66 billion in 2012, over 34 billion in 2015).
* Halle Freyssinet: en.wikipedia.org/wiki/Station_F (Halle Freyssinet, opened 1929, rail freight depot, Station F June
  2017, 34,000 m2, up to 1,000 start-ups, 3,000 desks). Freyssinet as pioneer of prestressed concrete: standard.

No quotations are used in this batch (buildings carry no quote texts).
