# Round 8 - engine facts: religions, corporations, font glyphs, lighter "belief" classes

Agent `r8-res-faith`, 2026-11-14. Sources: DLL source `HZ\engine\c2c\Sources` (file :: function / line), live XML
(comment-blanked), bench outputs of earlier real runs. Tags: **READ** = seen in source / XML, **RUN** = seen in an
earlier real game run (file cited), **GUESS** = inference. Helper scripts and tables:
`HZ\content\r8\research\r8-res-faith\` (`rel_table.md`, `corp_table.md`, `footprint_*.txt`, `font_rel_cells.py`,
sheet `rows0_16_GameFont.png`).

## 0. Verdict

1. **Religions: SAFE as module XML, max 21 more** (cap 50 = `GAMEFONT_TGA_RELIGIONS`; 29 live, TGA 0-28). File
   `Horizons_<B>_CIV4ReligionInfo.xml`, unique contiguous `iTGAIndex` 29, 30, ... Saves map by Type; a new religion in
   the old save starts unfounded but foundable. Screens / Python / AI are count-generic. ~15-20 entries each (1.3).
2. **Founding (the trap):** only the FIRST team to discover `TechPrereq` founds, one religion per tech; Divine Prophets
   is OFF in the player's save -> **each new religion needs its own NEW tech**. Live founding techs are `bGlobal`
   (one civ only) LEAVES with `FirstFreeProphet`: a religion tech must not be a main-tree prerequisite - an explicit
   exception to the "techs into the main tree" preference (2.4).
3. **Shrine: SAFE via a `UNIT_PROPHET` merge entry** (Type + ReligionSpreads + Buildings + `FormationType`; lists are
   united, READ; the pack already merges UNIT_PROPHET / UNIT_MERCHANT in 4 installed files, RUN).
4. **Corporations: SAFE, max 27 more** (23 live, all Industrial / Atomic). Founding by a Great Person merge (same
   pattern), or `TechPrereq` (first discoverer, READ, unused in C2C), or an HQ with `iCost` (GUESS). Sharing ANY prereq
   bonus = competition (cannot coexist). Upkeep scales x (17 + pop) / 18 - heavy in megacities (4.2).
5. **Glyphs: cells FREE and reserved** - religion TGA 29-49 (42 cells), corporation TGA 23-49 (54 cells) are solid
   white placeholders with intact grid in BOTH textures; 2 pictures per entry (normal + star variant) x 2 sizes. No
   grid enlargement needed (enlarging = RISKY re-layout). The round-7 font tool needs a cell-by-code variant.
6. **Pre-existing display bug (RUN evidence, confirm with F0 first):** this exe numbers symbols from ~250 (yields 256,
   bonus i = 675 + i) but the DLL hard-wires religion / corporation characters to 8550+ / 8650+; a real picture shows
   hard-coded codes >= 8483 rendering as nothing. So the font icons of ALL live religions / corporations are probably
   invisible (map city bar, advisors, help texts; buttons are fine). Fix: 4 one-line DLL changes + rebuild (3.3).
7. **Lighter alternatives:** Heritage (113 live; player-wide, no spreading, set once by a unit mission, per-era
   commerce; module file must be named exactly `HeritageInfos.xml`, untested), sect buildings with `PrereqReligion`,
   prophet-built "national belief" wonders - all SAFE patterns (5).
8. **Recommendation:** 4-8 religions (tech + missionary + 3 buildings + shrine + prophet merge + 2 glyphs each) and
   6-10 corporations filling the empty eras (medieval guilds, early-modern companies, space age); the DLL glyph fix if
   F0 confirms. Risks: tech placement (2.4), competition by shared bonuses, megacity upkeep, white glyphs if unpainted.

## 1. Religions today

### 1.1 The 29 live religions (READ, `Assets\XML\GameInfo\CIV4ReligionInfo.xml`, the ONLY religion file; no module has one)

Every founding tech is `bGlobal` (only one civ can ever research it, `CvPlayer.cpp :: canEverResearch` 8365),
grants `FirstFreeProphet UNIT_PROPHET`, and is a LEAF (no tech requires any of the 29). Era / column of the tech;
"free" = `FreeUnit x iFreeUnits` given on founding (`CvPlayer::foundReligion` 8939); "spread" = `iSpreadFactor`;
shrine = the building with `<HolyCity>` (no `iCost`, built by the Great Prophet); tiers = `SpecialBuildingType` of
the religion's other buildings; "+n" = further buildings / wonders that name the religion; movie = `MovieFile`
(founding cut-scene), button = `Button` (+ `<name>_D.dds` disabled twin, both inside the FPK archives,
`HZ\art\fpk_catalog.json`).

| TGA | religion | founding tech era (col) | free unit | spread | shrine | tiers | +n | movie | button |
|---|---|---|---|---|---|---|---|---|---|
| 0 | JUDAISM | ANCIENT (32) | JEWISH_MISSIONARY x 0 | 30 | THE_TEMPLE_OF_SOLOMON | CATH MON TEMPLE | 3 | Jud_Found.nif | Judaism.dds |
| 1 | CHRISTIANITY | MEDIEVAL (45) | CHRISTIAN_MISSIONARY x 1 | 50 | THE_CHURCH_OF_THE_NATIVITY | CATH MON TEMPLE | 5 | Chr_Found.nif | Christianity.dds |
| 2 | ISLAM | MEDIEVAL (46) | ISLAMIC_MISSIONARY x 1 | 60 | THE_MASJID_AL_HARAM | CATH MON TEMPLE | 6 | Isl_Found.nif | Islam.dds |
| 3 | HINDUISM | ANCIENT (32) | HINDU_MISSIONARY x 0 | 20 | THE_KASHI_VISHWANATH | CATH MON TEMPLE | 6 | Hin_Found.nif | Hinduism.dds |
| 4 | BUDDHISM | CLASSICAL (35) | BUDDHIST_MISSIONARY x 0 | 35 | THE_MAHABODHI | CATH MON TEMPLE | 4 | Bud_Found.nif | Buddhism.dds |
| 5 | CONFUCIANISM | CLASSICAL (39) | CONFUCIAN_MISSIONARY x 1 | 50 | THE_KONG_MIAO | CATH MON TEMPLE | 2 | Con_Found.nif | Confucianism.dds |
| 6 | TAOISM | CLASSICAL (40) | TAOIST_MISSIONARY x 1 | 50 | THE_DAI_MIAO | CATH MON TEMPLE | 3 | Tao_Found.nif | Taoism.dds |
| 7 | ZOROASTRIANISM | ANCIENT (31) | ZOROASTRIAN_MISSIONARY x 0 | 25 | PIR_E_SABZ | MON PANTHEON TEMPLE | 8 | Zoro_Found.nif | Zoroastrianism.dds |
| 8 | HELLENISM | CLASSICAL (36) | HELLENIC_MISSIONARY x 1 | 40 | THE_STATUE_OF_ZEUS | MON PANTHEON TEMPLE | 5 | Greek_found.nif | Hellenism.dds |
| 9 | KEMETISM | ANCIENT (24) | EGYPT_MYTH_MISSIONARY x 0 | 20 | THE_KARNAK_TEMPLE_COMPLEX | MON PANTHEON TEMPLE | 7 | Egyptian_Found.nif | Egypt.dds |
| 10 | NAGHUALISM | CLASSICAL (37) | NAGUALISM_MISSIONARY x 0 | 45 | TEOTIHUACAN | MON PANTHEON TEMPLE | 5 | mes_found.nif | MesoAmerica.dds |
| 11 | ANDEANISM | ANCIENT (29) | ANDEAN_MISSIONARY x 1 | 20 | CORICANCHA | CATH MON TEMPLE | 2 | Andean_Generic_Found.nif | Andeanism.dds |
| 12 | NGAIISM | ANCIENT (29) | - | 5 | OLDOINYO_NGAI | MON_II TEMPLE | 0 | Ngai_Generic_Found.nif | Ngai.dds |
| 13 | BAHAI | INDUSTRIAL (67) | BAHAI_MISSIONARY x 1 | 5 | SHRINE_OF_BAB | CATH MON TEMPLE | 1 | Bahai_Generic_Found.nif | Bahai.dds |
| 14 | TENGRIISM | PREHISTORIC (17) | TENGRI_MISSIONARY x 1 | 10 | KHAN_TENGRI | CATH_II MON_II | 4 | Tengri_Generic_Found.nif | Siberian.dds |
| 15 | MESOPOTAMISM | ANCIENT (23) | - | 20 | BABEL_TOWER | MON_II TEMPLE | 4 | Mesopotamian_Generic_Found.nif | Mesopotamian.dds |
| 16 | JAINISM | CLASSICAL (41) | JAINISM_MISSIONARY x 1 | 100 | STATUE_OF_GOMATESHWARA | CATH MON TEMPLE | 0 | Jainism_Generic_Found.nif | Jainism.dds |
| 17 | SIKHISM | RENAISSANCE (55) | - | 16 | THE_GOLDEN_TEMPLE | CATH MON_II | 0 | Sikh_generic_found.nif | sikhism.dds |
| 18 | YORUBA | ANCIENT (27) | YORUBA_MISSIONARY x 1 | 10 | PATTAKY_OF_OLODUMARE | TEMPLE | 0 | Yoruba_Generic_Found.nif | Yoruba.dds |
| 19 | SHINTO | ANCIENT (29) | SHINTO_MISSIONARY x 1 | 20 | THE_ISE_JINGU | CATH MON TEMPLE | 2 | Shinto_Generic_Found.nif | Shintoism.dds |
| 20 | ASATRU | CLASSICAL (35) | ASATRU_MISSIONARY x 0 | 20 | THE_ODINS_SANCTUARY | CATH MON TEMPLE | 5 | Nor_Found.nif | Asatru.dds |
| 21 | DRUIDIC_TRADITIONS | PREHISTORIC (14) | DRUID_MISSIONARY x 0 | 20 | NATURE_ANSWER | CATH_II MON_II | 51 | Druid_Generic_Found.nif | Druidism.dds |
| 22 | SHAMANISM | PREHISTORIC (14) | SHAMAN_MISSIONARY x 0 | 10 | SPIRITS_ANSWER | CATH_II MON_II | 18 | Shaman_Generic_Found.nif | Shamanism.dds |
| 23 | CANAANISM | ANCIENT (31) | CANAANITE_MISSIONARY x 0 | 15 | CANAANITE_SHRINE | CATH MON TEMPLE | 0 | Canaanism_Generic_Found.nif | Canaanism.dds |
| 24 | CAO_DAI | ATOMIC (78) | CAODAI_MISSIONARY x 0 | 50 | GREAT_TEMPLE_TAY_NINH | CATH MON TEMPLE | 0 | Druid_Generic_Found.nif (shared) | Caodai.dds |
| 25 | RODNOVERA | CLASSICAL (34) | RODNOVERY_MISSIONARY x 1 | 100 | ARKONA | CATH MON TEMPLE | 0 | Rodnovery_Generic_Found.nif | Rodnovery.dds |
| 26 | VOODOO | MEDIEVAL (46) | VOODOO_MISSIONARY x 0 | 1 | THE_TOMB_OF_ANSYEN_BON | CATH MON TEMPLE | 1 | Voodoo_Generic_Found.nif | Voodoo.dds |
| 27 | MORMON | INDUSTRIAL (72) | - | 15 | MORMAN_SHRINE | CATH TEMPLE | 1 | Mormon_Generic_Found.nif | Mormonism.dds |
| 28 | SCIENTOLOGY | ATOMIC (84) | SCIENTOLOGY_MISSIONARY x 2 | 5 | SCIENTOLOGY_SEDE | CATH TEMPLE | 1 | Scientology_Generic_Found.nif | Martianism.dds |

Notes (READ): TGA indices 0-28 are contiguous and unique. Nothing after the Atomic era: no Information, Nanotech,
Transhuman or Stellar faith. Sharing is normal: Cao Dai reuses the Druid founding movie, Bahai and Scientology reuse
another religion's movie sound (`AS2D_BUILD_NORDDIC_MOVIE`) and `AS2D_BUILD_ZORO`, Jainism / Sikhism have
`MovieSound NONE`. The religion's `Description` is the founding tech's text key (`TXT_KEY_TECH_SHINTO`), with
`_ADJECTIVE` / `_PEDIA` / `_QUOTE` siblings.

### 1.2 Holy city and founding (READ)

* Divine Prophets OFF (the player's game): `CvTeam.cpp :: setHasTech` 5304-5373 founds only if this team is the FIRST
  to know the tech (`bFirst && countKnownTechNumTeams(eTech) == 1`) and `isTechCanFoundReligion(eTech)`; the first
  untaken religion slot whose `TechPrereq` is that tech is founded, then `break` - **one religion per tech**. Founder
  among the team's players: lowest 10 + rand(10) + religions held, x10 if not researching it. Founding city
  (`CvPlayer::foundReligion` 8899-8928): highest (10 + pop + rand) / (religions in the city + 1), capital / 8. Then
  `setHolyCity`, `FreeUnit` x `iFreeUnits` (8939), slot taken, tech used.
* Choose Religions (`RELIGION_PICK`): the founder picks which unfounded religion fills the slot (popup / AI choice).
* Divine Prophets ON: techs found nothing (`foundReligion` returns at once, 8844-8847); a non-missionary unit with
  `ReligionSpreads` (the Great Prophet) founds by "spreading" into a city once its team knows the tech
  (`CvUnit::canSpread` 9672-9692, `CvUnit::spread` 9750-9755).
* Limited Religions: a player with a holy city (and more than 1 city) can neither found nor even research religion
  techs (`canFoundReligion` 10204-10223, `canEverResearch` 8372-8381).
* Python can found any religion: `CyGame.setHolyCity(iReligion, city, True)` (`CvPythonMiscLoader.cpp` 258) - but
  Python cannot mark the slot taken (`setReligionSlotTaken` is not exposed), so only use it for religions whose
  tech cannot be discovered any more (GUESS about the side effects; untested).
* Holy city effects: `HolyCityCommerces`, `HOLY_CITY_INFLUENCE` (`CvGame::setHolyCity` 5392-5424); the shrine gives
  `GlobalReligionCommerce` per city of the religion world-wide.
* **Player's save (RUN, `bench\out\ab_base_145000\bench.log`, line `OPTIONS`; the Snofru save, turn 3310, Ancient era,
  189 cities):** Divine Prophets, Disabling, Inquisitions, Limited, Choose Religions and Realistic Corporations are all
  OFF (their option indices 40-44 / 86 in `CIV4GameOptionInfos.xml` are absent from the printed list).

### 1.3 Complete footprint of ONE religion: Shinto (READ, `research\r8-res-faith\footprint_shinto.txt`)

The religion's own entries:

| what | entry | file | notes |
|---|---|---|---|
| religion | `RELIGION_SHINTO` | GameInfo\CIV4ReligionInfo.xml | TGA 19, FreeUnit, commerces, flavors, Button, TechButton, movie, sounds |
| founding tech | `TECH_SHINTO` | Technologies\CIV4TechInfos.xml | Ancient col 29, `bGlobal 1`, `FirstFreeProphet UNIT_PROPHET`, leaf |
| missionary | `UNIT_SHINTO_MISSIONARY` | Units\U_Land_CIV4UnitInfos.xml | UNITAI_MISSIONARY, `ReligionSpreads` 80, `PrereqReligion`, `PrereqAndBuildings` monastery, iCost 110 |
| temple | `BUILDING_SHINTO_TEMPLE` | Buildings\Regular_CIV4BuildingInfos.xml | SPECIALBUILDING_TEMPLE, PrereqReligion, ReligionChanges 2, priest slot |
| monastery | `BUILDING_SHINTO_MONASTERY` | same | SPECIALBUILDING_MONASTERY (the missionary's prerequisite) |
| cathedral | `BUILDING_SHINTO_JINGU` | same | SPECIALBUILDING_CATHEDRAL, PrereqInCityBuildings temple |
| shrine | `BUILDING_THE_ISE_JINGU` | Buildings\SpecialBuildings_CIV4BuildingInfos.xml | `HolyCity`, `GlobalReligionCommerce`, no iCost (Prophet-built) |
| religion unit class | `UNITCOMBAT_RELIGION_SHINTO` | Units\CIV4UnitCombatInfos.xml | optional (`ReligionType`, `CvUnit` 37870-37926: a unit's religion for religious combat) |
| art | 3 building art defines, 1 unit art define, `ART_DEF_MOVIE_SHRINE_SHINTO`, `EFFECT_MISSIONARY_ACTIVE_SHINTO` | Art\*, Misc\CIV4EffectInfos.xml | reusable / optional |
| audio | `AS2D_BUILD_SHINTO`, `SND_BUILD_SHINTO`, `AS2D_TECH_SHINTO`, movie sound | Audio\*.xml | reuse existing IDs (live precedent) |
| texts | 4 tech keys (= religion name / adjective / pedia / quote), 6 building keys, 2 unit keys, 1 unit class key | GameText | |

Shared entries that list ALL religions (a new religion is simply absent from them unless merged):
`UNIT_PROPHET` (`ReligionSpreads` = all 29, `Buildings` = all 29 shrines + 3 national beliefs - **the only way a
shrine gets built**), `CIVIC_CHURCH` / `CIVIC_RELIGIOUS` (per-building health / production lists; civics never merge),
`TRAIT_SPIRITUAL*` / `TRAIT_ANTI_CLERICAL*` (building lists) and 9 Thunderbrd traits (TechType lists),
`BUILDING_NATIONAL_BELIEF_KARMA` (temple list), `BUILDING_GREAT_MOSQUE_OF_DJENNE`, 5 event triggers + 1 event
(temple lists), leaders' `FavoriteReligion` (3 Japanese leaders), 4 Bushido promotions (`StateReligionPrereq`),
2 wonders (`PrereqReligion`). Python: nothing (only `CvRandomEventInterface.py` 1044-1050 names Judaism / Christianity
/ Islam for one event).

**Cost of one religion, minimum playable set:** 1 religion + 1 tech + 1 missionary + 3 buildings (temple, monastery,
cathedral) + 1 shrine + ~14 text keys + religion button `X.dds` AND `X_D.dds` (the religion advisor shows the `_D`
twin for unfounded religions, `CvReligionInfo::getButtonDisabled`) + tech button + 2 glyph cells x 2 fonts (= 4 small
pictures) + building / unit art (reuse) + the `UNIT_PROPHET` merge for the shrine. Wonders, events, promotions,
leader favourites are extras.

### 1.4 Faiths and movements NOT in the mod (candidates, checked against the 29 above)

| era | candidate | one line |
|---|---|---|
| Prehistoric / Ancient | Aboriginal Dreaming | Australian ancestral law and songlines, the oldest living religious culture |
| Ancient | Vedic religion | Brahmanic fire-sacrifice faith before classical Hinduism (only if Hinduism is read as later) |
| Ancient | Religio Romana / Etruscan religion | Roman state cult, augury and household gods (Hellenism covers Greece only) |
| Ancient | Bon | pre-Buddhist Tibetan tradition, still practised |
| Ancient | Baltic / Finnic paganism (Romuva, Ukko) | north-east European nature religions, revived today |
| Classical | Mithraism | Roman mystery cult of soldiers and merchants, cave temples (mithraea) |
| Classical | Gnosticism / Mandaeism | salvation-by-knowledge dualism; the Mandaeans survive in Iraq |
| Classical | Manichaeism | Mani's world religion from Rome to China, gone by ~1600 (Mani is already a Great Prophet name) |
| Classical | Polynesian religion (Tangaroa, mana / tapu) | the Pacific navigators' faith, marae temples |
| Classical | Stoicism as a creed | philosophy lived as a belief (Epicurus is already a Prophet name) |
| Medieval | Catharism | dualist movement of Languedoc, crushed by crusade and inquisition |
| Medieval | Sufi orders | mystical brotherhoods - better as a sect building of Islam (section 5) |
| Renaissance | Protestant Reformation | better as a sect / civic than a second Christianity |
| Industrial | Deism / Cult of the Supreme Being | the Enlightenment's religion of reason, French Revolution state cult |
| Industrial | Spiritism / Theosophy | Kardec's spiritism, Blavatsky's Theosophy (she is already a Prophet name) |
| Industrial | Tenrikyo / Cheondoism | Japanese / Korean new religions of the 19th century |
| Atomic | Rastafari | Jamaican movement of the 1930s |
| Atomic | Wicca / modern Neopaganism | 20th-century revival of nature worship |
| Information | Secular Humanism | ethical non-theistic movement (gives the irreligious a "religion" slot) |
| Information / Nanotech | Gaianism | the Earth as one living whole (Lovelock's Gaia), ecological faith |
| Nanotech / Transhuman | Russian Cosmism / Transhumanism | Fedorov's "common task": resurrect the ancestors, settle space, overcome death |
| Transhuman (speculative) | Church of the Singularity | communion with, or worship of, machine minds |
| Stellar (speculative) | Starborn creed ("Martianism") | the faith of people born off Earth (a `Martianism.dds` religion button already exists, used by Scientology) |
| Stellar (speculative) | Heliolatry reborn | sun worship of the Dyson-swarm builders (fits the Sol endgame) |

Content caution (GUESS, judgement): living faiths need respectful texts; small contemporary movements (Raelism,
Terasem, Turing Church) are better fictionalised or left out.

## 2. Engine and Python limits for religions

### 2.1 Loading (READ)

* `CvXMLLoadUtilitySet.cpp :: LoadPreMenuGlobals` 801: `LoadGlobalClassInfo(GC.m_paReligionInfo, "CIV4ReligionInfo",
  "GameInfo", ...)` - after techs (799) and features (800), before heritage, bonuses, buildings, units, civics,
  leaders, events. The generic loader takes the core file, then every module file whose lower-case name, from its last
  `_civ4` on, is `civ4religioninfo.xml` (`CvXMLLoadUtilitySetMod.cpp` 289-321; same rule as techs,
  `ENGINE_FACTS_R7_TECH.md` section 1). So: `Modules\Horizons\Horizons_<B>_CIV4ReligionInfo.xml`, root
  `<Civ4ReligionInfo><ReligionInfos><ReligionInfo>`. Corporations: `Horizons_<B>_CIV4CorporationInfo.xml`, root
  `<Civ4CorporationInfo><CorporationInfos><CorporationInfo>` (823).
* `TechPrereq` is looked up immediately (`GetOptionalTypeEnum`, CvInfos.cpp 17515) - module techs are loaded before
  religions, so a religion may name a new module tech. `FreeUnit` is a delayed resolution (17516-17517).
* **Re-indexing by TGA (804-808, corporations 825-830):** right after loading, the religion vector is `std::sort`ed by
  `iTGAIndex` and every Type gets index = its rank. The index of a religion is therefore its TGA order, not its file
  order. With new TGA 29, 30, ... the 29 live religions keep indices 0-28.
* **Padding (962-966):** at the end of `LoadPreMenuGlobals` the religion and corporation vectors are padded with bogus
  entries (TGA -1) up to `GAMEFONT_TGA_RELIGIONS` / `_CORPORATIONS` = 50 (`Assets\res\Fonts\GameFont_GlobalDefines.xml`);
  `CvInitCore::reset` (CvInitCore.cpp 165) calls `RemoveTGAFiller` (2683-2710), which sorts again and erases every
  leading TGA -1 entry. The game therefore already lives with 50 "religions" at the main menu on every start (RUN by
  implication: every launch).
* Merge entries (same Type in a module): `CvReligionInfo::copyNonDefaults` 17564+ copies scalars, commerces,
  FreeUnit, TGA (only if the new one is 0); no merges are planned, nothing to restate.

**Traps (READ):**
1. `iTGAIndex` is optional and defaults to -1 (17314, 17520). A religion without it sorts to the front and
   `RemoveTGAFiller` erases it together with the fillers (2694-2696) - the religion silently disappears after the
   first game reset, with a stale index in everything that resolved it. **Always give a unique `iTGAIndex`.**
2. Duplicate `iTGAIndex`: the two religions share both glyphs; `std::sort` is not stable, so their relative order is
   whatever the sort produces (deterministic for the same input, but changes when entries are added). Avoid.
3. More than 50: `insert(end, 50 - size, ...)` with an unsigned underflow -> crash at start (964). Hard cap 50 / 50.
4. Gaps in the TGA numbers are legal for the current DLL (the char is computed from TGA), but would break the DLL fix
   proposed in section 3.4 - keep them contiguous: 29, 30, 31, ...

### 2.2 Fixed counts and lists (READ)

* DLL: no fixed religion / corporation constant except the two 50s; every array is sized by
  `GC.getNumReligionInfos()` / `getNumCorporationInfos()` (searched for MAX_/NUM_ constants: none).
* Missionary success grows slightly with the religion count: `iSpreadProb += (N - religions in city) * (100 - p) / N`
  (`CvUnit::spread` 9724) - 29 -> 35 religions changes a typical 80 % spread by about 0.3 points (GUESS arithmetic).
* Python: every screen loops over the count - religion advisor (scroll panel, `CvReligionScreen.py` 128 / 192),
  corporation advisor (scroll panel), city screen (buttons in auto-wrapped rows, `CvMainInterface.py` 2768-2839,
  NOT font characters), pedia (`Pedia.py` 1178 / 1188), tech chooser founding icons (`CvTechChooser.py` 905-912),
  domestic / revolution advisors (font characters). Only cosmetic limit: the World Builder religion / corporation
  tables split their width by N (`WBReligionScreen.py` 101, `WBCorporationScreen.py` 97) - narrow at 40-50 columns.
* No hard-coded religion list except `CvRandomEventInterface.py` 1044-1050 (one event, 3 religions).

### 2.3 Old saves (READ; precedent RUN for techs, not for religions)

* The tagged save format writes a class-mapping table per class (`CvTaggedSaveFormatWrapper.cpp` 1166 religions, 1177
  corporations) and every per-religion / per-corporation array is read through it, i.e. by Type string:
  `CvCity::read` 16906-16911 (influence, state-religion happiness, has religion, has corporation),
  `CvPlayer::read` 18588 / 18622-18623 (last state religion, counts), `CvGame::read` 8314-8322 (founding turns, slot
  taken) and 8353-8383 (holy cities / headquarters by remapped index), 8458 (vote-source religion),
  `CvStatistics` 286, `CvUnit::read` 22755 (a unit's religion), `CvStructs.cpp` 74-75 (event data).
* **New religion in an old save:** `CvGame::read` 8327-8351 detects religions absent from the save and calls
  `setTechCanFoundReligion(tech, false)` = "this tech can still found a religion". So it starts unfounded and is
  foundable - **if its tech is still unknown to everyone** (2.4). New corporations: unfounded, HQ empty.
* Removing a religion / corporation after a save used it: the remap gives -1 and the value is dropped (GUESS: the
  save loads, but holy-city buildings, missionaries etc. then point at nothing). Treat Types as permanent, as for
  techs (`ENGINE_FACTS_R7_TECH.md` trap 21; tech removal made saves unreadable, trap 14).
* Precedent: new techs and buildings in the player's save load fine (round 7, RUN). New religions / corporations have
  never been added to a running game - test R2.

### 2.4 Where the founding tech goes (READ) - decision for the coordinator

* All 29 founding techs are `bGlobal` leaves. `bGlobal` = once any team knows it, nobody else can research it
  (`CvPlayer::canEverResearch` 8365). A global tech used as a prerequisite would cut every other civ off the tree.
* Founding needs the FIRST discovery (2.1), so a new religion on an existing tech never founds in the player's game
  (most Ancient / Classical techs are known there).
* Under Limited Religions, a player who owns a holy city cannot research ANY religion's founding tech (8372-8381), so
  a founding tech inside the main tree would block such players there too.
* Therefore the live convention - a NEW tech per religion, `bGlobal 1`, `FirstFreeProphet UNIT_PROPHET`, a leaf hung
  under 1-2 main-tree techs - is the only safe form. This conflicts with the standing "new techs INTO the main tree"
  preference (memory `tech-weave-preference`); religion techs need an explicit exception. A non-global, main-tree
  founding tech is possible for the player's options (Limited OFF) but breaks Limited-Religions games (RISKY).

### 2.5 What the AI needs (READ)

* Founding: automatic on tech discovery; the AI values religion techs while it can still found (`CvPlayerAI.cpp`
  5240-5250, 25987, 35125).
* State religion: `AI_bestReligion` / `AI_religionValue` 15401-15510 - cities and population with the religion,
  religion levels, own holy city x1.5 (more with the shrine's `GlobalReligionCommerce`), leader `FavoriteReligion`
  x1.25. Nothing per-religion to author.
* Spreading: units with `DefaultUnitAI UNITAI_MISSIONARY` + `ReligionSpreads` (`CvUnitAI::AI_spreadReligion` 12875);
  cities train them when `PrereqReligion` and the `PrereqAndBuildings` (monastery) are met.
* Shrine: the Great Prophet's AI builds what its `<Buildings>` list allows (`AI_construct`); no list entry, no shrine.
* Flavors on the religion (`FLAVOR_RELIGION`, `FLAVOR_GOLD`, ...) as in the live entries.

## 3. Glyphs (font characters) for religions and corporations

### 3.1 How the DLL assigns the characters (READ)

* `CvGameTextMgr::assignFontIds(iFirstSymbolCode, iPadAmount)` (CvGameTextMgr.cpp 34794-34914) is called by the exe:
  yields from `iFirstSymbolCode`, pad to a multiple of 25, commerces, pad twice, then 2 characters per religion and
  2 per corporation over the PADDED lists (50 + 50 -> 200 characters), pad, properties at `iSavePosition +
  FontButtonIndex`, invisibles at `iSavePosition - 23 + index`, bonuses at `iSavePosition + 125 + FontButtonIndex`,
  and the 33 named symbols (HAPPY_CHAR ...) just below the bonuses.
* **But religions and corporations ignore the code the exe passes.** `CvReligionInfo::setChar(int i)` sets
  `m_iChar = 8550 + 2 * iTGAIndex`, `setHolyCityChar` `8551 + 2 * iTGAIndex` (CvInfos.cpp 17357-17370);
  `CvCorporationInfo::setChar` `8550 + (50 + iTGAIndex) * 2`, `setHeadquarterChar` `8551 + (50 + iTGAIndex) * 2`
  (17728, 17738). These constants assume the vanilla numbering where the first symbol code is 8483 (comment at
  34797).
* Texture layout (vanilla numbering, symbol row r = code 8475 + 25 r; verified against the pictures in the cells):
  religions = rows 3-6 (8550-8649: TGA t -> row 3 + 2t div 25, column 2t mod 25 and the next cell), corporations =
  rows 7-10 (8650-8749), row 11-12 invisibles / properties, rows 15-16 the named symbols, rows 17-26 bonuses.

### 3.2 Free cells (READ, `research\r8-res-faith\font_rel_cells.py`, `font_white.py`, sheet `rows0_16_GameFont.png`)

Both `GameFont.tga` (528 x 640, 20 px cells, pitch 21, first symbol row y = 72) and `GameFont_75.tga` (428 x 520, 16 px
cells, pitch 17, y = 56), same grid as `ENGINE_FACTS_R7_BONUS.md` 3.2:

| range | slots | cells (vanilla codes) | state today |
|---|---|---|---|
| religion TGA 0-28 | 29 used | 8550-8607 | live glyphs: emblem on a round badge; the odd cell = same + small gold star (holy city) |
| **religion TGA 29-49** | **21 free** | **8608-8649 (42 cells)** | solid opaque white squares (255,255,255,255), grid lines intact (magenta, cyan foot pixel) |
| corporation TGA 0-22 | 23 used | 8650-8695 | live glyphs; odd cell = same + star (headquarters) |
| **corporation TGA 23-49** | **27 free** | **8696-8749 (54 cells)** | solid white squares, grid intact |

So every new religion / corporation has its own reserved pair of cells - nothing has to be shared and no row has to
be added. The white placeholders are what a missing glyph looks like (a white square), so every new slot must be
painted: 2 pictures (normal + star variant) x 2 sizes (20 px, 16 px). The round-7 tool `bonus_probe\font_patch.py`
addresses cells by BONUS index (row 17 + i div 25) and refuses used cells; for these rows it needs a cell-by-code
variant (row = (code - 8475) div 25, col = (code - 8475) mod 25) and `--overwrite` for the white squares - the
pixel-identity checks can stay as they are.

* **Enlarging the grid: not needed, and RISKY.** Raising `GAMEFONT_TGA_RELIGIONS` moves the corporation base
  (`50 + TGA`), `iSavePosition` and with it every property, invisible, named-symbol and bonus character - the whole
  lower half of both textures would have to be re-laid. Adding rows at the BOTTOM (more bonus cells) is the only
  growth that leaves existing codes in place; untested in the exe (`ENGINE_FACTS_R7_BONUS.md` 3.2).
* **Sharing a glyph:** two religions can share a picture only by sharing a TGA index (trap 2 in 2.1) - not needed.

### 3.3 Pre-existing problem: the running game uses a different numbering (RUN evidence; confirm with test F0)

* Bench symbol dumps of real runs (`bench\out\oh1_help_dump.tsv`, `r3a_help_dump.tsv`, written by
  `HorizonsBench.py` 330-357): `YIELD_FOOD 256`, `COMMERCE_GOLD 275`, `PROPERTY_CRIME 550`, `HAPPY_CHAR 625` ...
  `RANDOM_CHAR 657`, bonuses `675 + FontButtonIndex` (also `bench\out\r7s4x\bench.log` G1: "the engine's base (675,
  read from wheat)", round-7 cells 233-249 = characters 908-924), but `RELIGION_JUDAISM 8550` ...
  `RELIGION_SCIENTOLOGY 8606`. The exe in this install passes a first symbol code of about 250, not 8483: everything
  the DLL numbers from the passed code is 8225 lower than vanilla, while religions and corporations keep the
  hard-wired vanilla codes.
* The low codes render correctly: the round-7 resource glyphs (908-924) show in the city screen
  (`bench\out\r7p_city\shots\glyph_city_screen_tab1.png`).
* Hard-wired HIGH codes do not: the pedia resource page builds its yield / health line with Python constants
  `unichr(8483 + k)` and `unichr(8852)` (`PediaBonus.py` 172-185); in the real picture
  (`bench\out\r7p_ui\shots\glyph_pedia_resource.png`, Ginseng: +3 commerce, +1 health) the line shows "3", a stray
  white mark, and nothing else - no commerce icon, no health number or icon (crop:
  `research\r8-res-faith\crop_pedia2.png`).
* Inference (GUESS, strong): religion and corporation characters (8550-8749) render as nothing (or garbage) in this
  install - for ALL 29 religions and 23 corporations: the city bar on the main map
  (`CvGameTextMgr::buildCityBillboardString` 32400-32440), the religion advisor's city table, the domestic advisor,
  and every help text with a religion / corporation icon. Pictures, buttons and the city screen (buttons) are not
  affected. The C2C code was written for an exe that passes 8483; why this exe passes ~250 is not known (the exe is
  closed).
* **Fix (engine change, small):** in `CvInfos.cpp` make the four setters use their argument -
  `m_iChar = i;` / `m_iHolyCityChar = i;` / `m_iChar = i;` / `m_iHeadquarterChar = i;`. `assignFontIds` walks the
  TGA-sorted list, so position = TGA index as long as TGA indices are 0..N-1 without gaps (true today and if new ones
  continue at 29 / 23), and the passed code then lands on the same cells under either numbering. 4 lines + a rebuild
  (`rebuilt7`), save-neutral (characters are not saved). GUESS until tested (F0 before, F1 after).
* Separate, also pre-existing: Python's hard-coded `unichr(8483 + k)`, `unichr(8850-8853)` in `PediaBonus.py`,
  `PediaBuilding.py` 111, `PediaTerrain.py` 98, `CvTechChooser.py` 34, `GPUtil.py` 29 have the same problem (fix: use
  `GC.getYieldInfo(k).getChar()` / `GAME.getSymbolID(FontSymbols.HAPPY_CHAR)` ...). Out of scope here; reported
  because it is the evidence.
* Why the passed code is ~250 and still lands on the right rows (GUESS): the yields sit at 256-258 although the
  "row 0" cells would be 250-252 under a strict 25-per-row grid; the exe probably numbers the cells it finds in the
  texture sequentially from its first symbol code, with a short first row. From row 1 on, rows are 25 wide (commerce
  275 = row 1, happy 625 = row 15, bonus 908 = row 26 col 8), which is all the fix needs.

## 4. Corporations

### 4.1 The 23 live corporations (READ, `CIV4CorporationInfo.xml`, no module file; table `research\r8-res-faith\corp_table.md`)

All have `TechPrereq NONE`, `iSpreadCost 50`, `iMaintenance 100` (Mapster 50), `iSpreadFactor 200`, TGA 0-22. The HQ
building's `PrereqTech` decides when it can exist: **every one is Industrial (13) or Atomic (10)** - nothing earlier,
nothing in Information or later.

| TGA | corporation | HQ building (tech, era) | franchise building | prereq bonuses (= what it "uses") | produces |
|---|---|---|---|---|---|
| 0 | CORPORATION_1 | HQ_CEREAL_MILLS (Refrigeration, Ind) | CEREAL_MILLS_FACTORY | wheat corn rice potatoes | - |
| 1 | CORPORATION_2 | HQ_SIDS_SUSHI_CO (Medicine, Ind) | SIDS_SUSHI_RESTAURANT | crab clam fish shrimp rice | - |
| 2 | CORPORATION_3 | HQ_STANDARD_ETHANOL (Organic Chemistry, Ind) | ..._DISTILLERY | corn sugar rice potatoes | petroleum products |
| 3 | CORPORATION_4 | HQ_CREATIVE_CONSTRUCTIONS (Combustion, Ind) | ..._CONTRACTORS | iron copper marble stone bauxite | - |
| 4 | CORPORATION_5 | HQ_MINING_INC (Railroad, Ind) | MINING_INC_SURVEY | coal iron copper gold silver lead | - |
| 5 | CORPORATION_6 | HQ_ALUMINUM_CO (Rocketry, Atomic) | ..._RESEARCH_AND_DEVELOPMENT | coal bauxite | aluminum ingots |
| 6 | CORPORATION_7 | HQ_CIVILIZED_JEWELERS_INC (Motion Pictures, Ind) | ..._STORE | gold silver pearls gemstone | - |
| 7 | EMPCLOTH | HQ_EMPERORS_CLOTHING (Assembly Line, Ind) | ..._STORE | cotton dye beavers sheep silk | - |
| 8 | MOONBEAN | HQ_MOONBEAN_COFFEE (Mass Transit, Ind) | MOONBEAN_COFFEESHOP | tobacco sugar coffee tea | hemp |
| 9 | MCDOWELLS | HQ_BIG_MCDOWELLS (Refrigeration, Ind) | ..._RESTAURANT | pig cow sheep potatoes wheat salt | - |
| 10 | MILEHIGH | HQ_MILEHIGH_TRAVELS_INTERNATIONAL (Tourism, Atomic) | ..._FRANCHISE | elephants whale clam horse ancient relics | - |
| 11 | EWTRADE | HQ_EAST_WEST_TRADERS (Civil Engineering, Ind) | ..._STORE | silk spices sugar coffee cotton | - |
| 12 | BULLSEYE | HQ_BULLSEYE (Civil Engineering, Ind) | BULLSEYE_STORE | apple banana lemons olives potatoes | - |
| 13 | FASHION | HQ_FASHION_HOUSE (Industrialism, Atomic) | ..._STORE | silk dye beavers cow cotton | - |
| 14 | MAPSTER | HQ_MAPSTER (Early Computing, Atomic) | (none) | hit movies / singles / musicals | - |
| 15 | BURGERWORLD | HQ_BURGERWORLD (Refrigeration, Ind) | ..._RESTAURANT | pig cow coffee potatoes wheat | - |
| 16 | WONKA | HQ_WONKA_CONFECTIONERIES (Industrialism, Atomic) | ..._SHOP | coffee sugar spices tea salt | - |
| 17 | MOBBY | HQ_MOBBY_MEATS_INTERNATIONAL (Refrigeration, Ind) | MOBBY_MEATS_STORE | sheep pig cow deer whale | - |
| 18 | MALLWART | HQ_MALLWART (Civil Engineering, Ind) | MALLWART_STORE | apple banana lemons olives potatoes | - |
| 19 | ADVENTURE | HQ_ADVENTURE_TOURS (Tourism, Atomic) | ..._FRANCHISE | elephants whale clam horse ancient relics | - |
| 20 | SAFARI | HQ_SAFARI_HUNTERS (Tourism, Atomic) | ..._GUIDE | elephants whale deer beavers | - |
| 21 | RED | HQ_RED_CURTAINS (Motion Pictures, Ind) | RED_CURTAINS_THEATRE | hit movies / singles / musicals | - |
| 22 | ULTSOLDIER | HQ_ULTIMATE_SOLDIERS (Logistics, Atomic) | ..._TRAINER | ammunition steel sulphur rubber | - |

### 4.2 How a corporation works in this build (READ)

* **Founding, Realistic Corporations OFF (the player's game):** the HQ building (`SpecialBuildingType
  SPECIALBUILDING_CORPORATION_HQ`, `FoundsCorporation X`, `GlobalCorporationCommerce X`, no iCost) comes into a city
  -> `CvCity` 14449-14453 `setHeadquarters(X)`. The HQ is built by a Great Person whose `<Buildings>` lists it:
  `UNIT_MERCHANT` (12 HQs), `UNIT_GREAT_ENGINEER` (4), `UNIT_ARTIST` (3), `UNIT_SCIENTIST` (2), `UNIT_GREAT_GENERAL`
  and `UNIT_GREAT_ADMIRAL` (2 each) (`research\r8-res-faith\hq_builders.py`). A city cannot build an HQ while it
  hosts the HQ of a COMPETING corporation (`CvCity::canConstruct` 2666-2683).
  Other founding paths, both READ but without a live user in C2C: (a) `TechPrereq` on the corporation -> the first
  team to discover the tech founds it in its best city (`CvTeam::setHasTech` 5375-5409, `CvPlayer::foundCorporation`
  8993+: pop + 10 x prereq bonuses + rand, divided by corporations already there); (b) an HQ building with its own
  `iCost` - nothing in `canConstruct` forbids it and any way the building appears founds the corporation (GUESS that
  it plays well; AI values HQs, `CvCityAI.cpp` 13902).
* **Realistic Corporations ON:** HQ buildings cannot be built at all (`CvGame::canEverConstruct` 11175-11185); the
  game founds corporations itself every `CORPORATION_FOUND_CHECK_TURNS` once more than
  `MINIMUM_PLAYERS_WITH_TECH_FOR_AUTO_CORPORATION_FOUNDING` teams know the tech (the corporation's `TechPrereq`, or the
  HQ building's tech) in the city with the most "corporation influence" (`CvGame::doFoundCorporation` 10885-10982);
  modder option `NO_AUTO_CORPORATION_FOUNDING` stops it while an executive can be trained. OFF in the player's game.
* **Spreading:** executive units (`DefaultUnitAI UNITAI_MISSIONARY`, `CorporationSpreads X 40`, `PrereqCorporation X`,
  `PrereqAndBuildings` = the HQ, iCost 275, `iInstanceCostModifier 10`), AI `CvUnitAI::AI_spreadCorporation` 13146.
  Spread cost: `iSpreadCost`, x `CORPORATION_FOREIGN_SPREAD_COST_PERCENT` abroad, x (100 + iSpreadFactor of each
  competing corporation present) / 100 (`CvUnit` 9895-9905).
* **Competition (important for design):** two corporations compete if either lists the other in
  `CompetingCorporations` OR **they share ANY prereq bonus** (`CvGame::isCompetingCorporation` 8928-8943). Competing
  corporations cannot coexist in a city - the newcomer replaces the old one (`CvCity` 15106-15112, 21399-21405).
  New corporations should use bonus sets disjoint from the live ones they are meant to coexist with.
* **Yield / commerce** (`CvCity::getCorporationYieldByCorporation` 12449-12469, `...CommerceByCorporation`
  12471-12496): flat `YieldChanges` / `CommerceChanges` + for each prereq bonus the city has:
  `iYieldProduced` (or `iCommerceProduced`) x number of that bonus x world-size `CorporationMaintenancePercent` /
  100, in hundredths. Commerce also x team `CorporationRevenueModifier`. Bonuses are NOT consumed.
  `BonusProduced`: the city gets 1 unit of that bonus per consumed prereq bonus (chains allowed,
  `updateCorporationBonus` 12556-12643; this loop is O(corporations^2) per city update - 23 -> 50 corporations is
  ~4.7x that loop, GUESS: negligible next to building updates).
  Also `iHealth`, `iHappiness`, `iFreeXP`, `iMilitaryProductionModifier`, `PropertyManipulators`, `Categories`,
  `ObsoleteTech`, `PrereqGameOption`, `PrereqBuildings` (READ, `CvCorporationInfo::read` 17924-18083).
* **Maintenance** per city (`calculateCorporationMaintenanceTimes100` 7837-7888): (sum of `HeadquarterCommerces` x 100
  + `iMaintenance` x number of prereq bonuses x world %) x **(17 + population) / 18** x handicap % x civic modifiers.
  Megacity warning: at population 340 the factor is ~19.8 - a corporation's upkeep in an orbital megacity is 20 x its
  upkeep in a size-1 city, while its yield does not scale with population.
* **Civics** (`bNoCorporations`, `bNoForeignCorporations`, `iCorporationMaintenanceModifier`) apply to all
  corporations generically (`CvPlayer` 11135, 14190).
* **AI:** founds via Great Persons (`AI_construct`), spreads with executives, values corporations
  (`CvPlayerAI::AI_corporationValue`, competitor counting 26810-26816), civic choice weighs `bNoCorporations`.
* **UI:** corporation advisor (`CvCorporationScreen.py`, scroll panel, generic), city screen buttons, pedia, tech
  chooser icons; font characters on the city bar / help texts (same problem as religions, 3.3).
* **Old saves:** as religions (2.3): `REMAPPED_CLASS_TYPE_CORPORATIONS` everywhere, headquarters remapped
  (CvGame 8369-8383); a new corporation starts unfounded.

### 4.3 Complete footprint of ONE corporation: Moonbean (READ, `research\r8-res-faith\footprint_moonbean.txt`)

| what | entry | file |
|---|---|---|
| corporation | `CORPORATION_MOONBEAN` (TGA 8) | GameInfo\CIV4CorporationInfo.xml |
| HQ building | `BUILDING_HQ_MOONBEAN_COFFEE` (SPECIALBUILDING_CORPORATION_HQ, PrereqTech Mass Transit, pop 7, PrereqOrBuildings offices, FoundsCorporation, GlobalCorporationCommerce, iMaxGlobalInstances 1, GreatPeopleUnitType merchant) | Buildings\SpecialBuildings_CIV4BuildingInfos.xml |
| franchise building | `BUILDING_MOONBEAN_COFFEESHOP` (SPECIALBUILDING_CORPORATION, PrereqCorporation, iCost 870, bonus yield / commerce modifiers) | Buildings\Regular_CIV4BuildingInfos.xml |
| executive | `UNIT_MOONBEAN_EXECUTIVE` (UNITCOMBAT_EXECUTIVE, CorporationSpreads 40, PrereqCorporation, PrereqAndBuildings HQ) | Units\U_Land_CIV4UnitInfos.xml |
| Great Person list | `UNIT_MERCHANT` `<Buildings>` names the HQ | same |
| civic | `CIVIC_SPECIALIZED` names the coffeeshop (BuildingType list; civics never merge - a new franchise is simply absent) | Civilizations\CIV4CivicInfos.xml |
| art | HQ, franchise, executive art defines; corporation button | Art\* |
| texts | corporation name, HQ name + pedia, franchise name + pedia, executive name (6 keys) | GameText\Corporations / Units |

**Cost of one corporation:** 1 corporation + 1 HQ + 1 franchise building (optional, Mapster has none) + 1 executive +
the founding path (Great Person merge, `TechPrereq`, or HQ `iCost`) + ~6 text keys + button + 2 glyph cells x 2 fonts
+ art defines (reuse). Lighter than a religion (no tech needed, no shrine).

### 4.4 Game options (READ, `CIV4GameOptionInfos.xml`, all OFF in the player's game, 1.2)

`GAMEOPTION_ADVANCED_REALISTIC_CORPORATIONS` (index 86), modder option `NO_AUTO_CORPORATION_FOUNDING`, religion
options 40-44 (`RELIGION_DIVINE_PROPHETS`, `_DISABLING`, `_INQUISITIONS`, `_LIMITED`, `_PICK`). A corporation can be
tied to an option with `PrereqGameOption`. There is no "no corporations" game option; civics switch them off.

## 5. Lighter classes a designer can use instead

| class | what it is | spreads? | glyph? | cost | verdict |
|---|---|---|---|---|---|
| **Heritage** (`HeritageInfos`, 113 live: folklore animals + 26 taxon groups referenced as prerequisites) | a player-wide "tradition" the player establishes ONCE with a unit mission (`MISSION_HERITAGE`); per-era commerce in hundredths (`EraCommerceChanges` / `CentiCommerce`), `PropertyManipulators`, `PrereqTech`, `PrereqOrHeritage`, `bNeedLanguage`, `Button` | no | no (button only) | 1 entry + the granting unit's `<Heritage>` list + 2 texts; buildings / units can require it (`PrereqOrHeritage`, `PrereqAndHeritage`) | SAFE-ish (below) |
| sect / order buildings | buildings with `PrereqReligion X` (Sufi lodge, Protestant chapel, Zen garden ...) | via the parent religion | no | 1 building each | SAFE, pure buildings, proven by 100+ live ones |
| "national belief" wonders | national wonders built by the Great Prophet, requiring one of several temples, giving a `FreeBuilding` in every city (`BUILDING_NATIONAL_BELIEF_KARMA` / `_RESURRECTION` / `_REINCARNATION`) | no | no | 2 buildings + the `UNIT_PROPHET` merge (or an `iCost`) | SAFE (same merge pattern) |
| civics | religion-category civics (`iStateReligion*`, `iNonStateReligionHappiness`, ...) | no | no | 1 civic | SAFE, see `ENGINE_FACTS_R7_CIVIC.md` |
| Ideas (`CIV4IdeaClassInfos`, `CIV4IdeaInfos`) | 2 stub entries, used only by the save wrapper | - | - | - | NOT usable (no gameplay) |

Heritage details (READ): `CvHeritageInfo.cpp` 33-52 (read), `CvPlayer.cpp` 30765-30856 (`hasHeritage`,
`canAddHeritage`: not yet owned, language if `bNeedLanguage`, team has `PrereqTech`, one of `PrereqOrHeritage`;
`processHeritage`: adds the commerce of every era <= the current one, re-applied on era change, 12609-12612), saved by
Type (`REMAPPED_CLASS_TYPE_HERITAGE`, 19709-19727, missing types skipped), AI establishes them
(`CvUnitAI::AI_heritage` 14532-14574). Granting units list them with `<Heritage><Type>HERITAGE_X</Type></Heritage>`
(`CvUnitInfo.cpp` 4171; 102 subdued-animal units do so). Loader: `LoadGlobalClassInfo(GC.m_heritageInfo,
"HeritageInfos", "Civilizations", L"/C2C_HeritageInfos/HeritageInfos/HeritageInfo")` (CvXMLLoadUtilitySet.cpp 810).
**Trap (READ, name rule 289-321):** the base name has no `CIV4`, so a module file is matched only if its whole name
is `HeritageInfos.xml` - e.g. `Modules\Horizons\Heritage\HeritageInfos.xml` (one per folder; folders are walked
recursively). No module has ever done this (UNTESTED, test H1). A heritage cannot be added to an existing unit without
a unit merge entry (proven pattern, restate `FormationType`).

## 6. Author checklist and templates

### 6.1 One new religion (example `RELIGION_HZ_COSMISM`, TGA 29)

1. `Modules\Horizons\Horizons_<B>_CIV4ReligionInfo.xml`, root
   `<Civ4ReligionInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml"><ReligionInfos>`:

