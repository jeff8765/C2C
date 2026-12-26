# Batch CP - the Altar (round 8 "Crescendo"): notes

Author `r8-cp`, 2026-11-15. Thread: religion and philosophy as ideas and institutions (schools of thought,
toleration, ethics, philosophy's institutions). No temple or shrine of a living religion; nothing of round 7's
Monasticism / Reformation (batch TU) rebuilt. Theme G23 (faculties) used for the two faculties.

Files (all written by `_work\gen_cp.py`; never hand-edit):
`Modules\Horizons\Horizons_CP_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_CP_CIV4GameText.xml`,
`techs_CP.tsv`, `art_CP.tsv` (28 rows), `rehome_CP.tsv` (header only), `gp_names_CP.tsv` (12), `hints_CP.json` (2).
Checker `_work\verify_cp.py`. Read-only helpers of my own: `_work\look_names.py`, `_work\dump_live.py`, `_work\near.py`.

Checks (last run): `verify_cp: 15 buildings (NW 2, REG 9, WW 4; 2 for space cities, Envoy slots on 3), 7
technologies, 0 problems`; `validate_r8.py staging\CP`: `ERRORS: 0   WARNINGS: 0`; `names_r8.py --batch CP`:
`0 clash(es)` (near matches only: "Caves", "Theology", "Academy", "Tsiolkovsky's Greenhouse" ...).

## Plan as used (TECH_PLAN_R8.tsv, read 2026-11-15)

Asceticism (Anc, col 31) < Reincarnation; Scholasticism (Med, 46) < Monasticism; Toleration (Ren, 54) < Reformation;
Comparative Religion (Ind, 70) < Psychoanalysis; Cosmism (Ind, 70) < Comparative Religion; Bioethics (Ato, 85) <
Genetics; Astroethics (Ste, **126**) < **Planetary Terraforming**. The Astroethics row changed while I wrote (was col
125 < Astroecology): costs follow the plan automatically; the pedia now names Planetary Terraforming. Each tech pedia
names its prerequisite and the live tech it leads to (the checker tests both).

## What I made

| Type (BUILDING_HZ_...) | name | class | tech | cost | effect |
|---|---|---|---|---|---|
| ASCETICS_RETREAT | Ascetics' Retreat | REG | Asceticism | 200 | +1 happy, +1 culture, 1 Great Prophet point; never obsolete |
| BARABAR_CAVES | Barabar Caves | WW | Asceticism | 1200 | +3 culture (doubles), +1 happy in every city with an Ascetics' Retreat (BuildingHappinessChanges, player-wide: CvPlayer.cpp 7593), Prophet 2; pop 4 + Retreat |
| DISPUTATION_HALL | Disputation Hall | REG | Scholasticism | 344 | +3 research, +1 culture, +8 education; needs Library |
| FACULTY_OF_THEOLOGY | Faculty of Theology | REG | Scholasticism | 344 | +1 research, +2 culture, 2 Priest slots, +5 education; needs Disputation Hall |
| WHITE_DEER_GROTTO_ACADEMY | White Deer Grotto Academy | WW | Scholasticism | 2064 | +5 research, +3 culture (doubles), 2 Scientist slots, +20 education, Scientist 2; pop 6 + Disputation Hall |
| REFUGEES_QUARTER | Refugees' Quarter | REG | Toleration | 455 | +2 production, +2 gold, 1 Merchant slot, iRevIdxLocal -5 |
| IBADAT_KHANA | Ibadat Khana | WW | Toleration | 2730 | +5 culture (doubles), **2 Envoy slots**, iAnarchyModifier -25 (player-wide: CvPlayer.cpp 7514; civic AND religion changes, 8668/8763), Statesman 2; pop 8 + Disputation Hall or Faculty of Theology |
| FACULTY_OF_RELIGIOUS_STUDIES | Faculty of Religious Studies | REG | Comparative Religion | 870 | +3 research, +3 culture, +10 education; needs University |
| **CAPSTONE_ALTAR** | World's Parliament of Religions | NW (capstone) | Comparative Religion | 1740 | every Ascetics' Retreat +1 culture, Disputation Hall +1 research, Faculty of Religious Studies +1 research +1 culture; +5 culture, **2 Envoy slots**, Prophet 2, tourism 4, tradition promotion; needs 3 Retreats, 2 Disputation Halls, 1 Faculty of Religious Studies (counts scale with map size) |
| COSMIST_CIRCLE | Cosmist Circle | REG | Cosmism | 870 | +2 research, +2 culture, +3 research more once Rocketry is known (TechCommerceChanges = hundredths of flat commerce, CvCity.cpp 11988), Scientist 1; needs Library |
| TSIOLKOVSKY_HOUSE | Tsiolkovsky House | WW | Cosmism | 5220 | +6 research, +3 culture (doubles), iSpaceProductionModifier 25 (live 5-50), Scientist 2, education 10; pop 8 + Cosmist Circle |
| RESEARCH_ETHICS_COMMITTEE | Research Ethics Committee | REG | Bioethics | 1685 | +1 health, +4 research, -5 disease; needs Hospital / Medical Clinic / Laboratory / Biology Lab |
| HASTINGS_CENTER | Hastings Center | NW | Bioethics | 3370 | +8 research, +3 culture, every Research Ethics Committee +2 research, Great Doctor 2, education 10; needs Research Ethics Committee + University in the city |
| SETTLEMENT_ETHICS_COUNCIL | Settlement Ethics Council | REG, space | Astroethics | 9105 | +2 happy, CommercePerPopChanges culture 50 (0.5 per citizen, about 170 at 340 citizens), **1 Envoy slot**, iRevIdxLocal -10 |
| HALL_OF_QUIET | Hall of Quiet | REG, space | Astroethics | 9105 | iHappinessPercentPerPopulation 5 (about 17 at 340 citizens), +20 culture, iRevIdxLocal -5 |

Quotas (guide 4.1, T = 7): ordinary 9 (every technology has one), World Wonders 4, National Wonders 2 (capstone +
the Hastings Center, a famous institution that is not a World Wonder), units 0 (no technology of the thread plainly
brings a unit the mod lacks). Space buildings: the two Astroethics buildings list every Sol category (CISLUNAR LUNAR
MARTIAN VENUSIAN JOVIAN TITANIC SOLAR_SYSTEM, as round 7's TJ did), iHurryCostModifier 10000, cost = the table at the
plan's cost_col (R8-B13). Earth buildings iHurryCostModifier 100. No ObsoleteTech anywhere (the capstone needs a
never-obsolete prerequisite; Ascetics' Retreat is it, and all of them still exist in some form today).

Capstone (guide 4.3): National Wonder, Comparative Religion (4th of 7), no ObsoleteTech, no replacement, bNeverCapture,
PrereqAmountBuildings of three own ordinary buildings of earlier or the same technology, strengthens exactly those
(GlobalBuildingExtraCommerces), `FreePromoTypes` with `PROMOTION_HZ_TRADITION_ALTAR` behind `USE_TRADITION = True`,
emitted immediately before `MapCategoryTypes`. Buildable in every later era. It is a prerequisite of the Concord's
first station (DC).

Envoy hook (guide 3 item 3): `SPECIALIST_HZ_ENVOY` slots on three buildings - Ibadat Khana 2 (a house of dialogue
where Akbar received envoys of other faiths, the Jesuits from Goa among them), the capstone 2 (an assembly of
faiths), Settlement Ethics Council 1 (an ethics council of many worlds). Block exactly as `staging\YS\specialists_YS.tsv`.

Technology effects (techs_CP.tsv): only Toleration carries one, `iHappiness:1` (one of seven; the plain meaning).

Balance notes: numbers sit inside the live envelope of the same columns (looked at: Yoga School, Grove, Cloud
Observer's Hut, Astrology School at col 29-33; Monastery School, Inventor's Workshop, Cartographer's Shop, Court
Chaplain's Office at 44-49; Research Seminar, Normal School, Legal Aid Office, MRI Lab, Mechanical Organs Lab, Biology
Lab at Ind/Ato; Nalanda Mahavihara, University of Sankore, Munster Hall of Peace, Humboldt University, Royal
Geographical Society, Institut de France for wonders and capstones; FutureBuildings and TJ's Orbital Arbitration Court
for space). The Ibadat Khana's -25 anarchy equals the Munster Hall of Peace's (round 7) and EU University of Bologna's;
both stack if a player owns all three (live has -100 on one building, so the engine copes).

## Decisions and deviations

* **Formal Logic** of the scout page is not in the plan; I did not use it. Logic appears in the Faculty of Theology
  pedia (the arts faculty) only.
* **Interplanetary Society** (scout's idea for Cosmism) is taken in substance by round 7's "British Interplanetary
  Society" (TD, National Wonder): Cosmism instead has the **Cosmist Circle** (the philosophers' circle; the 1924 Moscow
  society appears in its pedia as what grew from it).
* **Planetary Protection Office** dropped: batch VB plans a civic "Planetary Protection" (CIVICS_PLAN_R8.tsv);
  **Planetary Parks of Mars** dropped: the pack's "Planetary Park" (batch AB, a space building at natural wonders) exists. Astroethics therefore has two space
  ordinary buildings and no wonder.
* **Chambers of the Edict** (Nantes' bipartisan courts) dropped: I could not verify them (no source reachable).
  Toleration's ordinary building is the **Refugees' Quarter** (Edict of Potsdam, verified).
* Scholasticism wonder: **White Deer Grotto Academy** rather than the Nizamiyya of Baghdad (the live House of Wisdom
  already stands for Baghdad learning; the Nizamiyya and al-Ghazali are in the technology pedia).
* No religion, civic or state-religion gates anywhere (AUTHOR_GUIDE rule 5); the checker enforces it.
* Re-homes: none. Searched live building names for ethic, interfaith, dialog, freedom, toler, secular, philosoph,
  theolog, ascet, hermit, cosmi, religio, faith, moral, conscien, quiet, medita: no live building's subject IS one of
  the seven technologies (Seminary and Church School are Theology's; Hermitage is a museum; The Noosphere is a Stellar
  megastructure). `rehome_CP.tsv` holds the header only.
* Suggestion for the coordinator / civics batches (not a re-home row: rehome_check.py answers "CIVIC_HZ_RELIGIOUS_
  TOLERATION is a CivicInfo, not a building or unit"): round 7's civic **Religious Toleration** (TV, on Reformation,
  col 53) would sit naturally on **Toleration** (col 54), as the scout page says.

## Doubts

* Settlement Ethics Council culture 50 per citizen and Hall of Quiet 5 percent happiness per citizen are sized for
  megacities (ROUND3_GUIDE scale); a reviewer may want them smaller.
* Barabar Caves gives +1 happiness in every city with an Ascetics' Retreat, from the Ancient era on; it is a cheap
  building, so this is the strongest early effect of the batch (TK's Strasbourg clock does the same for Townclocks).
* The capstone's prerequisite counts (3 / 2 / 1) scale with map size (no bForceNoPrereqScaling), as TK's did.
* "Abba Moses" quotation: the wording is the one Wikipedia ("Desert Fathers", "Selected excerpts") prints; I could
  not see which translator it follows (it is the older English style; Benedicta Ward's 1975 version reads differently).
  The saying itself is genuine (Apophthegmata Patrum, alphabetical collection, Moses 6).

## Quotations and their sources

| tech | quotation | source |
|---|---|---|
| Asceticism | "Sit in thy cell and thy cell will teach thee all." - Abba Moses | Apophthegmata Patrum (Sayings of the Desert Fathers), Moses; text as in Wikipedia "Desert Fathers", Selected excerpts |
| Scholasticism | "Through doubting we come to questioning and through questions we perceive the truth." - Peter Abelard | Sic et Non, prologue (c. 1121), trans. W. J. Lewis from Boyer and McKeon's edition (1976), Fordham Medieval Sourcebook; "And indeed," left out |
| Toleration | "To kill a man is not to protect a doctrine, it is to kill a man." - Sebastian Castellio | Contra libellum Calvini (1554, printed 1612): "Hominem occidere, non est doctrinam tueri, sed hominem occidere"; English as in Wikipedia "Sebastian Castellio" |
| Comparative Religion | "He who knows one, knows none." - Max Mueller | Introduction to the Science of Religion (1873; Royal Institution lectures 1870), Lecture I, adapting Goethe's paradox about languages |
| Cosmism | "One should live not for oneself nor for others but with all and for all." - Nikolai Fyodorov | Filosofiya obshchago dela I, 118 n. 5, as quoted by T. Zakydalsky and the Internet Encyclopedia of Philosophy (iep.utm.edu/fedorov) |
| Bioethics | "The voluntary consent of the human subject is absolutely essential." - The Nuremberg Code, 1947 | principle 1, judgment of 20 August 1947, U.S. v. Brandt (Wikipedia "Nuremberg Code") |
| Astroethics | "All practical steps should be taken to ensure that Mars be not biologically contaminated." - COSPAR, Resolution 26, 1964 | COSPAR Resolution 26 (1964), as quoted in Wikipedia "Planetary protection" |

(Tsiolkovsky's "cradle" sentence was my first choice for Cosmism; it is already used in the live tech texts.)

## Sources of the facts (fetched 2026-11-15 unless marked)

* Sramanas, Magadha, yoga in the same ascetic circles (Samuel): Wikipedia "Sramana". Desert Fathers: Anthony c. 270,
  died 356, "the desert had become a city", Nitria / Kellia / Scetis in groups of two to six, Pachomius' first
  organised monastery: Wikipedia "Desert Fathers".
* Barabar Caves (Bihar, 24 km north of Gaya, Barabar 4 + Nagarjuni 3 caves, Ashoka's 12th / 19th regnal years,
  Dasaratha's "hermitage for the most pious Ajivikas", mirror polish and echo, Lomas Rishi arch with elephants, names
  chiselled out; rainy-season shelter reading): Wikipedia "Barabar Caves".
* Scholasticism (method, Anselm "father", Aquinas Summa 1265-74, monastic schools): Wikipedia "Scholasticism"; Sic et
  Non c. 1121, 158 questions, exercise book: Wikipedia "Sic et Non"; universities Bologna 1088, Paris c. 1150, Oxford
  1167, arts and the three higher faculties, theology only at Paris / Oxford / Cambridge / Rome until the mid-14th
  century, up to twelve years, lectures on Lombard's Sentences: Wikipedia "Medieval university"; Nizamiyya 1065,
  al-Ghazali from July 1091: Wikipedia "Al-Nizamiyya of Baghdad"; Zhu Xi 1130-1200, li and qi, exams 1313-1905, White
  Deer Grotto 1179: Wikipedia "Zhu Xi". Disputations, quodlibet: Wikipedia "Scholasticism" (the master's
  "determination" is the standard term of the medieval disputatio - general knowledge, worded loosely).
* White Deer Grotto Academy (Mount Lu, Li Bo d. 831 and his white deer, Southern Tang school, academy after 960,
  Taizong's books, Zhu Xi's rebuilding on the Qufu plan 1179, opened 1180, rules, lecturers incl. Lu Jiuyuan, about
  eight centuries): Wikipedia "White Deer Grotto Academy". Lu Jiuyuan's disagreement with Zhu Xi: general knowledge.
* Toleration: Warsaw Confederation 28 January 1573, one of the first European acts of religious freedom: Wikipedia
  "Warsaw Confederation"; Edict of Nantes April 1598, freedom of conscience, revoked October 1685: Wikipedia "Edict of
  Nantes"; Castellio 1515-1563, De haereticis 1554, Servetus executed Geneva October 1553: Wikipedia "Sebastian
  Castellio". Ashoka's rock edicts urging respect for other faiths (Rock Edict XII) and Locke's Letter of 1689:
  general knowledge (both standard).
* Refugees' Quarter: Edict of Potsdam 29 October 1685, its terms, about 20,000 Huguenots, Jean Harlan's tobacco
  business: Wikipedia "Edict of Potsdam".
* Ibadat Khana: built 1575 at Fatehpur Sikri, Din-i Ilahi with about 18 adherents, 1980s excavation by K. K. Muhammed:
  Wikipedia "Ibadat Khana"; meetings lapsed within a year and resumed 1578, Dastur Meherji Rana of Navsari 1578,
  discussions ended about 1582, Akbar's delegation to Goa 1579 and the Jesuits' arrival 1580 (28 February or 4 March
  by different sources): web search results (worldhistory.org, ucanews, dawn.com summaries) and Wikipedia "Rodolfo
  Acquaviva". "At first only Muslim scholars": standard account (general knowledge).
* Comparative religion: Mueller 1823-1900, Oxford, Sacred Books of the East (50 volumes): Wikipedia "Max Mueller";
  1870 lectures / 1873 book, the maxim and Goethe: Hartford Institute "Encyclopedia of Religion and Society" and the
  book's text (jainqq.org) via search; Netherlands 1876 law: Wikipedia "Religious studies"; Tiele Leiden 1877,
  Gifford Lectures 1896-98: Wikipedia "Cornelis Petrus Tiele"; Reville College de France 1880, EPHE section 1886:
  museeprotestant.org "Albert Reville" and Wikipedia "Albert Reville" (via search). Frazer 1890, James 1902: general
  knowledge.
* World's Parliament of Religions (11-27 September 1893, World's Congress Auxiliary Building = Art Institute, Bonney,
  Barrows, Vivekananda, Dharmapala, Soyen Shaku, Virchand Gandhi, first organised interfaith gathering, council
  incorporated 1989, 1993 over 8,000, later cities): Wikipedia "Parliament of the World's Religions".
* Cosmism: Fyodorov 1829-1903, Rumyantsev Museum librarian, Tsiolkovsky three years in the library under his guidance,
  Dostoevsky / Tolstoy / Solovyov, posthumous Philosophy of the Common Task by Peterson and Kozhevnikov: Wikipedia
  "Nikolai Fyodorov (philosopher)"; editions 1906 and 1913 given away free: IEP "Nikolai Fedorovich Fedorov";
  Vernadsky's noosphere, Tsiolkovsky 1903 "first serious scientific work on space travel": Wikipedia "Russian cosmism";
  Society for Studies of Interplanetary Travel, May 1924, about 200 members incl. Tsiolkovsky, debate 4 October 1924:
  Wikipedia "Society for Studies of Interplanetary Travel".
* Tsiolkovsky House: hearing lost at 9 (scarlet fever), self-taught, Kaluga 1892, rocket trains 1929, space stations,
  airlocks, closed-cycle systems, died 19 September 1935: Wikipedia "Konstantin Tsiolkovsky"; house bought 1904 on
  the Oka, 1908 flood and upper floor, museum 1936, German occupation 1941, part of the cosmonautics museum since 1967:
  rusmania.com, kaluga tourist pages and Wikipedia "Tsiolkovsky State Museum of the History of Cosmonautics" (via
  search). The ear trumpet in the splash brief: general knowledge (photographs).
* Bioethics: Jahr 1927, Potter 1970, Helsinki 1964, Belmont 1979: Wikipedia "Bioethics"; Nuremberg Code 20 August 1947,
  ten points: Wikipedia "Nuremberg Code"; Hastings Center 1969 as Institute of Society, Ethics and the Life Sciences,
  Hastings-on-Hudson then Garrison, first institution of interdisciplinary bioethics, Report 1970, four early topics:
  Wikipedia "The Hastings Center" (founders not named in the text: I could not confirm whether both have died);
  Asilomar February 1975, about 140 biologists, lawyers and physicians, voluntary guidelines: Wikipedia "Asilomar
  Conference on Recombinant DNA"; Tuskegee 1932-1972, National Research Act 1974, IRB names: Wikipedia "Institutional
  review board".
* Astroethics: "space ethics, also called astroethics", Race and Randolph's four principles, Zubrin: Wikipedia "Space
  ethics"; Zubrin's sentence and McKay's 2002 proposal: Wikipedia "Ethics of terraforming"; NAS 1958, COSPAR 1959 and
  Resolution 26 (1964), Outer Space Treaty Article IX, Lunar Receiving Laboratory quarantine: Wikipedia "Planetary
  protection".
* Hall of Quiet: UN meditation room re-opened 1957, planned by Hammarskjold in every detail, benches, 6.5-ton iron ore
  block from the King of Sweden and a Swedish mining company, Bo Beskow's abstract mural: un.org/depts/dhl/dag/
  meditationroom.htm; "regardless of their faith, creed, or religion": Wikipedia "Dag Hammarskjold".
* Great people (gp_names_CP.tsv): dates of Abelard, Bayle, Vivekananda, Virchand Gandhi, Jahr and Potter are general
  knowledge (the rest are from the pages above); none is in names_existing_r8.tsv (Aquinas, Anselm, Ghazali, Vernadsky,
  Tsiolkovsky and Zander are live already and were left out).

## Not done / open

* Nothing missing from the guide's list for a thread. No units (none fits; 0 allowed).
* The web search budget of the session ran out mid-way; the remaining facts were checked by fetching reference pages
  directly. Facts marked "general knowledge" above are standard but were not re-fetched.
