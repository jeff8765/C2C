# Batch JB - projects of all ages (round 11 "Grandeur")

Author: r11-jb, 2026-11-28. Brief: `content\r11\AUTHOR_BRIEF_R11.md` (team-lead task: about 24 projects, Classical to
Stellar, at least 2 per era Classical-Transhuman), PRIMER 4.0 / 4.13 / 5 / 6, `content\r8\ENGINE_FACTS_R8_ENDGAME.md`
4b + template 8d; model batches `staging\JA` (round 8) and `staging\PJ` (round 2); DECISIONS_R11 1-10; THREAD_NOTES 1-3,
6, 9, 11.

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_JB_CIV4ProjectInfo.xml` | 26 projects `PROJECT_HZ_<NAME>` (generated) |
| `XML\GameText\Modules\Horizons\Horizons_JB_CIV4GameText.xml` | 78 keys: name, `_PEDIA`, `_STRATEGY` per project (generated) |
| `art_JB.tsv` | 52 rows: `icon` + `splash` per project, id `hz_proj_<name>` (generated) |
| `_work\gen_jb.py` | the generator: ONE table (`PROJECTS`) holds every name, number and text; prices read from the plan at every run |
| `_work\verify_jb.py` | the batch checker (rules J1-J13 in its docstring) |
| `_work\table_jb.md` | the design table below, written by the generator |
| `_work\factcheck_JB.md` | the fact check: verdict per claim, corrections made, memory-only facts for the reviewer |

## The batch (from `_work\table_jb.md`, 2026-11-28)

Counts by era: Classical 3, Medieval 3, Renaissance 3, Industrial 5, Atomic 3, Information 4, Nanotech 2, Transhuman 3 =
26 (the census had 2 / 3 / 4 / 2 projects in the first four of these eras, so they get 14 of the 26). Team 1, world 25.
Three chains (AnyonePrereqProject): Julian Calendar Reform (JA) -> Gregorian Calendar Reform; Yongle Encyclopedia ->
Siku Quanshu; General Bathymetric Chart -> Seabed 2030. Nothing in the Stellar era (11 destiny projects live there).

| Type | name | technology (era, new-grid column, cost column) | iCost | scope | needs | effect |
|---|---|---|---|---|---|---|
| PROJECT_HZ_PINAKES | Pinakes of Callimachus | TECH_HZ_ACADEMIES (CLASSICAL, x40, cc 36) | 1944 | world |  | +5 percent research; tech share 3 |
| PROJECT_HZ_QIN_MEASURES | Qin Unification of Measures | TECH_CURRENCY (CLASSICAL, x36, cc 33) | 1728 | world |  | +10 percent gold, -5 percent number-of-cities maintenance |
| PROJECT_HZ_EDICTS_OF_ASHOKA | Edicts of Ashoka | TECH_HZ_PROVINCIAL_ADMINISTRATION (CLASSICAL, x42, cc 38) | 2088 | world |  | +5 percent culture, +1 happiness |
| PROJECT_HZ_ASSIZE_OF_BREAD_AND_ALE | Assize of Bread and Ale | TECH_GUILDS (MEDIEVAL, x51, cc 45) | 2656 | team |  | +5 percent gold, +1 health |
| PROJECT_HZ_ALFONSINE_TABLES | Alfonsine Tables | TECH_HZ_NAKED_EYE_OBSERVATORIES, fallback TECH_ALGEBRA (MEDIEVAL, x57, cc 49) | 3040 | world |  | +10 percent research, -10 percent distance maintenance |
| PROJECT_HZ_YONGLE_ENCYCLOPEDIA | Yongle Encyclopedia | TECH_PAPER (MEDIEVAL, x53, cc 46) | 2752 | world |  | +5 gold, +5 research, +10 culture (percent) |
| PROJECT_HZ_GREGORIAN_CALENDAR | Gregorian Calendar Reform | TECH_ASTRONOMY (RENAISSANCE, x63, cc 52) | 3400 | world | anyone: JULIAN_CALENDAR | +5 gold, +5 research (percent), +1 happiness |
| PROJECT_HZ_BILLS_OF_MORTALITY | London Bills of Mortality | TECH_HZ_POLITICAL_ARITHMETIC, fallback TECH_HZ_PROBABILITY (RENAISSANCE, x69, cc 56) | 3960 | world |  | +10 percent research, +1 health |
| PROJECT_HZ_SIKU_QUANSHU | Siku Quanshu | TECH_HZ_ENCYCLOPEDISM (RENAISSANCE, x70, cc 57) | 4120 | world | anyone: YONGLE_ENCYCLOPEDIA | +5 research, +15 culture (percent) |
| PROJECT_HZ_BALMIS_EXPEDITION | Balmis Expedition | TECH_HZ_VACCINATION (INDUSTRIAL, x79, cc 62) | 5040 | world |  | +5 percent culture, +1 health; +1 health in every city in the world |
| PROJECT_HZ_CARTE_DU_CIEL | Carte du Ciel | TECH_HZ_ASTROPHOTOGRAPHY, NOW ON fallback TECH_PHOTOGRAPHY (INDUSTRIAL, x79, cc 62) | 5040 | world |  | +5 gold, +10 research, +5 culture (percent) |
| PROJECT_HZ_POLAR_YEAR | First International Polar Year | TECH_HZ_POLAR_EXPLORATION, NOW ON fallback TECH_METEOROLOGY (INDUSTRIAL, x83, cc 66) | 5920 | world |  | +5 gold, +10 research (percent), +1 health |
| PROJECT_HZ_BATHYMETRIC_CHART | General Bathymetric Chart of the Oceans | TECH_HZ_OCEANOGRAPHY (INDUSTRIAL, x80, cc 63) | 5240 | world |  | +10 gold, +5 research (percent), -5 percent distance maintenance |
| PROJECT_HZ_LABOUR_CONFERENCE | First International Labour Conference | TECH_HZ_INTERNATIONAL_ORGANIZATIONS (INDUSTRIAL, x88, cc 70) | 6960 | world |  | +1 happiness; +1 happiness in every city in the world |
| PROJECT_HZ_MARSHALL_PLAN | Marshall Plan | TECH_APPLIED_ECONOMICS (ATOMIC, x100, cc 75) | 8640 | world |  | +15 percent gold; +1 happiness in every city in the world |
| PROJECT_HZ_GEORGETOWN_DEMONSTRATION | Georgetown Demonstration | TECH_HZ_MACHINE_TRANSLATION, NOW ON fallback TECH_HZ_INFORMATION_THEORY (ATOMIC, x102, cc 76) | 9040 | world |  | +10 research, +15 espionage (percent) |
| PROJECT_HZ_SIXTH_BUDDHIST_COUNCIL | Sixth Buddhist Council | TECH_HZ_SELF_DETERMINATION, NOW ON fallback TECH_MINORITY_RIGHTS (ATOMIC, x109, cc 82) | 11800 | world |  | +15 percent culture, +1 happiness |
| PROJECT_HZ_RINDERPEST_ERADICATION | Rinderpest Eradication | TECH_HZ_LIVESTOCK_GENOMICS, fallback TECH_GENETIC_BIOCHEMISTRY (INFORMATION, x128, cc 92) | 18440 | world |  | +10 percent gold; +1 health in every city in the world |
| PROJECT_HZ_OTTAWA_TREATY | Ottawa Treaty | TECH_DISASTER_ROBOTS (INFORMATION, x135, cc 98) | 23880 | world |  | +10 percent culture; +1 happiness in every city in the world |
| PROJECT_HZ_SEABED_2030 | Seabed 2030 | TECH_UNMANNED_NAVAL_VEHICLES (INFORMATION, x124, cc 89) | 16040 | world | anyone: BATHYMETRIC_CHART | +5 gold, +15 research (percent), -5 percent distance maintenance |
| PROJECT_HZ_MARS_SAMPLE_RETURN | Mars Sample Return | TECH_PLANETARY_EXPLORATION (INFORMATION, x121, cc 87) | 14760 | world |  | +15 percent research, +1 happiness |
| PROJECT_HZ_HUMAN_CELL_ATLAS | Human Cell Atlas | TECH_REGENERATIVE_MEDICINE (NANOTECH, x147, cc 107) | 34520 | world |  | +15 percent research, +1 health |
| PROJECT_HZ_EARTH_MICROBIOME | Earth Microbiome Project | TECH_DESIGNER_MICROBIOLOGY (NANOTECH, x149, cc 109) | 37240 | world |  | +15 percent research; +1 health in every city in the world |
| PROJECT_HZ_LASER_BROOM | Laser Broom | TECH_HZ_ORBITAL_DEBRIS_REMEDIATION (TRANSHUMAN, x161, cc 119) | 55240 | world |  | +15 percent gold, -10 percent maintenance (Earth + space) |
| PROJECT_HZ_LISA | Laser Interferometer Space Antenna | TECH_UNIFICATION_PHYSICS (TRANSHUMAN, x153, cc 111) | 40440 | world |  | +20 research, +10 culture (percent) (Earth + space) |
| PROJECT_HZ_ENCELADUS_ORBILANDER | Enceladus Orbilander | TECH_HZ_OCEAN_WORLDS (TRANSHUMAN, x153, cc 111) | 40440 | world |  | +20 research, +5 culture (percent), +1 happiness (Earth + space) |

All effects "in all own cities" unless stated. The generator prints `FALLBACK: <project> -> <tech>` for every project
whose draft technology the plan does not hold yet (4 today: Carte du Ciel, Polar Year, Georgetown, Sixth Council).

## Decisions

1. **Rules followed** (ENDGAME 4b / 8d, JA, ROUND11_GUIDE 4.2): `iCost` = 8 x `rule_REG` of `content\r8\cost_levels_r8.tsv`
   at the technology's cost column (round-7/8/11 technologies from `TECH_PLAN_R11.tsv`, live ones from
   `content\r7\cost_columns.tsv`), cross-checked against `survey\house_cost_rule.txt` (verify J2; Xiping and Al-Ma'mun
   of JA reproduce with the same code). Every technology is at new-grid column 36 or later. No `bSpaceship`, no
   victory tags, no `BonusProductionModifiers` (not on the brief's short list), no yields, no building prerequisites.
2. **Draft homes with live fallbacks.** Seven projects name a `must` technology of the draft as their true home; the
   generator uses it when `TECH_PLAN_R11.tsv` holds it and the named live fallback (technology AND price) otherwise -
   no provisional prices. Placed today: Naked-Eye Observatories, Political Arithmetic, Livestock Genomics. On fallback:
   Astrophotography -> Photography, Polar Exploration -> Meteorology, Machine Translation -> Information Theory,
   Self-Determination -> Minority Rights. Re-run `gen_jb.py` after the plan is final; `verify_jb.py` J7 then re-checks
   that no other project shares the new technology.
3. **World or team.** 25 world projects: each is one named historical undertaking that happened once (as JA and PJ).
   1 team project, the Assize of Bread and Ale: every realm can regulate its own bread and ale once (pattern of PJ's
   Cassini Survey and JA's Fish-Scale Registers); the English statute is the model, not a unique event.
4. **Chains use `AnyonePrereqProject`, not `PrereqProjects`.** `PrereqProjects` counts the OWN team's projects
   (`CvPlayer::canCreate`, ENDGAME 4b), so on world projects only the builder of stage 1 could ever build stage 2. The
   history behind the three chains is "anyone continues what anyone began": the Siku Quanshu editors drew on the
   surviving Yongle volumes, Seabed 2030 is a programme of the GEBCO chart, and the Gregorian reform corrected the
   Julian calendar. Engine, read myself: `CvInfos.cpp` 17120 (read) and 17248 (resolved in pass 3, so the order of files
   does not matter), `CvPlayer.cpp` 7008 (`getProjectCreatedCount` of the prerequisite must be > 0), `CvGameTextMgr.cpp`
   24399 (help line `TXT_KEY_PROJECTHELP_REQUIRES_ANYONE`). No live project uses the tag (first use); `validate_r11`
   accepts it. Risk: if nobody ever builds stage 1, stage 2 never opens; the first stages are cheap world projects the AI
   values (`CvCityAI::AI_projectValue` adds 10 per project a later one needs). **Reviewer (r11-rev-m1):** that +10
   counts only `PrereqProjects` (CvCityAI.cpp 6336-6339), not `AnyonePrereqProject`; the first stages are valued by
   their own effects. Texts changed in review: `_work\review_JB.md`.
5. **Map categories**: `MAPCATEGORY_EARTH` on all; the three Transhuman space-science projects (Laser Broom, LISA,
   Orbilander) also `MAPCATEGORY_CISLUNAR` + `MAPCATEGORY_SOLAR_SYSTEM`, the set of the destiny projects (DS DV DK DC),
   so the orbital cities of the player's Sol game can build them.
6. **Effects** only from the short list; every project carries something `AI_projectValue` counts (commerce, happiness,
   health, world effects, tech share; verify J11). No two projects of the batch, and no JB project and a live project
   (core 25 + 41 pack projects of rounds 2 and 8), carry the same set of effects (verify J8; it caught Polar Year =
   Bills of Mortality, fixed with +5 gold). First uses in the pack: `iTechShare` on a Horizons project (live: core
   Encyclopedia 2; Pinakes 3 = techs known by three met teams, weaker than the later Encyclopedia), `iDistanceMaintenance
   Modifier` (read and applied: `CvTeam::processProjectChange` -> `changeDistanceMaintenanceModifier`; the AI ignores it,
   so those projects also carry research or gold).
7. **Envelope** (JA decision 4 extended): before the Atomic era at most 10 percent of one commerce except the two great
   Renaissance compilations' culture (Siku 15, like Theory of Evolution's research 15 at the same column) and +1 for
   happiness, health and world effects; Atomic and Information 15 (Marshall gold 15 = the Gaia / SKA research level);
   Nanotech 15; Transhuman 20 (core Longevity 25/10/10 and Theory of Everything 10/25 sit earlier and cheaper; the
   destiny projects of the same era are weaker but form chains toward victories). World effects only +1.
8. **Strategy panel** on (`USE_STRATEGY`, JA decision 7). Strategy texts have no digits.
9. **Art**: id `hz_proj_<name>`; Button `Art/Interface/Buttons/Horizons/hz_proj_<name>.dds`; splash
   `ART_DEF_MOVIE_HZ_<NAME>` (JA decision 8; `art\build_art.py` maps `hz_proj_` ids to `PROJECT_HZ_`). No building
   `BUILDING_HZ_<NAME>` of these names exists, so the movie defines cannot clash with a wonder's (names check 0 clashes).
10. **Names** (`names_r11.py --batch JB`: 0 clashes). Subjects dropped because the game already holds them: Universal
    Declaration of Human Rights (core World Wonder "Human Rights Declaration"), Human Connectome Project (HN building),
    Habitable Worlds Observatory (building), Challenger Expedition (HI building), Tabula Rogeriana (HC building),
    Interstellar Probe (Pepper2000 building / unit), Solar Gravitational Lens (AO building), Project Daedalus (AO),
    Golden Record (SR). Left out because another batch already tells the story: Peace of Westphalia (TJ's Munster Hall of
    Peace), General Postal Union / penny post (RU's UPU Monument and Postal Reform text, BQ's Solar Postal Union, CD's
    quote), Fifth Buddhist Council (PB's Kuthodaw Pagoda; the Sixth Council stands alone), Metre Convention (CD's
    Pavillon de Breteuil), Antarctic Treaty (round 2's Antarctic World Park pedia; JA's reason), Nansen passport (RM's
    Refugee Protection text). Left for room: Codex Alimentarius (RB's idea), Truce of God, Kampung Improvement, Chartist
    Petition, a national anthem, the Moscow-Washington Hotline (spare technology), Antarctic Treaty.

## Validation (last runs, 2026-11-28)

* `python staging\JB\_work\verify_jb.py` -> `verify_jb: 26 projects (Clas 3 Medi 3 Rena 3 Indu 5 Atom 3 Info 4 Nano 2
  Tran 3), 78 text keys, 52 art rows - 0 errors`. Break test: a wrong cost, `bSpaceship`, a technology that carries a
  live project, an unknown `AnyonePrereqProject` and digits in a strategy text were all reported (6 errors), then the
  generator restored the files.
* `python tools\validate_r11.py staging\JB` -> `ERRORS: 0  WARNINGS: 0` (files: ProjectInfo x1, TEXT x1; 78 text keys).
* `python tools\names_r11.py --batch JB` -> `batch JB: 0 clash(es)`.

## Sources (every fact in the texts; pages fetched 2026-11-28 by a page-fetch helper, verdicts in `_work\factcheck_JB.md`)

Wikipedia (en) unless stated. "Memory" = a well-known fact the fetched page did not state; listed for the reviewer.

1. **Pinakes of Callimachus** - "Pinakes", "Callimachus" (120 books; classes rhetoric, law, epic, tragedy, comedy, lyric,
   history, medicine, philosophy; alphabetical; life, works, opening words; lost; Ptolemy II; Aristophanes of
   Byzantium "updated the Pinakes").
2. **Qin Unification of Measures** - "Qin dynasty", "Qin Shi Huang" (221 BC; weights and measures; Ban Liang; standard
   axle length; small seal script under Li Si; the page's note that strict standardisation may be a later Han notion -
   hence "historians still debate how far the reform reached"; fall 206 BC). Square hole of the Ban Liang: memory.
3. **Edicts of Ashoka** - "Edicts of Ashoka", "Ashoka", "Major Rock Edicts", "James Prinsep" (all claims confirmed,
   incl. Rock Edict 13's 100,000 slain and 150,000 deported, Prinsep 1837, the lion capital as State Emblem).
4. **Assize of Bread and Ale** - "Assize of Bread and Ale" (loaf and ale tied to grain prices; fines; in force until the
   beginning of the 19th century, then abolished in London). Date 1266: the page's category only (memory: 51 Hen. III).
5. **Alfonsine Tables** - "Alfonsine tables" (Judah ben Moses ha-Cohen and Isaac ben Sid; Toledan Tables; only the
   Castilian canons survive; Paris version after 1320; printed 1483; three centuries; Copernicus; Prutenic Tables
   1551). End of reign 1284 and al-Zarqali as the Toledan Tables' author: memory.
6. **Yongle Encyclopedia** - "Yongle Encyclopedia" (1403, 1404, 1408; 2,169 scholars; 22,937 rolls in 11,095 volumes;
   370 million characters; copy 1562-1567; original lost; fewer than 400 volumes survive).
7. **Gregorian Calendar Reform** - "Gregorian calendar" (ten days; Lilius; Clavius; Inter gravissimas 24 February 1582;
   4 / 15 October; century rule; Spain, Portugal, much of Italy; Britain 1752, Russia 1918, Greece 1923).
8. **London Bills of Mortality** - "Bills of mortality", "John Graunt" (1592-95 then from 1603; searchers generally
   elderly women; haberdasher; 1662; population estimate; life table; last bill 28 September 1858, superseded by the
   Registrar General's returns). More boys than girls and Petty's "political arithmetic": memory.
9. **Siku Quanshu** - "Siku Quanshu" (ordered 1772; four branches; Ji Yun, more than 361 scholars; 1782; 3,593 titles in
   other counts 3,461 - the text says "about three and a half thousand"; 36,381 volumes; 3,826 copyists; seven sets;
   2,855 books banned; four sets survive). Lost works recovered from the Yongle Encyclopedia: memory.
10. **Balmis Expedition** - "Balmis Expedition" (all claims confirmed: A Coruna, Maria Pita, 30 November 1803, 22
    orphans, arm to arm, Isabel Zendal, Puerto Rico, Venezuela, Cuba, Mexico, Philippines, Macao, Canton, Salvany died
    1810, first international health expedition).
11. **Carte du Ciel** - "Carte du Ciel" (April 1887; Amedee Mouchez; 17-20 observatories; same astrographs; two series;
    women measurers; last plate 1950, catalogue published to 1964; chart never completed; proper motions).
12. **First International Polar Year** - "International Polar Year", "Karl Weyprecht" (1875 proposal; Franz Josef Land;
    died 1881; Neumayer; 1882-83; eleven nations, 12 Arctic + 2 sub-Antarctic stations; weather, geomagnetism, aurora;
    1932-33; IGY 1957-58). Greely's Lady Franklin Bay station as the American station of the year: memory.
13. **General Bathymetric Chart of the Oceans** - "General Bathymetric Chart of the Oceans" (1903, an international group
    under Prince Albert I of Monaco; 1905 printing; five paper editions; IHO and IOC). The earlier draft's 1899
    congress, 24 sheets and 1921 transfer were NOT found and were taken out.
14. **First International Labour Conference** - "International Labour Conference", "International Labour
    Organization", "Hours of Work (Industry) Convention, 1919" (Washington, opened 29 October 1919; six conventions;
    8-hour day / 48-hour week; 193 conventions to date). Constitution phrase and minimum age 14: memory (ILO
    Constitution preamble; Convention C5).
15. **Marshall Plan** - "Marshall Plan" (5 June 1947; sixteen nations; 3 April 1948; about 13 billion dollars - the page
    also gives other totals; counterpart funds; OEEC; Soviet refusal). "Cure rather than a mere palliative" and "the
    initiative must come from Europe" are the speech's words: memory.
16. **Georgetown Demonstration** - "Georgetown-IBM experiment" (7 January 1954; IBM 701; more than sixty sentences; 250
    words; six rules; "three or five years"; ALPAC 1966). New York: memory (IBM's head office).
17. **Sixth Buddhist Council** - "Sixth Buddhist council" (17 May 1954 - 24 May 1956; the Great Cave at Kaba Aye; U Nu;
    2,500 monks from eight countries; the Fifth Council at Mandalay 83 years earlier; Chattha Sangayana).
18. **Rinderpest Eradication** - "Rinderpest" (80-90 percent of cattle; programme from 1994; last case Kenya 2001;
    declared eradicated 2011; second after smallpox; Plowright's vaccine). Arrival in the Horn of Africa in the late
    1880s: memory.
19. **Ottawa Treaty** - "Ottawa Treaty", "International Campaign to Ban Landmines" (six NGOs 1992; ICRC; Canada 1996;
    title; Oslo 18 September 1997; Ottawa 3 December 1997; in force 1 March 1999; obligations; US, China, Russia not
    parties; Poland, Lithuania, Latvia, Estonia and Finland withdrew, completed December 2025 - February 2026).
20. **Seabed 2030** - "General Bathymetric Chart of the Oceans" (Nippon Foundation and GEBCO formed Seabed 2030; launched
    2016 per that page, 2017 per other accounts - the text says "the middle of the 2010s"; 6 percent at the start; 27.3
    percent in June 2025); seabed2030.org (the partnership).
21. **Mars Sample Return** - "Mars sample-return mission", "Perseverance (rover)" (18 February 2021; ten tubes at Three
    Forks from 21 December 2022; NASA-ESA plan; cost about 7 then 11 billion dollars; cancelled by the United States in
    2026 - single source).
22. **Human Cell Atlas** - "Human Cell Atlas" (2016; more than 3,600 members in 102 countries; November 2024 Nature
    collection of more than 45 studies).
23. **Earth Microbiome Project** - earthmicrobiome.ucsd.edu (founded 2010 as a crowd-sourced effort; standardised
    collection, sequencing and analysis). The 2017 Nature analysis (Thompson et al., "A communal catalogue reveals
    Earth's multiscale microbial diversity"; 27,751 samples from 97 studies by memory) was behind a login: the text
    says only "tens of thousands of samples from dozens of studies".
24. **Laser Broom** - "Laser broom", "Space debris" (ORION, 1990s, 1996 paper; pulsed ground laser ablating the surface
    and lowering the perigee; 1-10 cm debris; space-based proposals; "proposed"). The NASA / US Air Force sponsorship of
    the first draft was NOT found and was taken out.
25. **Laser Interferometer Space Antenna** - "Laser Interferometer Space Antenna" (three spacecraft, 2.5 million km
    arms, trailing the Earth; LISA Pathfinder 2015-2017; adopted 25 January 2024; NASA partner; launch 2035). First
    detection of gravitational waves in 2015: memory (GW150914).
26. **Enceladus Orbilander** - "Enceladus Orbilander", "Enceladus" (plumes 2005; salts, silica, organics; concept report
    14 October 2020; about 1.5 years in orbit, 2 years landed; second flagship priority after the Uranus Orbiter and
    Probe in the 2022 decadal survey).

No quotation is used as a quotation; the ILO and Marshall phrases are paraphrased into the sentence.

## Unsure

* The seven memory-only facts above (factcheck section 3) are widely known but were not on the fetched pages.
* Mars Sample Return's 2026 cancellation rests on one page; the text is written so that the project still makes sense
  (the tubes wait on Mars).
* Siku Quanshu's number of works differs between sources (3,461 / 3,503 / 3,593); the text gives a round figure.
* Laser Broom / LISA / Orbilander in space cities: built from the destiny projects' map set, never tested in the game.
* `AnyonePrereqProject` is a first use in the whole game (engine path read, not seen in play).

## For other batches

* Stories (EA-EC): the Greely expedition at Lady Franklin Bay (rescue 1884); the Balmis boys (an event choosing whom to
  vaccinate next); "the tubes on Mars" (a late quest for a space city).
* A Codex Alimentarius (1963) world project if JB gets a second round (RB's idea, left for room).

## Not done / for the coordinator

* Nothing open in the batch. When `TECH_PLAN_R11.final` exists: re-run `_work\gen_jb.py` and `_work\verify_jb.py` (the
  four fallback projects move to their draft technologies if the plan holds them).