```xml
<ReligionInfo>
	<Type>RELIGION_HZ_COSMISM</Type>
	<Description>TXT_KEY_TECH_HZ_COSMISM</Description>            <!-- live convention: the tech's keys -->
	<Adjective>TXT_KEY_TECH_HZ_COSMISM_ADJECTIVE</Adjective>
	<Civilopedia>TXT_KEY_TECH_HZ_COSMISM_PEDIA</Civilopedia>
	<TechPrereq>TECH_HZ_COSMISM</TechPrereq>                       <!-- a NEW tech, unknown to everyone (2.4) -->
	<FreeUnit>UNIT_HZ_COSMISM_MISSIONARY</FreeUnit>
	<iFreeUnits>1</iFreeUnits>
	<iSpreadFactor>20</iSpreadFactor>
	<iTGAIndex>29</iTGAIndex>                                      <!-- REQUIRED, unique, next free: 29, 30, ... max 49 -->
	<GlobalReligionCommerces><iGlobalReligionCommerce>1</iGlobalReligionCommerce><iGlobalReligionCommerce>0</iGlobalReligionCommerce><iGlobalReligionCommerce>1</iGlobalReligionCommerce></GlobalReligionCommerces>
	<HolyCityCommerces><iHolyCityCommerce>0</iHolyCityCommerce><iHolyCityCommerce>0</iHolyCityCommerce><iHolyCityCommerce>3</iHolyCityCommerce></HolyCityCommerces>
	<StateReligionCommerces><iStateReligionCommerce>0</iStateReligionCommerce><iStateReligionCommerce>0</iStateReligionCommerce><iStateReligionCommerce>1</iStateReligionCommerce></StateReligionCommerces>
	<Button>Art/Interface/Buttons/Religions/HZ_Cosmism.dds</Button>      <!-- AND HZ_Cosmism_D.dds must exist -->
	<TechButton>Art/Interface/Buttons/TechTree/Found_HZ_Cosmism.dds</TechButton>   <!-- read as required -->
	<GenericTechButton>Art/Interface/Buttons/TechTree/HZ_Cosmism.dds</GenericTechButton>
	<MovieFile>Art/Cutscene/Druid_Generic_Found.nif</MovieFile>     <!-- reuse is live practice (Cao Dai) -->
	<MovieSound>AS2D_BUILD_SHINTO_MOVIE</MovieSound>
	<Sound>AS2D_BUILD_SHINTO</Sound>
	<Flavors>
		<Flavor><FlavorType>FLAVOR_RELIGION</FlavorType><iFlavor>2</iFlavor></Flavor>
		<Flavor><FlavorType>FLAVOR_SCIENCE</FlavorType><iFlavor>2</iFlavor></Flavor>
	</Flavors>
</ReligionInfo>
```

   Easy to get wrong: missing / duplicate `iTGAIndex` (2.1 traps 1-2); three commerce entries in the order gold,
   research, culture (espionage optional 4th); the `_D.dds` twin; `TechPrereq` on an already-known tech (never founds
   in the old save).
