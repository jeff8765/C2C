# Batch JA - projects of all ages (round 8 "Crescendo")

Author: r8-ja, 2026-11-14. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family "World, projects, Almanac"), `ROUND8_GUIDE.md`
12.5, `ENGINE_FACTS_R8_ENDGAME.md` 4 and template 8d, round 2's batch `staging\PJ` as the model.

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_JA_CIV4ProjectInfo.xml` | 14 projects `PROJECT_HZ_<NAME>` (generated) |
| `XML\GameText\Modules\Horizons\Horizons_JA_CIV4GameText.xml` | 42 keys: name, `_PEDIA`, `_STRATEGY` of each project (generated) |
| `art_JA.tsv` | 28 rows: `icon` + `splash` per project, id `hz_proj_<name>` (generated) |
| `_work\gen_ja.py` | the generator: ONE table (`PROJECTS`) holds every name, number and text; switch `USE_STRATEGY` |
| `_work\verify_ja.py` | the batch checker (rules R1-R14, listed in its docstring) |
| `_work\table_ja.md` | the design table below, written by the generator |

## Review (r8-rev-world, 2026-11-15, `content\r8\review\REVIEW_JA.md`: ACCEPTED WITH FIXES) - done

1. Treaties made distinct (finding 1, values as the reviewer proposed): Montreal = world health 1 + research 5 (own
   health dropped); Paris = world health 1 + world happiness 1 (own health and gold dropped); Law of the Sea = world
   trade routes 1 + gold 5 (was 10) + maintenance -5; Polio unchanged. New checker rule R14: no two projects of the batch,
   and no JA project and a live project (core + PJ), carry the same set of effects. R14 found two more twins the review
   had not listed, and both were changed: Al-Ma'mun (research 10 = Transit of Venus, PJ) now research 10 + gold 5;
   Square Kilometre Array (research 15 = Gaia) now research 15 + culture 5. Break test: restoring those two and the old
   Paris set gives exactly three R14 errors.
2. Al-Ma'mun text: "their figure lies within about 15 percent of the true one and perhaps much closer" (finding 2).
3. Polio text: "In 2011 there were 650 confirmed cases, and 223 the year after." (finding 3).
4. Optional finding 6 taken: Corpus Juris now says the Novels were mostly issued in Greek and that the Code, the Digest
   and the Institutes were written in Latin.
Strategy sentences of Montreal, Paris, Law of the Sea, Al-Ma'mun and SKA rewritten to match the new effects.

## Validation (last runs, 2026-11-15)

* `python _work\verify_ja.py` -> `verify_ja: 14 projects (6 before the Renaissance, G68 4, G69 4), 42 text keys, 28 art
  rows - 0 errors`. Break tests: ten planted faults (wrong cost, `bSpaceship`, a used technology, a percent sign, world
  health 2, a wrong movie define, a taken name ...) all reported; the R14 test above.
* `python content\r8\tools_wip\validate_r8.py staging\JA` -> `ERRORS: 0 WARNINGS: 0` (`round 8: 175 plan technologies
  known (from the plan); 106 rules`), round-8 project rules included (cost x8, an effect, map category, no spaceship).
* `python content\r8\research\coordinator\names_r8.py --batch JA` -> `batch JA: 0 clash(es)`.
* `python tools\hz_validate.py staging\JA` -> `ERRORS: 16 WARNINGS: 0`, all of one kind, the live tool's "tag used by
  live projects at least twice" rule: 14 x `<Strategy>` (no live project has one; kept by the coordinator's decision,
  2026-11-14), 1 x `<iWorldTradeRoutes>` (Law of the Sea; live use: the Internet), 1 x `<iWorldHappiness>` (Paris; live
  use: Longevity). All three are read by `CvProjectInfo::read` (CvInfos.cpp 17031 -> `CvInfoBase::read` line 179 for
  Strategy; lines 17068 / 17072 for the two world tags), applied by `CvTeam::processProjectChange` (CvTeam.cpp: every
  living player `changeWorldHappiness`, `changeTradeRoutes`), valued by `CvCityAI::AI_projectValue` (CvCityAI.cpp 6350,
  6352) and whitelisted by the round-8 validator (`_ENGINE_OK8['ProjectInfo']`). The Strategy panel is shown by
  `Assets\Python\Screens\Pedia\PediaProject.py` 99-103.
* On 2026-11-14 `validate_r8.py` crashed with a RecursionError (`Report8.__init__` calling the patched `HV.Report`);
  reported to r8-tools-val, fixed by them the same day.

## What the batch is

Fourteen great undertakings, six of them before the Renaissance (the mod has no project before the Renaissance at
all), four great science collaborations (theme G68) and four treaties for the planet (theme G69). None sits in the
Transhuman or Stellar era (the destiny batches own those). Every technology is a LIVE enabled technology (no round-8
technology: their cost columns were not final when this was written, and live ones keep the cost rule exact).

| Type | name | technology (era, live column, cost column) | iCost | scope | effect |
|---|---|---|---|---|---|
| PROJECT_HZ_ASTRONOMICAL_DIARIES | Astronomical Diaries of Babylon | Astrology (Ancient, x31, cost col 30) | 1536 | world | +5 percent research, +5 percent culture in all own cities; Clay +50 percent build speed |
| PROJECT_HZ_JULIAN_CALENDAR | Julian Calendar Reform | Calendar (Classical, x36, cost col 35) | 1872 | world | +5 percent gold, +1 happiness in all own cities |
| PROJECT_HZ_XIPING_STONE_CLASSICS | Xiping Stone Classics | Calligraphy (Classical, x37, cost col 36) | 1944 | world | +5 percent research, +10 percent culture in all own cities; Stone +50 percent build speed |
| PROJECT_HZ_CORPUS_JURIS_CIVILIS | Corpus Juris Civilis | Civil Service (Medieval, x44, cost col 42) | 2400 | world | +5 percent gold, +5 percent culture, -5 percent maintenance in all own cities |
| PROJECT_HZ_MEASURE_OF_THE_EARTH | Al-Ma'mun's Measure of the Earth | Surveying (Medieval, x45, cost col 43) | 2480 | world | +5 percent gold, +10 percent research in all own cities; Brass Ingots +50 percent build speed |
| PROJECT_HZ_FISH_SCALE_REGISTERS | Fish-Scale Registers | Cartography (Medieval, x50, cost col 47) | 2848 | team | +5 percent gold, -5 percent number-of-cities maintenance in all own cities; Paper +50 percent build speed |
| PROJECT_HZ_LAW_OF_THE_SEA | Law of the Sea Convention | Deep Sea Exploration (Atomic, x87, cost col 80) | 10760 | world | +5 percent gold, -5 percent maintenance in all own cities; +1 trade route in every city in the world |
| PROJECT_HZ_MONTREAL_PROTOCOL | Montreal Protocol | Ecology (Atomic, x87, cost col 80) | 10760 | world | +5 percent research in all own cities; +1 health in every city in the world |
| PROJECT_HZ_POLIO_ERADICATION | Polio Eradication Initiative | Molecular Biology (Atomic, x88, cost col 81) | 11280 | world | +1 happiness in all own cities; +1 health in every city in the world |
| PROJECT_HZ_PARIS_AGREEMENT | Paris Agreement | Renewable Energy (Information, x97, cost col 88) | 15400 | world | +1 health in every city in the world; +1 happiness in every city in the world |
| PROJECT_HZ_CENSUS_OF_MARINE_LIFE | Census of Marine Life | Conservation Biology (Information, x96, cost col 87) | 14760 | world | +10 percent research, +5 percent culture in all own cities |
| PROJECT_HZ_GAIA_STAR_SURVEY | Gaia Star Survey | Exoplanet Discovery (Information, x97, cost col 88) | 15400 | world | +15 percent research in all own cities |
| PROJECT_HZ_EVENT_HORIZON_TELESCOPE | Event Horizon Telescope | Imaginary Physics (Information, x101, cost col 91) | 17640 | world | +10 percent research, +10 percent culture in all own cities |
| PROJECT_HZ_SQUARE_KILOMETRE_ARRAY | Square Kilometre Array | Amplified Wavelengths (Nanotech, x117, cost col 106) | 33160 | world | +15 percent research, +5 percent culture in all own cities; Fiber Optic Cables +50 percent build speed |

Themes: G68 = Census of Marine Life, Gaia, Event Horizon Telescope, Square Kilometre Array. G69 = Law of the Sea,
Montreal Protocol, Polio Eradication Initiative, Paris Agreement. The early six answer the guide's examples: a calendar
reform (Julian), a great survey of the realm (Fish-Scale Registers), a canon of texts (Xiping Stone Classics; Corpus
Juris Civilis is the canon of law), plus two early science collaborations (Babylon's diaries, al-Ma'mun's survey).

## Decisions

1. **Rules followed** (ENDGAME 4b / 8d, PJ): `iCost` = 8 x house cost base at the technology's frozen cost column
   (`content\r7\cost_columns.tsv` + `survey\house_cost_rule.txt`; the PJ costs reproduce exactly with the same code);
   `MAPCATEGORY_EARTH` on all; no `bSpaceship`, no `VictoryPrereq` / thresholds; one of `iMaxGlobalInstances` /
   `iMaxTeamInstances` = 1. No technology carries another live or staged project.
2. **Effects**: CommerceModifiers, iGlobalHappiness, iGlobalHealth, iWorldHealth, iGlobalMaintenanceModifier,
   iNumCitiesMaintenanceModifier, BonusProductionModifiers, and since the review iWorldHappiness (Paris) and
   iWorldTradeRoutes (Law of the Sea), both used once by live projects, read and applied by the engine and whitelisted
   by the round-8 validator. Still not used: iTechShare, iInflationModifier, AnyonePrereqProject (the Montreal Protocol
   could have required anyone's Geophysical Year).
3. **AI**: `CvCityAI::AI_projectValue` ignores maintenance modifiers (PJ notes), so every project also carries a
   commerce, happiness or health effect the AI counts (verify R8).
4. **Envelope**: at or below live projects of nearby columns (PJ's list: Transit of Venus x54 research 10; Encyclopedia
   x57 research 15; Geophysical Year x88 research 10; Internet x95 10/10/10; Cure for Cancer x95 health 2, happy 1,
   world health 2; Longevity x116 25/10/10). Before the Atomic era at most +10 percent of one commerce; happiness,
   health and the world effects +1. The treaties for the planet carry world effects (health, happiness, trade routes)
   because a treaty helps every city in the world; no two effect sets repeat (verify R14, review finding 1).
5. **World vs team**: named historical undertakings are world projects (one in the game), as live convention and PJ;
   the Fish-Scale Registers are a team project (every realm can survey its own land, like PJ's Cassini Survey).
6. **Subjects left out because the game has them**: Treaty of Kadesh, Domesday Book, Tripitaka Koreana (round-1/2
   World Wonders); the Antarctic Treaty (the pedia of round 2's "Antarctic World Park" WW opens with it); the Outer
   Space Treaty (the subject of round 7's technology Space Law, its quote and the Solar Compact civic); Earth Microbiome
   Project (dropped for room; a fifth G68 candidate).
7. **Strategy panel** (`USE_STRATEGY`, see Validation): on - the coordinator's decision of 2026-11-14.
8. **Art ids and defines**: id `hz_proj_<name>` (guide 1.3). Button `Art/Interface/Buttons/Horizons/hz_proj_<name>.dds`
   in the project XML; splash `<MovieDefineTag>ART_DEF_MOVIE_HZ_<NAME></MovieDefineTag>` (the house rule of PJ, of the
   validator's wonder rule and of `art\build_art.py` `movie_suffix`: the Type without `PROJECT_`). **The art build must
   map `hz_proj_<name>` to `PROJECT_HZ_<NAME>`** (today `load_r6_batch` finds a project only as `PROJECT_` + the upper-case
   id, which would be `PROJECT_HZ_PROJ_<NAME>`) and write `MovieArtInfo` `ART_DEF_MOVIE_HZ_<NAME>` with
   `<Path>Art/Movies/Horizons/hz_proj_<name>.dds</Path>`. No building `BUILDING_HZ_<NAME>` exists anywhere (verify R11),
   so these movie defines cannot clash with a wonder's.

## Engine facts used (read myself or from the facts files)

* `CvProjectInfo::read` (CvInfos.cpp 17027) starts with `CvInfoBase::read` (172-183: Type, Description, Civilopedia,
  Help, Strategy, Button). PediaProject.py 99-112 shows Strategy and Civilopedia.
* Tags, effects, AI and cost: ENGINE_FACTS_R8_ENDGAME 4a-4c and PJ notes part 1 (effects in `CvTeam::processProjectChange`,
  applied when the count rises; world effects reach every living player).
* Bonus types used are live (`names_existing_r8.tsv`, not dead): Clay, Stone, Brass Ingots, Paper, Fiber Optic Cables.

## Sources (every fact in the texts)

1. **Astronomical Diaries** - Wikipedia "Babylonian astronomical diaries" (Sachs and Hunger edition, vol. I 652-262 BC,
   vol. III 164-61 BC; six commodities barley, dates, mustard, cress, sesame, wool; Euphrates levels; most tablets in the
   British Museum, "several hundred"); livius.org "Astronomical Diaries" (oldest tablet 652/651, youngest 61/60 BCE;
   positions of Moon and planets, eclipses, solstices, equinoxes; the diary on Gaugamela, 1 October 331; Alexander's
   death 11 June 323). "Raw material of mathematical astronomy" follows the Goal-Year Texts and Almanacs of the same
   edition (vols. VI-VII), which were derived from such records.
2. **Julian Calendar** - Wikipedia "Julian calendar": proposed 46 BC, in force 1 January 45 BC; Sosigenes (Pliny);
   46 BC of 445 days, "the last year of confusion"; pontifices added leap days every three years, Augustus let twelve
   years pass (Macrobius); 365.25 days, a day in about 128 years; Gregory XIII 1582; still used by parts of the Eastern
   Orthodox Church.
3. **Xiping Stone Classics** - Wikipedia "Xiping Stone Classics" (175-183, Emperor Ling, Cai Yong's petition against
   alteration, 46 stelae, 200,000 characters, about 2.5 m high, cinnabar, Imperial Academy outside Luoyang, seven
   classics, destroyed after the Han, fragments survive); Wikipedia "Cai Yong" ("set the canon for future generations");
   Wikipedia "Kaicheng Stone Classics" and "Stele Forest" (twelve classics 833-837, now in the Beilin Museum, Xi'an).
   Not used: the "thousand carriages a day" story (Hou Hanshu, Cai Yong's biography) - not found in a checkable source.
   The list of the seven classics differs between sources; the text names only four that all agree on.
4. **Corpus Juris Civilis** - Wikipedia "Corpus Juris Civilis" (527 accession, work begun six months later, Tribonian;
   Code 7 April 529, second edition 534; Digest 533 from 38 jurists; Institutes 21 / 30 December 533; Novels, most of
   them in Greek (review finding 6); the three main parts in Latin;
   recovery in northern Italy about 1070, Pepo and Irnerius at Bologna; basis of civil law and of the Napoleonic Code;
   the title first in Gothofredus's edition of 1583); Wikipedia "Digest (Roman law)" (Deo auctore 15 December 530,
   sixteen commissioners under Tribonian, "over 1,500 books" into fifty).
5. **Al-Ma'mun's Measure of the Earth** - Observatoire de Paris, Etymological Dictionary of Astronomy, "Ma'mun's method"
   (dictionary.obspm.fr; reign 813-833; desert of Sinjar 19 farsangs from Mosul; two crews north and south until the noon
   Sun changed by one degree, measured twice; 56 to 57 Arabic miles; from Biruni's Tahdid); MacTutor "Al-Biruni:
   Coordinates of Cities" (Biruni used the 56 2/3 figure); Muslim Heritage "Ali ibn Isa al-Asturlabi" (with Khalid in
   the Sinjar expedition); Ibn Yunus's report via Sanad ibn Ali (Khalid's measurement near Tadmor/Palmyra); Wikipedia
   "Earth's circumference" (around AD 830; "within 15 percent of the modern value, and possibly much closer"; unit
   uncertain; the method limited the accuracy to about 5 percent; Biruni "accepted the value from the al-Ma'mun
   expedition") - the text uses the source's own words (review finding 2). The sources disagree on who went where; the text says "in the account that al-Biruni preserved" and
   "other accounts".
6. **Fish-Scale Registers** - Wikipedia "Fish-Scale Registers" (documented from the 12th century; 1368 Imperial
   University students to western Zhejiang; 1387 nationwide update; owner, dimensions, area; four land categories;
   the name; with the Yellow Registers the two records of property, taxes set from the Yellow Registers; Zhang Juzheng's
   cadastre 1581, basis of Ming and Qing records); Wikipedia "Yellow Registers" (first national compilation 1381).
7. **Law of the Sea Convention** - Wikipedia "United Nations Convention on the Law of the Sea" (UNCLOS III 1973-1982;
   Montego Bay 10 December 1982; in force 16 November 1994; 12 nm, 200 nm; the Area as common heritage of mankind under
   the ISA; ITLOS Hamburg; Pardo 1967; BBNJ agreement adopted 19 June 2023, 60th ratification 19 September 2025, in force
   January 2026); isa.org.jm "About ISA" (Kingston, established 16 November 1994). Transit passage through straits:
   Part III of the convention.
8. **Montreal Protocol** - Wikipedia "Montreal Protocol" (16 September 1987; 1 January 1989; CFCs, halons; Vienna
   Convention 1985 signed by twenty nations; Molina and Rowland 1974; Farman, Gardiner, Shanklin 1985 Halley Bay; Kigali
   2016; Antarctic recovery about 2066); UNEP Ozone Secretariat treaty status (ozone.unep.org): on 16 September 2009 the
   Vienna Convention and the Montreal Protocol became the first treaties in UN history to achieve universal ratification.
   Not used: Kofi Annan's "most successful international agreement" line (the work it comes from was not checked).
9. **Polio Eradication Initiative** - Wikipedia "Global Polio Eradication Initiative" (1988 after the World Health
   Assembly resolution; WHO, Rotary, CDC, UNICEF, Gates Foundation; oral vaccine; surveillance of paralysis; 350,000
   cases in 125 countries in 1988; endemic only in Afghanistan and Pakistan as of 2021); CDC, MMWR "Progress Toward
   Eradication of Polio - Worldwide, January 2011-March 2013" (PMC4604928: "from 650 in 2011 to 223 in 2012"; the
   reviewer's correction of Wikipedia's loose "by 2012"); CIDRAP and WHO statements of 24 October 2019 (type 3
   eradicated; type 2 certified in 2015).
10. **Paris Agreement** - Wikipedia "Paris Agreement" (adopted by consensus 12 December 2015 at Le Bourget; well below
    2 C, pursue 1.5 C; NDCs every five years; signed by 175 parties on 22 April 2016; in force 4 November 2016; global
    stocktake; first synthesis report September 2023 found the world not on track). Kyoto 1997 binding targets for the
    industrial (Annex B) countries; Rio 1992 for the UNFCCC. The United States' withdrawals are left out on purpose
    (politics of the day; nothing in the text depends on them).
11. **Census of Marine Life** - Wikipedia "Census of Marine Life" (2000-2010; about 2,700 scientists from more than 80
    countries; more than 540 expeditions, about 9,000 days at sea; more than 6,000 potential new species, 1,200
    described; about US$650 million, Sloan Foundation US$75 million; first census released in London in 2010; OBIS over
    30 million records); Block et al., Nature 2011, and Wikipedia "Tagging of Pacific Predators" (the Census's tagging
    project: tuna, sharks, seabirds, seals).
12. **Gaia** - Wikipedia "Gaia (spacecraft)" (launch 19 December 2013, Soyuz from Kourou; L2, 1.5 million km; successor
    of Hipparcos; science ended 15 January 2025, passivated 27 March 2025; DPAC; Gaia BH1 about 1,600 light-years;
    Gaia-Enceladus merger about 10 billion years ago; DR4 / DR5 to come); ESA Gaia DR3 page (13 June 2022, 1,811,709,771
    sources).
13. **Event Horizon Telescope** - ESO press release eso1907 (10 April 2019; 2017 campaign at 1.3 mm; ALMA, APEX, IRAM
    30-m, JCMT, LMT, SMA, SMT, SPT on volcanoes in Hawaii and Mexico, mountains in Arizona and the Sierra Nevada, the
    Atacama and Antarctica; more than 200 researchers; M87 55 million light-years, 6.5 billion solar masses; the shadow
    "predicted by Einstein's general relativity"); Wikipedia "Event Horizon Telescope" (eight telescopes at six sites;
    atomic clocks; hard drives flown to MIT Haystack and MPIfR; Sgr A* 12 May 2022, 27,000 light-years).
14. **Square Kilometre Array** - Wikipedia "Square Kilometre Array" (SKAO founded in Rome, March 2019, by seven
    countries; Jodrell Bank headquarters; construction began 5 December 2022; SKA-Low first image March 2025 with 1,000
    antennas; science goals incl. cosmic dawn, gravity, cosmic magnetism, "Cradle of Life"; data rates); skao.int
    "Telescopes" (131,072 SKA-Low antennas on Wajarri Yamaji land at Inyarrimanha Ilgari Bundara, the CSIRO Murchison
    Radio-astronomy Observatory; 197 SKA-Mid dishes in the Karoo) and skao.int "SKA-Mid" (MeerKAT's dishes integrated;
    the 64 MeerKAT dishes per several sources).

No quotation is used anywhere in the batch.

## Unsure

* Al-Ma'mun: the accounts disagree on places and teams (Sinjar, Palmyra-Raqqa; Wikipedia even names al-Khwarizmi as
  leader); the text keeps to the Biruni account and hedges the rest. Accuracy of the result is uncertain (stated).
* Xiping: the Wikipedia list of the seven classics conflicts with others (Filial Piety vs Gongyang); only four are
  named. "About two and a half metres" is Wikipedia's figure.
* Diaries: "one of them notes the death of Alexander" rests on livius.org's discussion of the diaries (BM 45962, the
  diary of 323 BC) - widely cited, not checked in the edition itself.
* Polio "door to door" is the usual description of the campaigns; not in the fetched page word for word.
* Paris gives its builder nothing of its own (world health and world happiness only, as the review asked): the AI
  still values it (`AI_projectValue` counts world effects weighted by its attitude to the others), but a player may
  rank it low. Intended: the treaty is a gift to everyone.
* Untested in the game (as every project of the pack): splash and button exist only after the art build (decision 8);
  until then the button is the game's missing-art square and the completion movie has no picture.

## Not done / for the coordinator

* Nothing open in the batch. On the install checklist (coordinator, 2026-11-14): the art build's project rule for
  `hz_proj_` ids (decision 8). `USE_STRATEGY` stays on (decision 7).