2. Founding tech (`Horizons_<B>_CIV4TechInfos.xml`, rules of `ENGINE_FACTS_R7_TECH.md`): copy `TECH_SHINTO` -
   `<Advisor>ADVISOR_RELIGION</Advisor>`, `<bGlobal>1</bGlobal>`, `<FirstFreeProphet>UNIT_PROPHET</FirstFreeProphet>`,
   `OrPreReqs` / `AndPreReqs` from the main tree, its own grid cell, Flavors (`FLAVOR_RELIGION`), `Quote`, `Sound`
   `AS2D_TECH_GENERIC` (or an existing tech sound), `Button`. **Must stay a leaf** (2.4).
3. Missionary (`Horizons_<B>_CIV4UnitInfos.xml`): copy `UNIT_SHINTO_MISSIONARY` - `Special SPECIALUNIT_PEOPLE`,
   `Combat UNITCOMBAT_MISSIONARY` + the 8 SubCombatTypes, `DefaultUnitAI UNITAI_MISSIONARY` + `UnitAIs`,
   `ReligionSpreads` (only its own religion, 80), `PrereqReligion`, `PrereqAndBuildings` = its monastery, `iCost`,
   `iAdvancedStartCost -1`, `UnitMeshGroups` (an existing missionary art define is fine), `FormationType
   FORMATION_TYPE_DEFAULT`, `MapCategoryTypes` (EARTH, or the space categories for a space-age faith), `Capture` = itself.
4. Buildings (`Horizons_<B>_CIV4BuildingInfos.xml`): temple (`SPECIALBUILDING_TEMPLE`, `ReligionType`,
   `PrereqReligion`, `ReligionChanges` 2, priest slot), monastery (`SPECIALBUILDING_MONASTERY`), cathedral
   (`SPECIALBUILDING_CATHEDRAL`, `PrereqInCityBuildings` the temple) - copy the Shinto set (1.3) and the pack's
   `iCost` house style; shrine in the same file: `HolyCity`, `ReligionType`, `GlobalReligionCommerce`,
   `GreatPeopleUnitType UNIT_PROPHET`, `iGreatPeopleRateChange 1`, `ReligionChanges` 1, NO `iCost`, `bNukeImmune`,
   `iConquestProb 100`, `MovieDefineTag` optional.
5. Prophet merge (`zDepend_Horizons_<B>_CIV4UnitInfos.xml`, the same form as `zDepend_Horizons_TY_CIV4UnitInfos.xml`):

```xml
<UnitInfo>
	<Type>UNIT_PROPHET</Type>
	<ReligionSpreads>
		<ReligionSpread><ReligionType>RELIGION_HZ_COSMISM</ReligionType><iReligionSpread>100</iReligionSpread></ReligionSpread>
	</ReligionSpreads>
	<Buildings>
		<BuildingType>BUILDING_HZ_COSMIST_SHRINE</BuildingType>
	</Buildings>
	<FormationType>FORMATION_TYPE_DEFAULT</FormationType>   <!-- restate, or the merge loses it -->
</UnitInfo>
```

   Both lists are united with the live ones (`CvUnitInfo.cpp` 5116, 5119-5128; `CvXMLLoadUtility.h` 679-691). The
   validator's unit loss list (`R7_TOOLS.md` "Sparse merge entries") applies.
6. Texts: `TXT_KEY_TECH_<X>` (= religion name), `_ADJECTIVE`, `_PEDIA`, `_QUOTE`, 4 buildings x (name + pedia),
   missionary name + pedia.
7. Glyphs: paint cells 8550 + 2*TGA (badge) and 8551 + 2*TGA (badge + small gold star top-right, like the live
   holy-city cells), in both `GameFont.tga` (20 px) and `GameFont_75.tga` (16 px); look at the live religion row
   first (`research\r8-res-faith\rows0_16_GameFont.png`). Needs the cell-by-code variant of the font tool (3.2).
8. Optional: `UNITCOMBAT_RELIGION_<X>` (+ button), a missionary effect, wonders with `PrereqReligion`, leader
   `FavoriteReligion` for new pack leaders, events with the religion.

### 6.2 One new corporation (example `CORPORATION_HZ_HANSA`, TGA 23)

1. `Modules\Horizons\Horizons_<B>_CIV4CorporationInfo.xml`, root
   `<Civ4CorporationInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml"><CorporationInfos>`:

```xml
<CorporationInfo>
	<Type>CORPORATION_HZ_HANSA</Type>
	<Description>TXT_KEY_CORPORATION_HZ_HANSA</Description>
	<Civilopedia>TXT_KEY_BUILDING_HQ_HZ_HANSA_PEDIA</Civilopedia>
	<TechPrereq>NONE</TechPrereq>          <!-- or a NEW tech: then the first discoverer founds it automatically -->
	<iSpreadFactor>200</iSpreadFactor>
	<iSpreadCost>50</iSpreadCost>
	<iMaintenance>100</iMaintenance>       <!-- per prereq bonus; x (17 + pop) / 18 per city (4.2) -->
	<iTGAIndex>23</iTGAIndex>              <!-- REQUIRED, unique, next free: 23, 24, ... max 49 -->
	<PrereqBonuses>                        <!-- sharing ANY bonus with another corporation = competition -->
		<BonusType>BONUS_FUR</BonusType>
		<BonusType>BONUS_SALT</BonusType>
	</PrereqBonuses>
	<HeadquarterCommerces><iHeadquarterCommerce>4</iHeadquarterCommerce><iHeadquarterCommerce>0</iHeadquarterCommerce><iHeadquarterCommerce>0</iHeadquarterCommerce></HeadquarterCommerces>
	<BonusProduced>NONE</BonusProduced>
	<CommercesProduced><iCommerceProduced>100</iCommerceProduced><iCommerceProduced>0</iCommerceProduced><iCommerceProduced>0</iCommerceProduced></CommercesProduced>
	<YieldsProduced><iYieldProduced>0</iYieldProduced><iYieldProduced>0</iYieldProduced><iYieldProduced>0</iYieldProduced></YieldsProduced>
	<iHappiness>0</iHappiness>
	<iHealth>0</iHealth>
	<Button>Art/Interface/Buttons/Corporations/HZ_Hansa.dds</Button>
	<MovieFile>NONE</MovieFile>
	<MovieSound>NONE</MovieSound>
	<Sound>AS2D_BUILD_BANK</Sound>
	<iSpread>60</iSpread>                  <!-- used by Realistic Corporations only -->
</CorporationInfo>
```

   (Bonus choice is illustrative - check it against 4.1: fur is a live prereq of no corporation, salt is one of
   McDowells' and Wonka's, so this example WOULD compete with those two.)
2. HQ building (copy `BUILDING_HQ_MOONBEAN_COFFEE`): `SpecialBuildingType SPECIALBUILDING_CORPORATION_HQ`,
   `iMaxGlobalInstances 1`, `PrereqTech` (decides the era), `FoundsCorporation`, `GlobalCorporationCommerce`,
   `GreatPeopleUnitType`, `iConquestProb 100`, `bNukeImmune 1`, no `iCost`.
3. Franchise building (optional; copy `BUILDING_MOONBEAN_COFFEESHOP`): `SPECIALBUILDING_CORPORATION`,
   `PrereqCorporation`, `iCost`, effects.
4. Executive (copy `UNIT_MOONBEAN_EXECUTIVE`): `Combat UNITCOMBAT_EXECUTIVE` + SubCombatTypes, `DefaultUnitAI
   UNITAI_MISSIONARY` + `UnitAIs`, `CorporationSpreads` 40, `PrereqCorporation`, `PrereqAndBuildings` = the HQ,
   `iCost`, `iInstanceCostModifier`, art, `FormationType`.
5. Founding path: merge entry of the Great Person that should found it (Type + `<Buildings>` + `FormationType`, as
   6.1 step 5) - or `TechPrereq` = a new tech.
6. Texts (~6 keys), button, 2 glyph cells: 8650 + 2*TGA and 8651 + 2*TGA (HQ variant with star).

### 6.3 Checks a validator should make

* `iTGAIndex` present, unique across core + modules, contiguous after the live maximum, <= 49.
* Religion `TechPrereq` is a new tech (not known in the player's save), `bGlobal`, a leaf; only one religion per tech.
* Every religion has a missionary with `UNITAI_MISSIONARY`, a shrine in the `UNIT_PROPHET` merge, a `_D.dds` button.
* Corporation prereq bonuses: list every live / new corporation sharing a bonus (= competitors) for the designer.
* HQ reachable: listed by some unit's `<Buildings>` (merge) or has `iCost`, or the corporation has a `TechPrereq`.
* Glyph cells painted (not white) in both textures for every new TGA.

## 7. Tests needed in the game

| id | what | look at |
|---|---|---|
| F0 | BEFORE anything: do LIVE religion / corporation font icons show in this install? | a city bar on the main map of a city with a religion (or holy city), the religion advisor's city table, a help line "+1 happy from <religion icon>"; expected per 3.3: no icon (or garbage). Run in the player's save (religions exist there) |
| F1 | after the DLL fix (if F0 confirms): same places | live icons appear; plus a repeat of the round-7 G1 / G2 resource glyph check (codes must not move) |
| F2 | new glyph cells | the new religion's normal and holy-city icon, a new corporation's normal and HQ icon, at a high and a low resolution (`GameFont_75.tga`) |
| R1 | new religion in a NEW game: research its tech first | founding popup / movie, holy city chosen, free missionary, Great Prophet granted; the prophet can build the new shrine (merge works); pedia + religion advisor list it with button and `_D` button |
| R2 | the player's OLD save with new religions / corporations installed | save loads; religion advisor shows the new ones as unfounded; their techs are researchable; discovering one founds the religion (`CvGame::read` 8327-8351 path) |
| R3 | AI | in an autoplay, an AI founds a new religion, trains its missionary, spreads it; `BBAI.log` / religion advisor |
| R4 | TGA trap guard | `Logs\` and the religion count after load: `GC.getNumReligionInfos()` = 29 + new (a religion missing would mean a TGA problem) |
| C1 | new corporation: found it (Great Person or tech), train an executive, spread to a city with its bonuses | yields / commerce / maintenance in the city screen; competition: spreading into a city with a corporation that shares a bonus removes the old one |
| C2 | maintenance in a megacity | finance advisor in an orbital megacity: corporation upkeep x (17 + pop) / 18 (4.2) |
| H1 | (only if Heritage is used) module `HeritageInfos.xml` loads | the heritage advisor / pedia lists the new entry; the granting unit offers the mission |

