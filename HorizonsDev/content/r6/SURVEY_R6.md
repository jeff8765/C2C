# Round 6 "Atlas" - content survey (2026-11-13)

Read-only survey of the INSTALLED mod (core XML + every loaded module incl. Horizons rounds 1-5), not of the
pre-pack `HorizonsDev\survey` snapshot. Loader: `HorizonsDev\survey\c2c_model.py` (MLF walk, WoC merge semantics),
driven by scripts in the session scratchpad `...\scratchpad\survey\` (`load_all.py` builds the model, then
`civs.py`, `cands.py`, `feats.py`, `featrefs.py`, `nwsearch.py`, `generic.py`, `outbound.py`, `techs.py`,
`names_tsv.py`). Name searches are whole-word, case/accent/apostrophe-insensitive over every English text value
(same normalisation idea as `tools\name_check.py`); "name hit" = a text of <= 80 characters (names, titles,
choices), "mention" = longer text (pedia/strategy).

Companion files: `names_existing_r6.tsv` (15,986 rows: kind, Type, English name, source, Horizons batch, tech era,
gating state) and `tech_eras_r6.tsv` (824 enabled techs).

## a. Civilizations and leaders today

**What is loaded.** `Assets\Modules\MLF_CIV4ModularLoadingControls.xml`, configuration `Modules_Main_1`. Loaded leaf
folders: `Alt_Timelines\Lara_Croft`, `Alt_Timelines\Megafauna`, `Cultures`, `Pepper2000`, `FutureBuildings`,
`Horizons`, `Thunderbrd\Traits`, `NotSoGood`. NOT loaded: `P2K_Multimaps_Test`, `zWIP` (bLoad 0); the 11 punk folders
under `Alt_Timelines` (Clockpunk, Steampunk, Dieselpunk, Biopunk, Cyberpunk, Apocalypse, Atompunk, Nanopunk,
Crystalpunk, Spacepunk, Starpunk); `Bad_Karma` is bLoad 1 but all six children are bLoad 0 (Locusts_Normal, Fantasy,
Andromeda_Strain, Bandits_and_Pirates, War_Of_The_Worlds, Building_Meltdown), so nothing of it loads. Only core
(`XML\Civilizations\CIV4CivilizationInfos.xml`, `CIV4LeaderHeadInfos.xml`) and `Horizons` (batch LD) define
civilizations or leaders - no other folder, loaded or not, has such files.

**Totals:** 52 playable civilizations (48 core + 4 Horizons) + 6 NPC civilizations; 131 LeaderHeadInfos = 128
playable leaders (116 core + 12 Horizons) + 3 NPC leaders (LEADER_BARBARIAN, LEADER_NEANDERTHAL, LEADER_GREEN_MAN).
(HZ) = added by Horizons batch LD (8 to existing civs through merge entries, 4 on new civs).

| Type | name (short / long) | leaders |
|---|---|---|
| CIVILIZATION_ABORIGINES | Aborigines / Aboriginal Empire | LEADER_YAGAN Yagan; LEADER_YUNUPINGU Yunupingu |
| CIVILIZATION_AMERICA | America / American Empire | LEADER_WASHINGTON Washington; LEADER_FRANKLIN_ROOSEVELT Roosevelt; LEADER_LINCOLN Lincoln |
| CIVILIZATION_ARABIA | Arabia / Arabian Empire | LEADER_SALADIN Saladin; LEADER_ABUBAKR Abu Bakr; LEADER_HARUN Harun al-Rashid |
| CIVILIZATION_ASSYRIA | Assyria / Assyrian Empire | LEADER_ASHUR Ashurbanipal; LEADER_SENNACHERIB Sennacherib |
| CIVILIZATION_AUSTRALIA | Australia / Australian Empire | LEADER_CURTIN Curtin; LEADER_MENZIES Menzies |
| CIVILIZATION_AZTEC | Aztec / Aztec Empire | LEADER_MONTEZUMA Montezuma; LEADER_ATOTOZTLI Atotoztli; LEADER_ITZCOATL Itzcoatl |
| CIVILIZATION_BABYLON | Babylon / Babylonian Empire | LEADER_HAMMURABI Hammurabi; LEADER_NEBUCHADREZZAR Nebuchadrezzar II |
| CIVILIZATION_BRAZIL | Brazil / Brazilian Empire | LEADER_PEDRO_II Dom Pedro II; LEADER_HZ_ISABEL Princess Isabel (HZ) |
| CIVILIZATION_BYZANTIUM | Byzantium / Byzantine Empire | LEADER_JUSTINIAN Justinian I; LEADER_BASIL Basil; LEADER_THEODORA Theodora |
| CIVILIZATION_CARTHAGE | Carthage / Carthaginian Empire | LEADER_HANNIBAL Hannibal; LEADER_DIDO Dido |
| CIVILIZATION_CELT | Celtia / Celtic Empire | LEADER_BRENNUS Brennus; LEADER_BOUDICA Boudica |
| CIVILIZATION_CHINA | China / Chinese Empire | LEADER_QIN_SHI_HUANG Qin Shi Huang; LEADER_CHINESE_LEADER Mao Zedong; LEADER_TAIZONG Taizong; LEADER_WU Wu |
| CIVILIZATION_DENMARK | Denmark / Danish Empire | LEADER_CANUTE Canute the Great; LEADER_CHRISTIAN_IV Christian IV; LEADER_MARGRETE Margrete I |
| CIVILIZATION_EGYPT | Egypt / Egyptian Empire | LEADER_HATSHEPSUT Hatshepsut; LEADER_RAMESSES Ramesses II; LEADER_CLEOPATRA Cleopatra; LEADER_NEFERTITI Nefertiti |
| CIVILIZATION_ENGLAND | England / English Empire | LEADER_ELIZABETH Elizabeth; LEADER_VICTORIA Victoria; LEADER_CHURCHILL Churchill; LEADER_HENRY_VIII Henry VIII |
| CIVILIZATION_ETHIOPIA | Ethiopia / Ethiopian Empire | LEADER_ZARA_YAQOB Zara Yaqob; LEADER_MENELIK Menelik II; LEADER_SELASSIE Selassie I |
| CIVILIZATION_FRANCE | France / French Empire | LEADER_LOUIS_XIV Louis XIV; LEADER_NAPOLEON Napoleon; LEADER_DE_GAULLE De Gaulle; LEADER_JOANOFARC Joan of Arc; LEADER_RICHELIEU Richelieu |
| CIVILIZATION_GERMANY | Germany / German Empire | LEADER_FREDERICK Frederick; LEADER_BISMARCK Bismarck; LEADER_HITLER Hitler |
| CIVILIZATION_GREECE | Greece / Greek Empire | LEADER_ALEXANDER Alexander; LEADER_PERICLES Pericles; LEADER_LEONIDAS Leonidas I |
| CIVILIZATION_HITTITES | Hatti / Hittite Empire | LEADER_SUPPI Suppiluliuma; LEADER_HZ_PUDUHEPA Puduhepa (HZ) |
| CIVILIZATION_HOLY_ROMAN | Holy Rome / Holy Roman Empire | LEADER_CHARLEMAGNE Charlemagne; LEADER_CHARLES_V Charles V |
| CIVILIZATION_INCA | Inca / Incan Empire | LEADER_HUAYNA_CAPAC Huayna Capac; LEADER_PACHACUTI Pachacuti |
| CIVILIZATION_INDIA | India / Indian Empire | LEADER_ASOKA Asoka; LEADER_GANDHI Gandhi; LEADER_HZ_AKBAR Akbar (HZ) |
| CIVILIZATION_IROQUOIS | Iroquois / Iroquois Empire | LEADER_DEGANAWIDA Deganawida; LEADER_HIAWATHA Hiawatha; LEADER_LOGAN Logan |
| CIVILIZATION_ISRAEL | Israel / Israeli Empire | LEADER_DAVID David; LEADER_SOLOMON Solomon; LEADER_BEN_GURION Ben Gurion |
| CIVILIZATION_JAPAN | Japan / Japanese Empire | LEADER_TOKUGAWA Tokugawa; LEADER_HIROHITO Hirohito; LEADER_MEIJI Meiji |
| CIVILIZATION_JIVARO | Jivaro / Jivaro Empire | LEADER_CHIEF_HEAD_HUNTER Chief Head Hunter |
| CIVILIZATION_KHMER | Khmer / Khmer Empire | LEADER_SURYAVARMAN Suryavarman II; LEADER_JAYAVARMAN Jayavarman VII |
| CIVILIZATION_KOREA | Korea / Korean Empire | LEADER_WANGKON Wang Kon; LEADER_KIM Kim Jong Il; LEADER_SEJONG Sejong |
| CIVILIZATION_MALI | Mali / Malinese Empire | LEADER_MANSA_MUSA Mansa Musa; LEADER_HZ_SUNDIATA Sundiata Keita (HZ) |
| CIVILIZATION_MAORI | Maori / Maori Empire | LEADER_HEKE Heke |
| CIVILIZATION_MAYA | Maya / Maya Empire | LEADER_PACAL Pacal II; LEADER_SMOKE_JAGUAR Smoke Jaguar; LEADER_HZ_LADY_SIX_SKY Lady Six Sky (HZ) |
| CIVILIZATION_MONGOL | Mongolia / Mongolian Empire | LEADER_GENGHIS_KHAN Genghis Khan; LEADER_KUBLAI_KHAN Kublai Khan |
| CIVILIZATION_NEANDERTHAL | Neanderthal / Neanderthal Empire | LEADER_WRUB Wrub |
| CIVILIZATION_NETHERLANDS | Netherlands / Dutch Empire | LEADER_WILLEM_VAN_ORANJE Willem van Oranje; LEADER_DE_WITT Johan de Witt; LEADER_WILHELMINA Wilhelmina |
| CIVILIZATION_OTTOMAN | Ottomans / Ottoman Empire (adj. Turkish) | LEADER_MEHMED Mehmed II; LEADER_SULEIMAN Suleiman |
| CIVILIZATION_PERSIA | Persia / Persian Empire | LEADER_CYRUS Cyrus; LEADER_DARIUS Darius I; LEADER_HZ_ABBAS Abbas the Great (HZ) |
| CIVILIZATION_POLYNESIA | Polynesia / Polynesian Empire | LEADER_KAMEHAMEHA Kamehameha; LEADER_SALAMASINA Salamasina |
| CIVILIZATION_PORTUGAL | Portugal / Portuguese Empire | LEADER_JOAO Joao II; LEADER_AFONSO Afonso I; LEADER_HTN Henry the Navigator |
| CIVILIZATION_ROME | Rome / Roman Empire | LEADER_JULIUS_CAESAR Julius Caesar; LEADER_AUGUSTUS Augustus Caesar; LEADER_CALIGULA Caligula; LEADER_HADRIAN Hadrian |
| CIVILIZATION_RUSSIA | Russia / Russian Empire | LEADER_PETER Peter; LEADER_CATHERINE Catherine; LEADER_STALIN Stalin; LEADER_IVAN Ivan IV; LEADER_LENIN Lenin |
| CIVILIZATION_SCANDINAVIA | Scandinavia / Viking Empire | LEADER_RAGNAR Ragnar; LEADER_HZ_GUSTAVUS_ADOLPHUS Gustavus Adolphus (HZ) |
| CIVILIZATION_SIAM | Siam / Siamese Empire | LEADER_RAMKHAM Ramkhamhaeng; LEADER_MONGKUT Mongkut |
| CIVILIZATION_SIOUX | Sioux / Sioux Empire | LEADER_SITTING_BULL Sitting Bull; LEADER_RED_CLOUD Red Cloud |
| CIVILIZATION_SPAIN | Spain / Spanish Empire | LEADER_ISABELLA Isabella; LEADER_FRANCO Francisco Franco; LEADER_PHILIP_II Philip II |
| CIVILIZATION_SUMERIA | Sumeria / Sumerian Empire | LEADER_GILGAMESH Gilgamesh; LEADER_HZ_UR_NAMMU Ur-Nammu (HZ) |
| CIVILIZATION_TUPI | Tupi / Tupi Empire | LEADER_CUNHAMBEBE Cunhambebe |
| CIVILIZATION_ZULU | Zululand / Zulu Empire | LEADER_SHAKA Shaka; LEADER_CETSHWAYO Cetshwayo |
| CIVILIZATION_HZ_SCYTHIA | Scythia / Scythian Kingdom | LEADER_HZ_TOMYRIS Tomyris (HZ) |
| CIVILIZATION_HZ_TIBET | Tibet / Tibetan Empire | LEADER_HZ_SONGTSEN_GAMPO Songtsen Gampo (HZ) |
| CIVILIZATION_HZ_POLAND | Poland / Kingdom of Poland | LEADER_HZ_CASIMIR Casimir the Great (HZ) |
| CIVILIZATION_HZ_BENIN | Benin / Kingdom of Benin (adj. Benin) | LEADER_HZ_EWUARE Ewuare (HZ) |

NPC (bPlayable 0): CIVILIZATION_NPC_PREDATOR "NPC Predators", _NPC_PREY "NPC Creatures", _NPC_BEAST "NPC Beasts",
_NPC_NEANDERTHAL "NPC Neanderthals", _NPC_INSECTOID "NPC Insectoids", _NPC_BARBARIAN "NPC Barbarian".

## b. Candidate civilizations

"Culture bldg" = `BUILDING_CULTURE_*` of the Cultures module (all exist as `Culture (X)`, 404 of them); its prereq is
`C_AC_<region>` + `C_L_<region>` (a new civ should get `BUILDING_C_N_<region>` + `BUILDING_C_AC_<region>` as free
buildings, as LD did, so that it can build its own culture). Many proposed leaders are already **hero units of the
Cultures module** (UNIT_*, culture-unlocked) and/or **great-person names** (TXT_KEY_GREAT_PERSON_*); the LD validator
treats that as WARN (live precedent: 32 leaders share such a name; LD shipped Sundiata Keita and Gustavus Adolphus
that way). TAKEN = exists as a civilization, or the leader (same person or same display name) is already a leader.

| candidate | civ | culture bldg (region) | proposed leader(s) | notes |
|---|---|---|---|---|
| Vietnam | FREE | VIETNAMESE (ASIAN), also CHAM | Trung Trac FREE; Le Loi FREE | hero unit UNIT_QUANG_TRUNG "Quang Trung" (other person) |
| Majapahit / Indonesia | FREE | INDONESIAN (ASIAN), JAVANESE + SUNDANESE (OCEANIAN) | Gajah Mada FREE; Tribhuwana FREE | - |
| Chola / Tamil | FREE | CHOLA, TAMIL, DRAVIDIAN (all ASIAN) | Rajaraja I = hero UNIT_RAJARAJA_CHOLA "Rajaraja Chola I" + GP "Rajaraja Chola I" (WARN); Rajendra I = GP "Rajendra Chola I" (WARN) | related civ India |
| Nubia / Kush | FREE | NUBIAN, KUSHITE (AFRICAN) | Amanirenas FREE; Taharqa = hero UNIT_TAHARQA "Taharqa" (WARN) | hero UNIT_PIYE + GP Piye; HZ project "Nubian Monuments Campaign"; city key TXT_KEY_CITY_NAME_NUBIAN |
| Swahili / Kilwa | FREE | SWAHILI, ZANZIBARI (AFRICAN) | al-Hasan ibn Sulaiman FREE | - |
| Kongo | FREE | KONGOLESE (AFRICAN) | **Afonso I: display name TAKEN** by LEADER_AFONSO "Afonso I" (Portugal; Afonso Henriques) - use "Nzinga Mbemba" or "Afonso I of Kongo" | hero UNIT_AFONSO_HENRIQUES |
| Phoenicia | FREE | PHOENICIAN (MIDDLE_EASTERN) | Hiram I = GP "Hiram I" (WARN) | Carthage exists (LEADER_DIDO Dido, Hannibal); unit UNIT_PHOENICAN_BIREME; city key TYRE |
| Armenia | FREE | ARMENIAN (MIDDLE_EASTERN) | Tigranes the Great FREE | - |
| Georgia | FREE | GEORGIAN (MIDDLE_EASTERN) | Tamar FREE | - |
| Hungary | FREE | HUNGARIAN (EUROPEAN) | Matthias Corvinus FREE; Stephen I = hero UNIT_STEPHEN_I "Stephen I" (same person, WARN) | GP Stephen Bathory, hero Stephen Uros IV Dusan |
| Bulgaria | FREE | BULGARIAN (EUROPEAN) | Simeon I = hero UNIT_SIMEON "Simeon I" (same person, WARN) | - |
| Lithuania | FREE | LITHUANIAN (EUROPEAN) | Vytautas FREE | - |
| Bohemia | FREE | CZECH (EUROPEAN) | Charles IV FREE | Charles IV was also Holy Roman Emperor; CIVILIZATION_HOLY_ROMAN has Charlemagne, Charles V |
| Venice / Italy | FREE | VENETIAN, ITALIAN (EUROPEAN) | Enrico Dandolo = hero UNIT_ENRICO_DANDOLO + GP (WARN) | BUILDING_VENETIAN_ARSENAL, BUILDING_FUTURE_VENICE "Future Venice" exist |
| Goths | FREE | GOTH (EUROPEAN) | Theodoric FREE | GP "Alaric the Visigoth" |
| Timurids | FREE | TIMURID (MIDDLE_EASTERN) | Timur = hero UNIT_TIMUR + GP "Timur" (WARN) | related Mongolia |
| Mughals | FREE (civ) | MUGHAL (ASIAN) | **Akbar TAKEN**: LEADER_HZ_AKBAR is an India leader (round 2); also GP "Jalaluddin Akbar" | hero UNIT_MUGHAL_BABUR "Babur" + GP Babur |
| Burma | FREE | BURMESE (ASIAN) | Bayinnaung FREE | - |
| Philippines | FREE | FILIPINO (ASIAN), TAGALOG (OCEANIAN) | Lapu-Lapu = hero UNIT_LAPU_LAPU "Lapu Lapu" (WARN) | - |
| Ryukyu | FREE | none (no Ryukyuan culture; nearest JAPANESE) | Sho Shin FREE | - |
| Hawaii | FREE (civ) | HAWAIIAN (OCEANIAN) | **Kamehameha TAKEN**: LEADER_KAMEHAMEHA "Kamehameha" leads CIVILIZATION_POLYNESIA | BUILDING_HAWAIIAN_SURFBOARD_CARVER, BONUS_HAWAIIAN_SURFBOARDS |
| Mapuche | FREE | MAPUCHE (SOUTH_AMERICAN) | Lautaro = GP "Lautaro" (Horizons great-people list, WARN) | - |
| Muisca | FREE | MUISCA (SOUTH_AMERICAN) | (none proposed) | - |
| Cherokee | FREE | CHEROKEE (NORTH_AMERICAN) | Sequoyah FREE | UNIT_CHEROKEE_RIFLEMAN; city key CHEROKEE |
| Comanche | FREE | COMANCHE (NORTH_AMERICAN) | Quanah Parker FREE | UNIT_COMANCHE_HORSE_ARCHER |
| Shawnee | FREE | none | Tecumseh = GP "Tecumseh" (Horizons, WARN) | - |
| Haiti | FREE | HAITIAN (needs C_AC_NORTH_AMERICAN + EUROPEAN + AFRICAN) | Toussaint Louverture FREE | UNIT_HAITIAN_REBEL |
| Gran Colombia | FREE | COLOMBIAN (+ EUROPEAN), VENEZUELAN | Simon Bolivar = GP "Simon Bolivar" (WARN; also TXT_KEY_DQ_LEADER_NAME_10) | - |
| Mexico | FREE | MEXICAN (+ EUROPEAN) | Benito Juarez FREE | - |
| Argentina | FREE | ARGENTINIAN (+ EUROPEAN) | Jose de San Martin = hero UNIT_SAN_MARTIN "Jose de San Martin" (WARN) | - |
| Canada | FREE | CANADIAN (+ EUROPEAN), QUEBECKER | John A. Macdonald FREE | UNIT_CANADIAN_MOUNTIE |
| Morocco | FREE | MOROCCAN (AFRICAN) | Ahmad al-Mansur = GP "Ahmad I Al-Mansur Saadi" (same person, WARN); hero UNIT_AL_MANSUR "Al Mansur" is the Abbasid caliph (name clash) | - |
| Songhai | FREE | SONGHAI (AFRICAN) | Askia Muhammad = hero UNIT_ASKIA "Askia" + GP "Askia Mohammad I" (WARN) | GP Sonni Ali, Askia Ishaq II |
| Ashanti | FREE | ASHANTI (AFRICAN) | Osei Tutu FREE | - |
| Hausa | FREE | HAUSA (AFRICAN) | Amina of Zazzau = hero UNIT_AMINA "Amina" (same person, WARN) | city key ZARIA |
| Great Zimbabwe / Mutapa | FREE | MUTAPA, ZIMBABWEAN (AFRICAN) | Nyatsimba Mutota FREE | wonder BUILDING_GREAT_ZIMBABWE |
| Madagascar | FREE | MALAGASY (OCEANIAN), MERINA (AFRICAN) | Ranavalona I FREE | - |
| Sami | FREE | SAMI (EUROPEAN) | - | - |
| Inuit | FREE | INUIT (NORTH_AMERICAN) | - | UNIT_INUIT_HARPOONER; HZ race "The Voyage to Thule" |
| Minoans | FREE | MINOAN (EUROPEAN) | - | city key MINOAN |
| Etruscans | FREE | ETRUSCAN (EUROPEAN) | - | city key ETRUSCAN |
| Nabataeans | FREE | NABATEANS (MIDDLE_EASTERN) | Aretas IV FREE, but hero UNIT_ARETAS_III + GP "Aretas III" (similar name) | wonder BUILDING_PETRA, UNIT_PETRA_GUARD |
| Sogdia | FREE | none (TRANSOXANIAN is the region) | - | HZ saga chapter "The Sogdian Caravans" |
| Gokturks | FREE | GOKTURK (ASIAN) | Bumin FREE | - |
| Huns | FREE | HUN (EUROPEAN) | Attila FREE | city key HUN |
| Khazars | FREE | KHAZAR (ASIAN) | - | BUILDING_KHAZAR_ISLANDS |
| Tonga | FREE | TONGAN (OCEANIAN) | Tu'i Tonga FREE (a title, not a person) | Polynesia (Salamasina of Samoa) overlaps |
| Olmec | FREE | OLMEC (NORTH_AMERICAN) | - | BUILDING_OLMEC_JADE_CARVER, UNIT_OLMEC_EAGLE_WARRIOR |
| Toltec | FREE | TOLTEC (NORTH_AMERICAN) | Topiltzin FREE ("Quetzalcoatl" is a bonus / buildings) | related Aztec; city key TULA |
| Mississippians / Cahokia | FREE | MISSISSIPPIAN (NORTH_AMERICAN) | - | wonder BUILDING_CAHOKIA_MOUNDS; city key CAHOKIA |
| Pueblo | FREE | ANASAZI, HOPI, ZUNI (NORTH_AMERICAN) | Po'pay FREE | UNIT_PUEBLO_REBEL |
| Harappa | FREE | INDUS (ASIAN) | - | UNIT_HARAPPA_WATCHER, BUILDING_HARAPPAN_FAKE_GEMS; city key HARAPPA |

**FREE civilizations: all 51 candidates** (none exists as a civilization). Leaders TAKEN: Akbar (India, HZ),
Kamehameha (Polynesia), Afonso I (display name of Portugal's LEADER_AFONSO). Already in the game as related leaders:
Dido (Carthage), Charlemagne / Charles V (Holy Rome), Salamasina (Polynesia). No leader named Attila, Timur
(as leader), Tamar, Theodoric etc. exists. Culture-region tags used by the Cultures module: ASIAN, OCEANIAN, AFRICAN,
MIDDLE_EASTERN, EUROPEAN, NORTH_AMERICAN, SOUTH_AMERICAN.

**How batch LD did it** (`HorizonsDev\staging\LD\notes_LD.md`, `core_patch_LD.md`, generator `_work\gen_ld.py` +
texts `_work\texts_ld.py`, validator rules in `tools\hz_validate.py`):
1. `Modules\Horizons\Horizons_LD_CIV4LeaderHeadInfos.xml`: one LeaderHeadInfo per leader, every AI field copied from
   a kindred live leader (personality, four diplomacy-music blocks, flavours), 3 traits (2 positive, 1 negative) each
   with its `<trait>1` twin (6 rows), FavoriteCivic / FavoriteReligion (NONE allowed).
2. `..._CIV4CivilizationInfos.xml`: new civs = full entry (Description / ShortDescription / Adjective / Civilopedia,
   ArtDefineTag, DefaultPlayerColor, ArtStyleType, UnitArtStyleType, sounds, >= 30 city keys, FreeBuildings PALACE +
   BUILDING_C_N_<region> + BUILDING_C_AC_<region>, the common 15 InitialCivics, Leaders). Extra leader for an EXISTING
   civ = merge entry with Type + InitialCivics (must restate the core list verbatim - DLL copyNonDefaults trap) +
   Leaders only, no bForceOverwrite (leader flags are OR-ed, proven in CvInfos.cpp:10912-11046).
3. Art defines: `..._CIV4ArtDefines_Leaderhead.xml` (NIF `art/LeaderHeads/Horizons/hz_<id>.dds` 352x452 opaque,
   Button `hz_<id>_btn.dds` 64x64), `..._CIV4ArtDefines_Civilization.xml` (Path = flag decal
   `art/Interface/TeamColor/Horizons/hz_<civ>_flag.dds` 128x128 white emblem on alpha, Button `hz_<civ>_btn.dds`).
4. Colours: `..._CIV4ColorVals.xml` (new COLOR_*) + `..._CIV4PlayerColorInfos.xml` (PLAYERCOLOR_* pairs).
5. Text: `XML\GameText\Modules\Horizons\Horizons_LD_CIV4GameText.xml` - TXT_KEY_LEADER_HZ_<X>(_PEDIA),
   TXT_KEY_CIVILIZATION_HZ_<X>(_SHORT_DESC/_ADJECTIVE/_PEDIA), city keys (173 keys for 12 leaders + 4 civs).
6. Python (installed with `.pre-horizons.bak`; helper `_work\apply_core_patch_ld.py check|apply`):
   REQUIRED `Assets\Python\EntryPoints\CvCultureLinkInterface.py` - add a guarded
   `coords.append(GeographicalCoordinate("CIVILIZATION_HZ_X", lat, lon))` after the last entry (now lines 337-344),
   else Culturally Linked Starts raises KeyError; OPTIONAL `Assets\Python\Contrib\DynamicCivNames.py` - add female
   leaders to the `femaleLeaders` tuple (line ~46). Everything else (RebelTypes, RandomNameUtils, Revolution,
   BarbarianCiv, civil-war DerivativeCiv) falls back safely.
7. Fresh game required (leader / civ indices shift). Validator: merge-entry rules, twins, art define, colour,
   culture-link WARN until the Python patch is in.

## c. Natural wonders

22 features `FEATURE_PLATY_*` (all core, `XML\Terrain\CIV4FeatureInfos.xml`) + 2 state variants of the reef
(FEATURE_GREAT_BARRIER_REEF_BEACON "Great Barrier Reef (Beacon)", _LIGHTHOUSE "... (Lighthouse)"). Common to all 22:
bNoCity, bNukeImmune, bIgnoreTerrainCulture; all except the reef also bNoImprovement + bNoBonus. Each has a discovery
movie `ART_DEF_MOVIE_<suffix>` -> `Art/Movies/Natural Wonders/*.bik`. "Linked" = buildings with that feature in
`PrereqOrFeature` (WN = its own `BUILDING_WONDER_OF_NATURE_*`, F = festival, P = Presence-of auto building, L = lab /
gatherer, NP / MP = improvement Nature / Marine Preserve valid on it).

| Type | name | terrains | flags beyond the common ones | linked |
|---|---|---|---|---|
| FEATURE_PLATY_AUYANTEPUI | Auyántepui | GRASSLAND | peak, flatland, no coast | WN |
| FEATURE_PLATY_GREAT_BARRIER | Great Barrier Reef | COAST_TROPICAL | 2 plots (lBigWonder); yield 1F 0H 2C; move 5; 15 dmg/turn; culture distance 2; improvements allowed (Beacon/Lighthouse builds, Tidal Harness, Sea Mill); -5 water pollution near | WN, F marine, P coral, Coral Castle WW, Sponge Farm/Gatherer, MP, spawn SPAWN_REEF_SHARK_NATIVE, promo PROMOTION_CARAVAN_SHALLOW_DRAFT |
| FEATURE_PLATY_EVEREST | Mount Everest | ICE PERMAFROST JAGGED TUNDRA | peak, move 2 | WN "(Mt. Everest)", NP |
| FEATURE_PLATY_FUJI | Mount Fuji | ICE PERMAFROST JAGGED TUNDRA | peak; Python volcano | WN "(Mt. Fuji)", F fire, P volcano, Volcanology Lab, Lava Rock Gatherer, HZ Caldera Cooling Wells, NP |
| FEATURE_PLATY_AURORA | Aurora | ICE TUNDRA TAIGA | latitude 70-90 only (lLatitude) | **none** (no Wonder of Nature building) |
| FEATURE_PLATY_BAIKAL | Lake Baikal | GRASSLAND PLAINS TAIGA | flatland, no coast, no river, adds fresh water | WN, NP |
| FEATURE_PLATY_BARRINGER_CRATER | Barringer Crater | SCRUB DESERT BARREN | flatland | WN, F earth, P crater, Meteorite Lab, NP |
| FEATURE_PLATY_BASALT_ORGAN | Basalt Organ | SALT_FLATS BARREN ROCKY | flatland, +25% defence | WN, F earth, NP |
| FEATURE_PLATY_DEVILS_TABLE | Devil's Table | PLAINS DESERT SCRUB | +25% defence | WN, F earth, P landform, NP |
| FEATURE_PLATY_SOPKA | Klyuchevskaya Sopka | ICE PERMAFROST JAGGED TUNDRA | peak + flatland; Python volcano | WN "(Sopka)", F fire, P volcano, labs, Caldera Wells, NP |
| FEATURE_PLATY_KRAKATOA | Krakatoa | COAST COAST_TROPICAL SEA SEA_TROPICAL | peak (on water); Python volcano | WN, F fire, P volcano, labs, Caldera Wells |
| FEATURE_PLATY_NGORONGORO_CRATER | Ngorongoro Crater | PLAINS GRASSLAND SCRUB | flatland, fresh water | WN, F earth, P crater, Meteorite Lab, NP |
| FEATURE_PLATY_NUKUORO | Nukuoro | COAST_TROPICAL | move 2 | WN, F earth, NP, MP |
| FEATURE_PLATY_PAMUKKALE | Pamukkale | TAIGA ICE TUNDRA (sic) | flatland, fresh water, move 2 | WN, NP |
| FEATURE_PLATY_PRAVCICKA_BRANA | Pravcicka Brana | PLAINS ROCKY SCRUB | flatland, +25% def, move 2 | WN, F earth, NP |
| FEATURE_PLATY_SHARK_BAY | Shark Bay | COAST COAST_TROPICAL | +25% def, move 2 | WN, MP |
| FEATURE_PLATY_SINAI | Mt. Sinai | DESERT DUNES | peak, flatland | WN "(Mt. Sinai)", NP |
| FEATURE_PLATY_SUGARLOAF | Sugarloaf Mountain | COAST COAST_TROPICAL COAST_POLAR | peak, bNoCoast | WN "(Sugarloaf)", MP |
| FEATURE_PLATY_ULURU | Uluru | DESERT SCRUB | flatland, +25% def | WN, F earth, NP |
| FEATURE_PLATY_VICTORIA_FALLS | Victoria Falls | LUSH MUDDY MARSH | flatland, no river, fresh water | WN, NP |
| FEATURE_PLATY_KILIMANJARO | Kilimanjaro | SCRUB | peak, move 2; Python volcano | WN, F fire, P volcano, labs, Caldera Wells |
| FEATURE_PLATY_DEAD_SEA | Dead Sea | SALT_FLATS DESERT | flatland, no river | WN |

The 21 `BUILDING_WONDER_OF_NATURE_<X>` "Wonder of Nature (X)" (core `Regular_CIV4BuildingInfos.xml`): ordinary
buildings, TECH_LANGUAGE, iCost 10, Earth only, PrereqOrFeature = that wonder, typically +2-3 hammers/food, +2-10
culture, +3 happy, +1 trade route, +2 GP points (16 prophet, 3 scientist, 2 artist) and TechYieldChanges; EnabledCivilizationTypes
NPC_NEANDERTHAL only widens access for that NPC (CvCity.cpp:2582). They already are "one building per wonder".
Other users: BUILDING_GRAND_EARTH_FESTIVAL / _FIRE_ / _MARINE_ (WW, Celebration), BUILDING_PRESENCE_OF_VOLCANO /
_CRATER / _LANDFORM / _CORAL (bAutoBuild folklore markers), BUILDING_METEORITE_LAB, BUILDING_VOLCANOLOGY_LAB,
BUILDING_LAVA_ROCK_GATHERER, BUILDING_CORAL_CASTLE, BUILDING_SPONGE_FARM / _GATHERER, BUILDING_HZ_CALDERA_COOLING_WELLS
(Horizons FW), IMPROVEMENT_NATURE_PRESERVE / _MARINE_PRESERVE (FeatureMakesValids), IMPROVEMENT_LIGHTHOUSE / _BEACON_
GREAT_BARRIER_REEF, BUILD_* for them. No event trigger (core or Horizons) requires any FEATURE_PLATY_* .
PrereqOrFeature = the feature on any plot of the city's radius owned by the team, or unowned when Strict Vicinity is
off (CvCity.cpp:20296-20320).

**Python / map hooks a new `FEATURE_PLATY_HZ_*` meets (or must be added to):**
- `Assets\Python\Platyping\NaturalWonders.py` `placeNaturalWonders()`: places EVERY feature whose Type contains
  `FEATURE_PLATY_` exactly once, on a random plot where `canHaveFeature` is true, no bonus, no other PLATY feature
  within 2 plots (3 for `lBigWonder`); `lBigWonder = ["FEATURE_PLATY_GREAT_BARRIER"]` (2 plots),
  `lLatitude = [("FEATURE_PLATY_AURORA", 70, 90)]`. Called at the end of `CvMapGeneratorUtil.placeC2CBonuses()` (line
  1745), which all 26 `PrivateMaps\C2C_*.py` scripts use (C2C_World / C2C_World_Remixed also call it directly;
  C2C_Sol via `afterGeneration -> MGU.placeC2CBonuses()`). Fixed scenario maps (`*.CivBeyondSwordWBSave` in
  PublicMaps / PrivateMaps) carry their own placed PLATY features - new wonders never appear there (batch AY).
- `checkReveal()` via `Assets\Config\NaturalWonders.xml` -> `NaturalWonder_EM.onPlotRevealed`: first discoverer gets
  50 gold x speed %, popup `showWonderMovie` + message (TXT_KEY_WONDERDISCOVERED_YOU / _MET_FIRST_WONDER /
  _FIRST_FOUND_WONDER). Generic for any PLATY type. (`onCityBuilt`/`onCityRazed` hooks are commented out; the
  functions they name do not exist.)
- `Assets\Python\Screens\CvWonderMovieScreen.py:41` looks up `ART_DEF_MOVIE_` + the Type text after `_PLATY_` ->
  FEATURE_PLATY_HZ_X needs `ART_DEF_MOVIE_HZ_X` (.bik/.nif/.dds; anything else = no picture).
- `Assets\Python\Screens\Pedia\Pedia.py:579, 1080`: the pedia's "Natural Wonders" category = features with `_PLATY_`.
- `Assets\Python\EntryPoints\CvRandomEventInterface.py`: `canDoNewVolcano` (5980-6022) has a HARD-CODED list of the
  22 + 2 reef variants that block a new volcano; EVENTTRIGGER_VOLCANO_ERUPTION_NEW (weight 1, recurring, any plot
  passing that test) would turn an unlisted new wonder into FEATURE_VOLCANO_ACTIVE -> new wonders must be added (or
  the test changed to the `FEATURE_PLATY_` prefix). `canDoOldVolcano` (6025) and `doVolcanoPlot` (6191) list the
  volcanic wonders (Fuji, Sopka, Krakatoa, Kilimanjaro) - Erebus / Etna / Vesuvius / Paricutin would join here.
- `PrivateMaps\C2C_Sol.py:1188` keeps the water terrain under any PLATY feature.
- Sol map terrains available for space wonders (C2C_Sol): LUNAR_HIGHLAND / _MARE / _REGOLITH / _RILLE / _DOME, MARTIAN_*
  (BARREN DESERT DUNES ICE PERMAFROST PLAINS ROCKY), MERCURY, VENUS / _HIGHLANDS / _LOWLANDS, JUPITER, IO, EUROPA,
  GANYMEDE, CALLISTO, SATURN, TITAN, METHANE_OCEAN, ENCELADUS, URANUS, UMBRIEL, NEPTUNE, TRITON, ASTEROID_SURFACE,
  KUIPER_BELT_OBJECT, INNER_ / OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE, CISLUNAR_SPACE, ORBIT, SUN (impassable).
  Pepper2000 features already placed there: FEATURE_CRATER_SMALL/_MEDIUM/_LARGE (lunar), FEATURE_ASTEROIDS,
  FEATURE_PLANETARY_RING "Planetary Ring" (OUTER_SOLAR_SYSTEM), FEATURE_SMALL_MOON, FEATURE_SEDNOID,
  FEATURE_OORT_CLOUD.

**Candidates - existing objects with the same or a confusingly similar name** (Type of the existing object):

| candidate | collision / near-collision |
|---|---|
| **Ayers Rock** | DUPLICATE of FEATURE_PLATY_ULURU "Uluru" (its pedia: "also known as Ayers Rock") + BUILDING_WONDER_OF_NATURE_ULURU |
| **Lake Baikal** | DUPLICATE: FEATURE_PLATY_BAIKAL "Lake Baikal" + BUILDING_WONDER_OF_NATURE_LAKE_BAIKAL |
| **Dead Sea** | DUPLICATE: FEATURE_PLATY_DEAD_SEA "Dead Sea" + BUILDING_WONDER_OF_NATURE_DEAD_SEA |
| **Yellowstone** | BUILDING_HZ_YELLOWSTONE "Yellowstone" (Horizons WW, Wildlife Conservation, needs Ranger Station + forest; its pedia names Old Faithful); EVENTTRIGGER_HZ_GEYSER_SEASON requires it |
| Old Faithful / Grand Prismatic Spring | inside Yellowstone (above); BUILDING_FB5_NITROGEN_GEYSER_STATION "Nitrogen Geyser Station"; HZ event "Geyser Season" |
| Angel Falls / Mount Roraima | same Guiana-highlands tepuis as FEATURE_PLATY_AUYANTEPUI "Auyántepui" (Angel Falls drops from Auyán-tepui - real-world overlap, not a name clash) |
| Devils Tower | confusable with FEATURE_PLATY_DEVILS_TABLE "Devil's Table" |
| Table Mountain | "Table": FEATURE_PLATY_DEVILS_TABLE; BUILDING_PERIODIC_TABLE_OF_ELEMENTS |
| Mount Olympus vs Olympus Mons | collide with EACH OTHER (both candidates); nothing existing |
| Crater Lake, Tycho / Shackleton / Wunda Crater | FEATURE_CRATER "Crater", FEATURE_CRATER_SMALL/_MEDIUM/_LARGE (on the Moon), FEATURE_PLATY_BARRINGER_CRATER, _NGORONGORO_CRATER, BUILDING_HZ_RODEN_CRATER, BUILDING_HZ_POLAR_ICE_MINE "Polar Crater Ice Mine", BUILDING_HZ_PHAROS_CRATER_BEACON, BUILDING_HZ_OBERON_CRATER_DEPOT, BUILDING_FB7_LUNAR_CRATER_MEGAFOUNDRY "Crater Wall Megafoundry"; Tycho = GP "Tycho Brahe"; Shackleton named in a Cislunar Refueling Station pedia |
| Hadley Rille | TERRAIN_LUNAR_RILLE "Lunar Rille" (its pedia mentions Hadley) |
| **Great Red Spot** | BUILDING_FB5_GREAT_RED_SPOT_OBSERVATORY "Great Red Spot Observatory" (FutureBuildings, Weather Control) |
| **Kraken Mare** | BUILDING_FB5_KRAKEN_MARE_PORT "Kraken Mare Port"; Ligeia Mare / Sotra Patera named in FB5 Titan pedias; HZ race "The Seas of Titan" |
| Loki Patera | BUILDING_LOKI_SANCTUARY "Loki Sanctuary", UNIT_LOKI "Loki Fist" (Norse god - same word) |
| Rings of Saturn | FEATURE_PLANETARY_RING "Planetary Ring" (already on the Sol map), BUILDING_SATURN_RING_HOTEL, _SATURN_RING_ICE_MINE, BUILDING_HZ_RING_SHEPHERD_STATION |
| Tiger Stripes of Enceladus | TERRAIN_ENCELADUS "Enceladus", BUILDING_ENCELADUS_RESUPPLY_BASE; HZ event "Plume Samples" |
| Triton's geysers | TERRAIN_TRITON "Triton", BUILDING_HZ_TRITON_PLUME_TERRACES "Triton Plume Terraces", BUILDING_HZ_TRITON_CRYOSTASIS_VAULTS, 5 more Triton buildings, BUILDING_FB5_NITROGEN_GEYSER_STATION |
| Great Comet / Halley's Comet | HZ event EVENTTRIGGER_HZ_GREAT_COMET "Great Comet" (round 2, EE) and _COMET_CAPTURE "Comet Capture"; core EVENTTRIGGER_COMET_FRAGMENT; UNIT_CAPTURED_COMET, BUILDING_HZ_COMET_CISTERN |
| Ceres / Occator | BUILDING_HZ_CERES_MEGASATELLITE "Ceres Megasatellite", BUILDING_TERRAFORMED_CERES, BUILDING_ASTEROID_CERES_TRADING_POST |
| Galileo Regio | BUILDING_GALILEO "Galileo" (Pepper2000) - weak |
| Arrokoth ("Ultima Thule") | HZ race EVENTTRIGGER_HZ_SR_THULE "The Voyage to Thule" - weak |
| Verona Rupes | city key TXT_KEY_CITY_NAME_VERONA - weak |
| Valles Marineris, Olympus Mons, Maxwell Montes, Caloris | nothing (Maxwell = GP names) |
| Galapagos Islands | UNIT_GALAPAGOS_TORTOISE / _PENGUIN (+ subdued), HERITAGE_FOLKLORE_*_GALAPAGOS "Tale, Galapagos ..." |
| Serengeti | UNIT_SERENGETI_RANGER "Serengeti Ranger" |
| Sahara | BUILDING_HZ_SAHARA_FOREST_PROJECT "Sahara Forest Project" |
| Amazon | UNIT_AMAZON_RIDER "Amazon Rider" (mythic Amazons) |
| Lake Natron | BONUS_NATRON "Natron"; HZ event EVENTTRIGGER_HZ_QA_NATRON_BEACH "Natron Beach" |
| Salar de Uyuni | TERRAIN_SALT_FLATS "Salt Flats", BUILDING_SALT_FLAT_QUARRY (generic) |
| Giant's Causeway | BUILDING_CAUSEWAY "Causeway" (generic) |
| Cave of the Crystals, Mammoth Cave, Son Doong, Fingal's Cave | FEATURE_CAVES "Caves", BUILDING_SPELUNKING_CAVES, BUILDING_NEANDERTHAL_CAVES, BUILDING_HZ_SIBUDU_CAVE, 20+ "Cave ..." objects |
| Iguazu Falls | city key "Foz do Iguaçu"; "Falls" = Victoria Falls |
| White Cliffs of Dover | city key "Dover" |
| Mount Erebus, Etna, Vesuvius, Paricutin | volcano Python lists (above); FEATURE_VOLCANO_ACTIVE / _DORMANT |
| Matterhorn, Kailash, Denali, Aconcagua, K2, Elbrus | no clash; style of existing names: "Mount Everest", "Mount Fuji", "Kilimanjaro", "Mt. Sinai" |

No name hit at all: Grand Canyon, Monument Valley, Half Dome / Yosemite, Torres del Paine, Zhangjiajie, Stone Forest
(Shilin), Tsingy de Bemaraha, Cappadocia / Fairy Chimneys, Meteora, Bungle Bungle (Purnululu), Chocolate Hills,
Zhangye Danxia / Rainbow Mountains, Richat Structure / Eye of the Sahara, Sossusvlei / Deadvlei, Lencois Maranhenses,
Dallol / Danakil, Laguna Colorada, White Desert, Plitvice, Jiuzhaigou, Niagara, Guilin / Li River, Ha Long Bay, Great
Blue Hole, Bora Bora, Aldabra, Moeraki Boulders, Twelve Apostles, Old Man of Hoy, Cliffs of Moher, Preikestolen /
Pulpit Rock, Geirangerfjord, Milford Sound, Perito Moreno, Vatnajokull, Antarctic Dry Valleys, Iceberg Alley,
Saltstraumen / Moskstraumen / Maelstrom, Sargasso Sea, Giant Sequoias / General Sherman, Avenue of the Baobabs,
Socotra / Dragon's Blood, Okavango, Pantanal, Sacred Cenote / Ik Kil, Rock of Gibraltar, Lake Titicaca, Conamara
Chaos, Valhalla Basin, Saturn's Hexagon, Planum Boreum, Pele, Great Dark Spot, Vesta / Rheasilvia, Heaven Lake /
Paektu (DESIGN extra). (Several are only mentioned inside pedia texts, which is harmless.)

## d. Landmark-building names

| wanted name | existing object(s) | Type | era / tech | effect (short) |
|---|---|---|---|---|
| **National Park** | **TAKEN** "National Park" | BUILDING_NATIONAL_PARK (core NW) | Industrial / Wildlife Conservation | +3 culture, +1 GP |
| | "State Park" | BUILDING_STATE_PARK | Industrial / Wildlife Conservation | needs Ranger Station |
| | "Yellowstone" (first national park) | BUILDING_HZ_YELLOWSTONE (HZ WW) | Industrial / Wildlife Conservation | +6 culture, +2 happy, +2 health |
| Nature Reserve | none; similar "Nature Preserve", "Forest Preserve", "Marine Preserve", "Wildlife Sanctuary", "Hunting Preserve" | IMPROVEMENT_NATURE_PRESERVE etc. | Atomic Tourism / Industrial Wildlife Conservation / Ancient Monarchy | tile improvements |
| | "Animal Preserve", "Coastal Preserve", "Orbital Biosphere Reserve" | BUILDING_ANIMAL_PRESERVE / _COASTAL_PRESERVE / _ORBITAL_BIOSPHERE_RESERVE (FB) | Nanotech / Industrial / Stellar | - |
| World Heritage Site | none exact; near: "UNESCO Heritage Site" | BUILDING_UNESCO_HERITAGE_SITE (core B) | Atomic / Globalization (obsolete Cultural Evolution) | +1 culture |
| | "Earth Heritage Register", "Orbital Heritage Trust", "Megalithic Heritage Trail", "World Conservation Trust" | BUILDING_HZ_EARTH_HERITAGE_REGISTER (NW), _HZ_ORBITAL_HERITAGE_TRUST (NW), _HZ_LEGACY_MEGALITHS (NW), _HZ_LEGACY_CONSERVATION (NW) | Stellar / Nanotech / Ancient / Atomic | Horizons |
| Sacred Grove | none (BUILDING_GROVE_* are nut/timber groves) | - | - | - |
| Sacred Mountain | none; core quest EVENTTRIGGER_HOLY_MOUNTAIN(_REVEALED/_DONE) "Holy Mountain" | - | - | - |
| Pilgrim Hostel / Pilgrimage Site | none; "Hostel" exists; HZ event "Pilgrim Road" (DESIGN "Pilgrims' Way" is close to it) | BUILDING_HOSTEL; EVENTTRIGGER_HZ_PILGRIM_ROAD | Renaissance / Humanism | +1 health |
| Scenic Overlook / Observation Deck | none; "Lookout Post" | BUILDING_LOOKOUT_POST | Prehistoric / Deception | espionage, defence |
| Visitor Centre | none | - | - | - |
| Ranger Station | **TAKEN** "Ranger Station"; unit "Park Ranger" | BUILDING_RANGER_STATION; UNIT_PARK_RANGER | Industrial / Wildlife Conservation | -1 gold, +1 health |
| Mountain Hut / Alpine Club | none; "Mountain Climbing Site", "Ski Resort" | BUILDING_MOUNTAIN_CLIMBING_SITE; BUILDING_SKI_RESORT | Medieval Mountaineering / Atomic Modern Sports; need PEAK in radius | +1 happy +1 health / +5 gold +5 culture |
| Park Lodge / Eco-Lodge | none; "Pathfinder's Lodge" (HZ), "Sweat Lodge" | BUILDING_HZ_PATHFINDERS_LODGE; BUILDING_SWEAT_LODGE | Ancient / Prehistoric | - |
| Field Station | none; "Distant Cosmology Research Station" (disabled era) | - | - | - |
| Geopark | none; "Geology Lab", "Meteorite Lab", "Volcanology Lab" | BUILDING_GEOLOGY_LAB etc. | Renaissance / Atomic | +5 research |
| Landscape Painters' School / Colony | none | - | - | - |
| Travel Guide Publisher | none; "Guide Michelin" (HZ WW), "Safari Hunters Guide" | BUILDING_HZ_GUIDE_MICHELIN; BUILDING_SAFARI_HUNTERS_GUIDE | Atomic / Gastronomy, Tourism | +6 culture |
| Tourist Board | none; "Tourist Trap", "Tourism (Level 1-10)", "Tourism Megacomplex", "Orbital Tourism Gateway" (FB) | BUILDING_TOURIST_TRAP, BUILDING_TOURISM_LEVEL_n, BUILDING_TOURISM_MEGACOMPLEX, BUILDING_FB9_TOURISM_GATEWAY | Atomic / Tourism; auto levels; Nanotech | gold, culture, happy |
| Cable Car / Scenic Railway | none ("Gondola Canals" only) | BUILDING_GONDOLA_CANALS | - | - |
| Hotels (context) | Hotel, Safari / Outback / Polar / Jungle Treehouse Hotel (need terrain/feature), Lunar / Martian / Venus Hotel, Saturn Ring Hotel | BUILDING_HOTEL, _SAFARI_HOTEL, ... | Renaissance; Atomic Tourism; space | +culture, +happy |
| Planetary Park | none ("Wilderness Cylinder" HZ, "Antarctic World Park" HZ WW) | BUILDING_HZ_WILDERNESS_CYLINDER; BUILDING_HZ_ANTARCTIC_WORLD_PARK | Stellar / Astroecology | culture, happy |
| Rover Trail | none; unit "Lunar Rover"; "Trail Cairn" (HZ), route "Trail" | UNIT_LUNAR_ROVER; BUILDING_HZ_TRAIL_CAIRN; ROUTE_TRAIL | Atomic Lunar Exploration / Prehistoric | - |
| Crater Rim Hotel | none (crater names above) | - | - | - |
| DESIGN draft names "Sacred Landmark", "Pilgrims' Way", "Landscape Painters' Colony", "World Heritage Site", "Planetary Park" | no exact hit; "National Park" is TAKEN | | | |

Related techs: TECH_WILDLIFE_CONSERVATION (Industrial), TECH_TOURISM (Atomic), TECH_SPACE_TOURISM, TECH_LUNAR_TOURISM
(Nanotech), TECH_MOUNTAINEERING (Medieval), TECH_EXTREME_SPORTS; civic CIVIC_ECO_FRIENDLY "Eco-Friendly".

## e. Outbound names

Reachability on the Sol map: the map has map categories EARTH, CISLUNAR, LUNAR, MARTIAN, VENUSIAN, JOVIAN, TITANIC,
SOLAR_SYSTEM, AQUATIC, PLASMA (PLASMA only on TERRAIN_SUN, which is impassable). Everything restricted to INTERSTELLAR,
GALACTIC, MILKY_WAY, UNIVERSAL, DISTANT, HYPERSPACE or PLASMA is unreachable even when its tech is enabled
(88 "Interstellar / Transtellar ..." buildings have an ENABLED tech but such a map category, e.g. Interstellar Dyson
Sphere, Interstellar Matrioshka Brain, Interstellar Shkadov Thruster; only BUILDING_INTERSTELLAR_PROBE (Earth) and
BUILDING_KUIPER_BELT_INTERSTELLAR_SUPPLY_BASE (Solar System) of that family are buildable). Disabled techs: all 51 Cosmic, 52 Transcendent, TECH_FUTURE_TECH, TECH_DUMMY and 15 Stellar
FTL techs: TECH_INTERSTELLAR_TRAVEL, _INTERSTELLAR_COMMUNICATION, _INTERSTELLAR_COLONIZATION, _XENODIPLOMACY,
_INTERSTELLAR_TRADE, _FORGE_WORLDS, _ADVANCED_SEEDSHIPS, _ASTROIMPERIALISM, _TRANSTANGIBLE_NEUTRINO_ACCELERATORS,
_WORMHOLE_COMMUNICATIONS, _WORMHOLE_TRAVERSAL, _GALACTIC_FEDERATION, _NEUTRINO_COMMUNICATIONS, _FOLDING_SPACE,
_SPECIES_AMALGAMATION (incl. TECH_QUANTUM_RAMJET in Cosmic).

| theme | existing object "name" (Type, source, tech / era, class, reachable?) |
|---|---|
| Starshot / light sail | "Breakthrough Starshot" (BUILDING_BREAKTHROUGH_STARSHOT, core WW, Weaponized Lasers / Information, Earth, +40 research) YES; HZ "The Great Lightsail Regatta" (WW), "Lightsail Film Works", "Lightsail Courier Port", bonus "Lightsail Film" (Photonic Satellites / Asteroid Extraction, Transhuman) YES; "Solar Sail Worker" unit (P2K); "Magsail Tug Flotilla" (FB); "Starwisp" none |
| Daedalus / Icarus | "Project Icarus" (BUILDING_PROJECT_ICARUS, P2K WW, no tech, INTERSTELLAR) NO; "Daedalus" = UNIT_DAEDALUS (Cultures hero, Writing) - mythic inventor |
| Bussard / ramscoop | "Transtellar Bussard Ramjet Port" (P2K, Interstellar Trade - disabled) NO; tech "Quantum Ramjet" disabled |
| Generation ship / worldship / ark / seed ship | "Worldship" (UNIT_WORLDSHIP, P2K, Interstellar Travel - disabled) NO; "Genetic / Alcubierre / Quantum Seedship", "Hyperseedship" (UNIT_WORLDSHIP2-4, UNIT_HYPERSHIP) all disabled NO; "Worldship Defender" (P2K, GALACTIC) NO; "Project Persephone" (BUILDING_PROJECT_PERSEPHONE, P2K WW, INTERSTELLAR) NO; "Kuiper Belt Enzmann Starship" (P2K B, Cosmic Perspective, Kuiper belt city) YES; HZ units "Habitat Seedship" (Orbital Megastructures), "Emigrant Liner" (Planetary Trade), "Colony Ark" (Colony Arcology), "Exodus Fleet" (Fusion Spacecraft), "Swarm Seeder" (Astroengineering) - all in-Sol, YES; "Exodus" (BUILDING_EXODUS, P2K WW, Cosmic Perspective, Earth) YES; core spaceship projects PROJECT_SS_* incl. "SS Stasis Chamber"; "Sleeper" only = UNIT_SLEEPER "Sleeper Cell"; "Embryo ship" none |
| Von Neumann / probes | "Von Neumann Probe" (unit, Folding Space - disabled) NO; "Bracewell Probe" (unit, GALACTIC) NO; "Bracewell Probes" (BUILDING_BRACEWELL_PROBES, P2K WW, ACNP Propulsion, Solar System) YES; "Interstellar Probe" BUILDING_INTERSTELLAR_PROBE (P2K WW, Astrogation Constellation / Transhuman, Earth, needs Starport) YES and UNIT_INTERSTELLAR_PROBE (disabled) NO; "Interplanetary Probe" UNIT_PLANET_PROBE YES; "Solar Core Probe", "Sedna Probe", "Europa / Titan Probe", "Uranus / Neptune Atmospheric Probe", "Jovian Core Probe", "Venus Surface Probe", "Wilkinson Microwave Anisotropy Probe" (P2K) YES; "Pathfinder Probe Foundry" (FB) YES |
| Voyager / Pioneer / New Horizons / Golden Record | "Voyager Program" (BUILDING_VOYAGER_PROGRAM, P2K WW, Planetary Exploration) YES; "New Horizons" (BUILDING_NEW_HORIZONS, P2K WW, Ion Propulsion) YES; "Pioneer" = UNIT_PIONEER (core colonist unit, Steam Power); "The Golden Record" (BUILDING_HZ_GOLDEN_RECORD, HZ event-only, granted by EVENT_HZ_SR_OORT_CLOUD_DONE_1 of the round-5 race "To the Oort Cloud"); tech "Asteroid Belt Probes" |
| Telescopes | "Hubble Space Telescope" (PROJECT, core, Astronautics); "James Webb Space Telescope", "Kepler Space Telescope" (P2K WW, Exoplanet Discovery); "European Extremely Large Telescope" (core WW); "ATLAST Space Telescope" (P2K WW, Jovian Exploration); "Radio Telescope" (core NW); "Arecibo Observatory", "Mount Wilson Observatory" (HZ WW); "Cislunar Telescope", "Deep Space Telescope", "Asteroid Belt Astronomical Telescope" (P2K); "Observatory", "Copernicus' Observatory", "Neutrino Observatory", "Lunar Observatory", FB "Halo Orbit Observatory", "Far Side Quantum Observatory", "Ephemeris Reconciliation Observatory", "Great Red Spot Observatory", HZ "Reconnection Observatory". None named: solar gravitational lens / FOCAL, TESS, LUVOIR, Terrestrial Planet Finder, starshade. Tech "Exoplanet Discovery" (Information) |
| SETI / METI / Arecibo / beacons | "SETI Program" (core WW, Radio Astronomy); "Seti Pir" (core WW - a Zoroastrian shrine in Yazd, unrelated); "Advanced METI" (core NW, Universal Translator); "ET Discovery" (core WW, Amplified Wavelengths); "Deep Space Alien Signal Decoder" (P2K); "The Heliopause Beacon" (FB10 WW, Planet Scanning) YES; "Interstellar Cepheid Beacon" (MILKY_WAY) NO; "Interstellar Neutrino / Wormhole / Dark Light Beacon", "Rogue Planet Beacon" disabled NO; HZ "Pharos Crater Beacon"; "Arecibo message" / "Wow signal" none |
| Encyclopedia Galactica | "Encyclopedia Galactica" (BUILDING_ENCYCLOPEDIA_GALACTICA, core WW, Data Archival / Stellar, Earth) YES |
| Named stars | "Proxima Centauri b Colony" (P2K WW, disabled tech, PLASMA) NO; "Kepler 186f Colony", "Kepler 22b Colony" (P2K WW, Antimatter Rockets, MILKY_WAY) NO; Tau Ceti, Barnard's Star, Epsilon Eridani, TRAPPIST-1, Sirius: none; terrains RED_DWARF, SUN_LIKE_STAR, ORION_ARM ... exist but are not on the Sol map |
| Oort cloud | feature "Oort Cloud" (P2K, on the Sol map); "Oort Cloud Base / Deuterium Mine / Solar Array" (Galactic Lifestyle), "Oort Cloud Hills Colony" (Nuclear Pulse Propulsion), "Oort Cloud Comet Disassembly" YES; "Mission Reward (Oort Cloud)" unit; HZ race "To the Oort Cloud"; relay names: "Sunward Relay Mast", "Light-Lag Broadcast Relay", "Deep Survey Relay Cluster", "Power Beaming Relay" (FB), "Swarm Computation Relay" (P2K), "Titan Relay Rectenna" (HZ) |
| Antimatter | bonus "Antimatter" (Antimatter Production); "Antimatter Harvester", "Antimatter Initiated Fusion Plant" (core); "Antimatter Importer", "Cislunar Antimatter Harvester", "Jovian Antimatter Harvester", "Deep Space Antimatter Research Center", "Mercury Antimatter Factory" (P2K); FB "Antimatter Arsenal", "Antimatter Containment Depot", "Antimatter Ordnance Magazine", "Antimatter Bunkerage Depot", "Antimatter Handling Depot"; techs Antimatter Production / Rockets / Weaponized Antimatter (Stellar) - all YES |
| Shkadov / stellar engine | tech "Stellar Engine" (Stellar) YES; "Interstellar Shkadov Thruster" (MILKY_WAY) NO; "Intergalactic Shkadov Thruster" disabled NO |
| Dyson / Kardashev / star lifting | "Solar Dyson Sphere" (WW), "Dyson Swarm Coordinator" (WW victory carrier), "Swarm Collector Station", "Swarm Computation Relay", "Cislunar Dyson-Harrop Satellite", improvement "Dyson Sphere" (P2K); HZ "The Dyson Tree Grove", "Swarm Academy", "Swarm Bourse", "Swarm Fabrication Commons", improvement "Statite Mirror Swarm"; victory VICTORY_DYSON_SWARM "Dyson Swarm"; civic CIVIC_PANDIMENSIONAL "Swarm Economics"; techs "Star Lifting", "Kardashev Ascension" - all YES |

Non-disabled techs of the last three playable eras (Stellar = C2C_ERA_GALACTIC; full list of all eras in
`tech_eras_r6.tsv`). Enabled per era: Nanotech 85, Transhuman 76, Stellar 51. Era gateways (DESIGN_R6.md):
TECH_NANOTECH_LIFESTYLE, TECH_TRANSHUMAN_LIFESTYLE, TECH_GALACTIC_LIFESTYLE.

| era | Type | name | x | iCost | outbound-relevant content today |
|---|---|---|---|---|---|
| Nanotech | TECH_NANOTECH_LIFESTYLE | Nanotech Lifestyle | 99 | 35,299 | Nanotech era gateway |
| Nanotech | TECH_NANO_ARCHITECTURE | Nano-Architecture | 100 | 36,429 |  |
| Nanotech | TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS | Advanced Environmental Systems | 100 | 36,429 |  |
| Nanotech | TECH_BIOMETRIC_WARFARE | Biometric Warfare | 100 | 36,429 |  |
| Nanotech | TECH_THOUGHT_SCANNING | Thought Scanning | 100 | 36,429 |  |
| Nanotech | TECH_LIQUID_METALS | Liquid Metals | 100 | 36,429 |  |
| Nanotech | TECH_FUSION | Fusion | 100 | 36,429 |  |
| Nanotech | TECH_INVISIBILITY | Invisibility | 100 | 36,429 |  |
| Nanotech | TECH_PROTOTYPED_PATHOGENS | Prototyped Pathogens | 100 | 36,429 |  |
| Nanotech | TECH_UBIQUITOUS_COMPUTING | Ubiquitous Computing | 100 | 36,429 |  |
| Nanotech | TECH_AUTOMATED_TRAFFIC | Automated Traffic | 100 | 36,429 |  |
| Nanotech | TECH_LUNAR_COLONIZATION | Lunar Colonization | 101 | 37,614 |  |
| Nanotech | TECH_MASS_SURVEILLANCE | Mass Surveillance | 101 | 37,614 |  |
| Nanotech | TECH_NANOGENERATORS | Nanogenerators | 101 | 37,614 |  |
| Nanotech | TECH_ELECTRIC_ARC_WEAPONRY | Electric Arc Weaponry | 101 | 37,614 |  |
| Nanotech | TECH_MASS_DRIVER | Mass Driver | 101 | 37,614 |  |
| Nanotech | TECH_HYPERSONIC_FLIGHT | Hypersonic Flight | 101 | 37,614 |  |
| Nanotech | TECH_MESH_NETWORKS | Mesh Networks | 101 | 37,614 |  |
| Nanotech | TECH_GENE_ENHANCEMENT | Gene Enhancement | 101 | 37,614 |  |
| Nanotech | TECH_LUNAR_MANUFACTURING | Lunar Manufacturing | 102 | 38,858 |  |
| Nanotech | TECH_MEGACORPORATIONS | Megacorporations | 102 | 38,858 |  |
| Nanotech | TECH_PLANETARY_COLONIZATION | Planetary Colonization | 102 | 38,858 |  |
| Nanotech | TECH_HOLOGRAPHICS | Holographics | 102 | 38,858 |  |
| Nanotech | TECH_AUGMENTED_CONSUMABLES | Augmented Consumables | 102 | 38,858 |  |
| Nanotech | TECH_NANOPUNK | Nanopunk | 102 | 38,858 |  |
| Nanotech | TECH_ACOUSTIC_WEAPONRY | Acoustic Weaponry | 102 | 38,858 |  |
| Nanotech | TECH_AUTOMATED_ROBOTICS | Automated Robotics | 102 | 38,858 |  |
| Nanotech | TECH_MAINSTREAM_CLONING | Mainstream Cloning | 102 | 38,858 |  |
| Nanotech | TECH_GENE_JURISPRUDENCE | Gene Jurisprudence | 102 | 38,858 |  |
| Nanotech | TECH_LUNAR_TOURISM | Lunar Tourism | 103 | 40,165 |  |
| Nanotech | TECH_PLANETARY_EXTRACTION | Planetary Extraction | 103 | 40,165 |  |
| Nanotech | TECH_MEDIA_HIVEMIND | Media Hivemind | 103 | 40,165 |  |
| Nanotech | TECH_ACOUSTOPHORESIS | Acoustophoresis | 103 | 40,165 |  |
| Nanotech | TECH_PLASTIC_ELECTRONICS | Plastic Electronics | 103 | 40,165 |  |
| Nanotech | TECH_BIOPUNK | Biopunk | 103 | 40,165 |  |
| Nanotech | TECH_INTERNAL_SHOCKWAVE_ENGINE | Internal Shockwave Engine | 103 | 40,165 |  |
| Nanotech | TECH_ONTOLOGICAL_ENGINEERING | Ontological Engineering | 103 | 40,165 |  |
| Nanotech | TECH_SYNTHETIC_SENTIENCE | Synthetic Sentience | 103 | 40,165 |  |
| Nanotech | TECH_MAGNETIC_SAILS | Magnetic Sails | 104 | 41,539 | Sedna Probe (WW, P2K) |
| Nanotech | TECH_PLANETARY_MANUFACTURING | Planetary Manufacturing | 104 | 41,539 |  |
| Nanotech | TECH_ELECTROMAGNETIC_FIELD_SHIELDING | Electromagnetic Field Shielding | 104 | 41,539 |  |
| Nanotech | TECH_NANOELECTRONICS | Nanoelectronics | 104 | 41,539 |  |
| Nanotech | TECH_AUTOMATED_URBANIZATION | Automated Urbanization | 104 | 41,539 |  |
| Nanotech | TECH_BIOMIMETICS | Biomimetics | 104 | 41,539 |  |
| Nanotech | TECH_NOVUS_CHEMISTRY | Novus Chemistry | 104 | 41,539 |  |
| Nanotech | TECH_RAPID_RECUPERATION | Rapid Recuperation | 104 | 41,539 |  |
| Nanotech | TECH_WIRELESS_ELECTRICITY | Wireless Electricity | 105 | 42,984 |  |
| Nanotech | TECH_NANOROBOTICS | Nanorobotics | 105 | 42,984 |  |
| Nanotech | TECH_WARMACHINES | Warmachines | 105 | 42,984 |  |
| Nanotech | TECH_ADVANCED_COMPUTERS | Advanced Computers | 105 | 42,984 |  |
| Nanotech | TECH_VERTICAL_FARMING | Vertical Farming | 105 | 42,984 |  |
| Nanotech | TECH_ANTI_AGING_MEDICINE | Anti-Aging Medicine | 105 | 42,984 |  |
| Nanotech | TECH_BIONICS | Bionics | 105 | 42,984 |  |
| Nanotech | TECH_PHOTON_THERMODYNAMICS | Photon Thermodynamics | 106 | 44,505 |  |
| Nanotech | TECH_SUPERSONIC_RAILS | Supersonic Rails | 106 | 44,505 |  |
| Nanotech | TECH_ACCELERATED_GERMINATION | Accelerated Germination | 106 | 44,505 |  |
| Nanotech | TECH_INTERACTIVE_GLASS | Interactive Glass | 106 | 44,505 |  |
| Nanotech | TECH_AMPLIFIED_WAVELENGTHS | Amplified Wavelengths | 106 | 44,505 | ET Discovery (WW, core); Cislunar Big Bang Observatory |
| Nanotech | TECH_DROIDS | Droids | 106 | 44,505 |  |
| Nanotech | TECH_SUPERSTRONG_ALLOYS | Superstrong Alloys | 106 | 44,505 |  |
| Nanotech | TECH_SMART_DRUGS | Smart Drugs | 106 | 44,505 |  |
| Nanotech | TECH_EXOCORTEX_NETWORKS | Exocortex Networks | 106 | 44,505 |  |
| Nanotech | TECH_SKYROADS | Skyroads | 107 | 46,107 |  |
| Nanotech | TECH_ENVIRONMENTAL_ECONOMICS | Environmental Economics | 107 | 46,107 |  |
| Nanotech | TECH_QUANTUM_COMPUTING | Quantum Computing | 107 | 46,107 |  |
| Nanotech | TECH_ANDROIDS | Androids | 107 | 46,107 |  |
| Nanotech | TECH_ION_BEAMS | Ion Beams | 107 | 46,107 |  |
| Nanotech | TECH_REGENERATIVE_MEDICINE | Regenerative Medicine | 107 | 46,107 |  |
| Nanotech | TECH_ORBITAL_FLIGHT | Orbital Flight | 108 | 47,795 |  |
| Nanotech | TECH_LEVITATION | Levitation | 108 | 47,795 |  |
| Nanotech | TECH_BATTLEFIELD_SPORTS | Battlefield Sports | 108 | 47,795 |  |
| Nanotech | TECH_UNIVERSAL_TRANSLATOR | Universal Translator | 108 | 47,795 | Advanced METI (NW, core) |
| Nanotech | TECH_PLANETARY_ECONOMICS | Planetary Economics | 108 | 47,795 |  |
| Nanotech | TECH_ELECTROMAGNETIC_VOLTAGE | Electromagnetic Voltage | 108 | 47,795 |  |
| Nanotech | TECH_DNA_COMPUTING | DNA Computing | 108 | 47,795 |  |
| Nanotech | TECH_CYBERIMMUNOLOGY | Cyberimmunology | 108 | 47,795 |  |
| Nanotech | TECH_CLOAKING | Cloaking | 109 | 49,574 |  |
| Nanotech | TECH_CYBERSOCIAL_INTEGRATION | Cybersocial Integration | 109 | 49,574 |  |
| Nanotech | TECH_PERSONAL_ROBOTS | Personal Robots | 109 | 49,574 |  |
| Nanotech | TECH_LUNAR_TRADE | Lunar Trade | 109 | 49,574 |  |
| Nanotech | TECH_SUPERCHARGED_CRYSTALLOGRAPHY | Supercharged Crystallography | 109 | 49,574 |  |
| Nanotech | TECH_DESIGNER_MICROBIOLOGY | Designer Microbiology | 109 | 49,574 |  |
| Nanotech | TECH_HYPOTHETICAL_BIOCHEMISTRY | Hypothetical Biochemistry | 109 | 49,574 |  |
| Nanotech | TECH_DYSTOPIA_PATHOGENS | Dystopia Pathogens | 109 | 49,574 |  |
| Nanotech | TECH_CYBERNETICS | Cybernetics | 109 | 49,574 |  |
| Transhuman | TECH_TRANSHUMAN_LIFESTYLE | Transhuman Lifestyle | 110 | 61,449 | Transhuman era gateway |
| Transhuman | TECH_DEEP_SPACE_COLONIES | Deep Space Colonies | 111 | 63,426 | Deep Space Telescope |
| Transhuman | TECH_ARTIFICIAL_PHOTOSYNTHESIS | Artificial Photosynthesis | 111 | 63,426 |  |
| Transhuman | TECH_UNIFICATION_PHYSICS | Unification Physics | 111 | 63,426 |  |
| Transhuman | TECH_BINARY_LEGISLATION | Binary Legislation | 111 | 63,426 |  |
| Transhuman | TECH_SYNTHETIC_SYNESTHESIA | Synthetic Synesthesia | 111 | 63,426 |  |
| Transhuman | TECH_NEURON_ENGINEERING | Neuron Engineering | 111 | 63,426 |  |
| Transhuman | TECH_PLANETARY_TRADE | Planetary Trade | 111 | 63,426 | HZ Emigrant Liner (unit) |
| Transhuman | TECH_SPECIES_UPLIFTING | Species Uplifting | 111 | 63,426 |  |
| Transhuman | TECH_KUIPER_BELT_EXPLORATION | Kuiper Belt Exploration | 112 | 65,511 |  |
| Transhuman | TECH_HYPERMAGNETICS | Hypermagnetics | 112 | 65,511 |  |
| Transhuman | TECH_SIMULATED_REALITY | Simulated Reality | 112 | 65,511 |  |
| Transhuman | TECH_FROST_BEAMS | Frost Beams | 112 | 65,511 |  |
| Transhuman | TECH_BINARY_SUBCONSCIOUSNESS | Binary Subconsciousness | 112 | 65,511 |  |
| Transhuman | TECH_UTOPIA_DESTINY | Utopia Destiny | 112 | 65,511 |  |
| Transhuman | TECH_NOVO_PALEONTOLOGY | Novo Paleontology | 112 | 65,511 |  |
| Transhuman | TECH_HOMO_SUPERIOR | Homo Superior | 112 | 65,511 |  |
| Transhuman | TECH_QUADRUPLE_HELIX | Quadruple Helix | 112 | 65,511 |  |
| Transhuman | TECH_WEIGHTLESS_FLIGHT | Weightless Flight | 113 | 67,710 |  |
| Transhuman | TECH_MEGASTRUCTURE_ENGINEERING | Megastructure Engineering | 113 | 67,710 |  |
| Transhuman | TECH_SYNERGETICS | Synergetics | 113 | 67,710 |  |
| Transhuman | TECH_CYBERPUNK | Cyberpunk | 113 | 67,710 |  |
| Transhuman | TECH_SMART_DUST | Smart Dust | 113 | 67,710 |  |
| Transhuman | TECH_SOCIAL_CALCULUS | Social Calculus | 113 | 67,710 |  |
| Transhuman | TECH_CRYSTALPUNK | Crystalpunk | 113 | 67,710 |  |
| Transhuman | TECH_ARTIFICIAL_EVOLUTION | Artificial Evolution | 113 | 67,710 |  |
| Transhuman | TECH_CRYONICS | Cryonics | 113 | 67,710 |  |
| Transhuman | TECH_BINARY_SEMIOTICS | Binary Semiotics | 113 | 67,710 |  |
| Transhuman | TECH_ASTROGATION_CONSTELLATION | Astrogation Constellation | 114 | 70,029 | Interstellar Probe (WW, P2K, Earth, needs Starport) |
| Transhuman | TECH_ANTI_GRAVITY_FIELDS | Anti-Gravity Fields | 114 | 70,029 |  |
| Transhuman | TECH_MIND_UPLOADING | Mind Uploading | 114 | 70,029 |  |
| Transhuman | TECH_OPTRONICS | Optronics | 114 | 70,029 |  |
| Transhuman | TECH_EVOLVED_CONSTRUCTION | Evolved Construction | 114 | 70,029 |  |
| Transhuman | TECH_BOTANICAL_ALCHEMY | Botanical Alchemy | 114 | 70,029 |  |
| Transhuman | TECH_NUTRACEUTICAL_ANIMALS | Nutraceutical Animals | 114 | 70,029 |  |
| Transhuman | TECH_WHOLE_BRAIN_EMULATION | Whole Brain Emulation | 114 | 70,029 |  |
| Transhuman | TECH_ORBITAL_MEGASTRUCTURES | Orbital Megastructures | 115 | 72,474 | HZ Habitat Seedship (unit) |
| Transhuman | TECH_SHIELDING | Shielding | 115 | 72,474 |  |
| Transhuman | TECH_TECHNOLOGICAL_SINGULARITY | Technological Singularity | 115 | 72,474 |  |
| Transhuman | TECH_ORGANIC_CITIES | Organic Cities | 115 | 72,474 |  |
| Transhuman | TECH_ABYSS_COLONIZATION | Abyss Colonization | 115 | 72,474 |  |
| Transhuman | TECH_NANOMINING | Nanomining | 115 | 72,474 |  |
| Transhuman | TECH_ARTIFICIAL_LIFE | Artificial Life | 115 | 72,474 |  |
| Transhuman | TECH_COMPREHENSIVE_CYBERNETICS | Comprehensive Cybernetics | 115 | 72,474 |  |
| Transhuman | TECH_FRICTIONLESS_FLIGHT | Frictionless Flight | 116 | 75,052 |  |
| Transhuman | TECH_ANIMAMATERIALS | Animamaterials | 116 | 75,052 |  |
| Transhuman | TECH_TRANSHUMANISM | Transhumanism | 116 | 75,052 |  |
| Transhuman | TECH_KNOWLEDGE_MERCANTILISM | Knowledge Mercantilism | 116 | 75,052 |  |
| Transhuman | TECH_APOCALYPTIC_PATHOGENS | Apocalyptic Pathogens | 116 | 75,052 |  |
| Transhuman | TECH_GAIA_ECOLOGY | Gaia Ecology | 116 | 75,052 |  |
| Transhuman | TECH_ARTIFICIAL_NUCLEOSYNTHESIS | Artificial Nucleosynthesis | 116 | 75,052 |  |
| Transhuman | TECH_SPECULATIVE_PHYSIOLOGY | Speculative Physiology | 116 | 75,052 |  |
| Transhuman | TECH_MYTHOLOGICAL_BESTIARY | Mythological Bestiary | 116 | 75,052 |  |
| Transhuman | TECH_SAPIENTROIDS | Sapientroids | 116 | 75,052 |  |
| Transhuman | TECH_ADVANCED_SHIELDING | Advanced Shielding | 117 | 77,770 |  |
| Transhuman | TECH_ADVANCED_WARMACHINES | Advanced Warmachines | 117 | 77,770 |  |
| Transhuman | TECH_PHOTONIC_SATELLITES | Photonic Satellites | 117 | 77,770 | HZ Great Lightsail Regatta (WW); Asteroid Belt Astronomical Telescope (WW) |
| Transhuman | TECH_TERRA_COMPUTER | Terra Computer | 117 | 77,770 |  |
| Transhuman | TECH_BINARY_PSYCHOKINESIS | Binary Psychokinesis | 117 | 77,770 |  |
| Transhuman | TECH_HUMAN_TRANSMUTATION | Human Transmutation | 117 | 77,770 |  |
| Transhuman | TECH_NANOMORPHICS | Nanomorphics | 118 | 80,635 |  |
| Transhuman | TECH_THERMAL_NEGATION | Thermal Negation | 118 | 80,635 |  |
| Transhuman | TECH_ASTEROID_EXTRACTION | Asteroid Extraction | 119 | 83,654 |  |
| Transhuman | TECH_PLANETARY_DEFENSES | Planetary Defenses | 119 | 83,654 |  |
| Transhuman | TECH_NANOSHIELDING | Nanoshielding | 119 | 83,654 |  |
| Transhuman | TECH_SENTIENT_EARTH | Sentient Earth | 119 | 83,654 |  |
| Transhuman | TECH_WEATHER_CONTROL | Weather Control | 119 | 83,654 |  |
| Transhuman | TECH_SUBTERRANEAN_EXPLORATION | Subterranean Exploration | 119 | 83,654 |  |
| Transhuman | TECH_NANO_DISASSEMBLY | Nano-Disassembly | 120 | 86,834 |  |
| Transhuman | TECH_MOLECULAR_SCANNING | Molecular Scanning | 120 | 86,834 |  |
| Transhuman | TECH_SOLAR_ORDNANCE | Solar Ordnance | 121 | 90,183 |  |
| Transhuman | TECH_LUNAR_MEGASTRUCTURES | Lunar Megastructures | 121 | 90,183 |  |
| Transhuman | TECH_NUCLEAR_PULSE_PROPULSION | Nuclear Pulse Propulsion | 122 | 93,709 | Oort Cloud Hills Colony |
| Transhuman | TECH_PLANETARY_MEGASTRUCTURES | Planetary Megastructures | 122 | 93,709 |  |
| Transhuman | TECH_NANOTROIDS | Nanotroids | 122 | 93,709 |  |
| Transhuman | TECH_EXTRATERRESTRIAL_AGRICULTURE | Extraterrestrial Agriculture | 122 | 93,709 |  |
| Stellar | TECH_GALACTIC_LIFESTYLE | Galactic Lifestyle | 123 | 122,420 | Stellar era gateway; Oort Cloud Base |
| Stellar | TECH_ANTIMATTER_PRODUCTION | Antimatter Production | 124 | 126,324 | Antimatter (bonus) + harvesters / depots |
| Stellar | TECH_COLONY_ARCOLOGY | Colony Arcology | 124 | 126,324 | HZ Colony Ark (unit) |
| Stellar | TECH_PARATERRAFORMING | Paraterraforming | 124 | 126,324 |  |
| Stellar | TECH_ASTROECOLOGY | Astroecology | 124 | 126,324 |  |
| Stellar | TECH_GEOSCULPTING | Geosculpting | 124 | 126,324 |  |
| Stellar | TECH_LAUNCH_ARCOLOGY | Launch Arcology | 125 | 130,429 |  |
| Stellar | TECH_SPACEPUNK | Spacepunk | 125 | 130,429 |  |
| Stellar | TECH_PLANETARY_TERRAFORMING | Planetary Terraforming | 125 | 130,429 |  |
| Stellar | TECH_ATOMIC_SCALE_ENGINEERING | Atomic Scale Engineering | 126 | 134,744 |  |
| Stellar | TECH_FUSION_SPACECRAFT | Fusion Spacecraft | 126 | 134,744 | HZ Exodus Fleet (unit) |
| Stellar | TECH_CLOSED_ECONOMIES | Closed Economies | 126 | 134,744 |  |
| Stellar | TECH_COLONY_GOVERNANCE | Colony Governance | 127 | 139,278 |  |
| Stellar | TECH_CULTURAL_EVOLUTION | Cultural Evolution | 127 | 139,278 |  |
| Stellar | TECH_LUNAR_TERRAFORMING | Lunar Terraforming | 127 | 139,278 |  |
| Stellar | TECH_PRECISION_SOCIAL_ENGINEERING | Precision Social Engineering | 127 | 139,278 | Deep Space Alien Signal Decoder |
| Stellar | TECH_NANOMORPHIC_TROIDS | Nanomorphic Troids | 128 | 144,040 |  |
| Stellar | TECH_ATOMIZATION_FIELD | Atomization Field | 128 | 144,040 |  |
| Stellar | TECH_COSMIC_PERSPECTIVE | Cosmic Perspective | 128 | 144,040 | Exodus (WW, P2K, Earth); Kuiper Belt Enzmann Starship |
| Stellar | TECH_MOLECULAR_ASSEMBLY | Molecular Assembly | 129 | 149,039 |  |
| Stellar | TECH_TELEPORTATION | Teleportation | 129 | 149,039 |  |
| Stellar | TECH_WEAPONIZED_DISINTEGRATION | Weaponized Disintegration | 129 | 149,039 |  |
| Stellar | TECH_DATA_ARCHIVAL | Data Archival | 129 | 149,039 | Encyclopedia Galactica (WW, core) |
| Stellar | TECH_PLANET_CRACKING | Planet Cracking | 130 | 154,284 |  |
| Stellar | TECH_PLANET_SCOUTING | Planet Scouting | 130 | 154,284 | Pathfinder Probe Foundry (FB) |
| Stellar | TECH_ADAPTIVE_RADIATION | Adaptive Radiation | 130 | 154,284 |  |
| Stellar | TECH_GERONTOCRACY | Gerontocracy | 131 | 159,944 |  |
| Stellar | TECH_ADAPTIVE_ARCHITECTURE | Adaptive Architecture | 131 | 159,944 |  |
| Stellar | TECH_ACNP_PROPULSION | ACNP Propulsion | 131 | 159,944 | Bracewell Probes (WW, P2K); Mercury Antimatter Factory |
| Stellar | TECH_GRAVITY_CONTROL | Gravity Control | 131 | 159,944 |  |
| Stellar | TECH_POSTHUMANISM | Posthumanism | 131 | 159,944 |  |
| Stellar | TECH_STAR_LIFTING | Star Lifting | 132 | 166,029 | food rung; Swarm Economics civic |
| Stellar | TECH_ANTIMATTER_ROCKETS | Antimatter Rockets | 132 | 166,029 | Antimatter depots (FB); Kepler 186f / 22b Colony (MILKY_WAY = unreachable) |
| Stellar | TECH_PLANET_SCANNING | Planet Scanning | 132 | 166,029 | The Heliopause Beacon (WW, FB10) |
| Stellar | TECH_ECOSYNTHESIS | Ecosynthesis | 132 | 166,029 |  |
| Stellar | TECH_PLANET_ENGINEERING | Planet Engineering | 132 | 166,029 |  |
| Stellar | TECH_WEAPONIZED_GRAVITY_FIELDS | Weaponized Gravity Fields | 132 | 166,029 |  |
| Stellar | TECH_ASTROANTHROPOLOGY | Astroanthropology | 132 | 166,029 |  |
| Stellar | TECH_WEAPONIZED_ANTIMATTER | Weaponized Antimatter | 133 | 172,549 |  |
| Stellar | TECH_JOVIAN_TERRAFORMING | Jovian Terraforming | 133 | 172,549 |  |
| Stellar | TECH_ARTIFICIAL_PLANETS | Artificial Planets | 133 | 172,549 |  |
| Stellar | TECH_ORBITAL_ENGINEERING | Orbital Engineering | 133 | 172,549 |  |
| Stellar | TECH_SINGULARITY_STABILIZATION | Singularity Stabilization | 133 | 172,549 |  |
| Stellar | TECH_ASTROENGINEERING | Astroengineering | 133 | 172,549 | Solar Dyson Sphere (WW); Swarm Collector Station; HZ Swarm Seeder |
| Stellar | TECH_PICOTECHNOLOGY | Picotechnology | 134 | 179,514 |  |
| Stellar | TECH_ARTIFICIAL_STARS | Artificial Stars | 134 | 179,514 | Solar Core Probe (WW, Sun) |
| Stellar | TECH_MEGASTRONG_ALLOYS | Megastrong Alloys | 134 | 179,514 |  |
| Stellar | TECH_STELLAR_COMPUTING | Stellar Computing | 134 | 179,514 | Swarm Computation Relay |
| Stellar | TECH_STELLAR_ENGINE | Stellar Engine | 135 | 186,934 | tech only on Sol (Interstellar Shkadov Thruster is MILKY_WAY = unreachable) |
| Stellar | TECH_PHASING | Phasing | 135 | 186,934 |  |
| Stellar | TECH_KARDASHEV_ASCENSION | Kardashev Ascension | 137 | 6,000,000 | victory capstone (iCost 6,000,000); Dyson Swarm Coordinator |

## f. Era-choice mechanisms

- No XML or Python event fires on entering an era. The DLL's `CvPlayer::setCurrentEra` (CvPlayer.cpp:12600) runs
  when a team gains a tech of a later era (CvTeam.cpp:5284); for a human, non-network player it only queues the
  `showEraMovie` popup (`Assets\Python\Screens\CvEraMovieScreen.py`: a static picture per era + sound AS2D_NEW_ERA)
  and applies Heritage era commerce and the trait EraAdvanceFreeSpecialist. It reports nothing to Python.
- Python precedent for "new era" detection: `CvEventManager.onTechAcquired` (Assets\Python\CvEventManager.py:2216-2256),
  Nazca Lines: a tech is the first of its era if no other known tech has era >= its era -> random bonus to the
  building. Event triggers can express "in era X" only through tech prerequisites (AndPreReqs / ObsoleteTechs), which
  is the DESIGN_R6 gateway-tech plan; `TriggerTexts/<Era>` only selects era-specific text (8 core triggers use it).
- BUG `Contrib\Civ4lerts.py` lists "Rival has entered a new Era" as an idea only (not implemented).
- No golden-age choice events (no event grants golden-age turns); core golden-age is the normal mechanic only.
- Per-era tech line: every era has a `TECH_<ERA>_LIFESTYLE` gateway and auto-built "Education Knowledge Base (<Era>)"
  buildings (bAutoBuild, PROPERTY_EDUCATION) - not choices.
- Names: no building, civic or event named "Spirit of ..." or "Zeitgeist". "Spirit" hits: BUILDING_SPIRITS_ALLIANCE
  "Spirits Alliance", _SPIRITS_ANSWER, _SPIRITS_LEGACY (Shamanism religious buildings), BUILDING_DISTANT_SPIRIT_WORLD
  (disabled era), UNIT_SPIRIT_WALKER, PROMOTION_GUARDIAN "Guardian spirit". "Age of": only concept CONCEPT_HZ_EPICS_
  OVERVIEW "Epics 1 - The Age of Epics" and event choice texts. DESIGN spirit words that are already object names:
  "Exodus" (BUILDING_EXODUS, UNIT_HZ_EXODUS_FLEET), "Guilds" (civic / tech), "Agora", "Humanism", "Globalization",
  "Ecology", "Chivalry", "Plough" (techs/buildings) - harmless inside "Spirit of ...", but avoid bare names.

## g. What the Horizons pack already contains

Installed module `Assets\Modules\Horizons\` (85 files) + texts `Assets\XML\GameText\Modules\Horizons\` (39 files,
3,128 keys). 372 buildings (171 WW, 30 NW, 171 others), 38 units, 10 projects, 17 bonuses, 4 improvements + 4 builds,
12 leaders, 4 civs (+8 civ merge entries), 225 event triggers / 703 events, 36 guide concepts, 110 hints, 261
great-person names, 25 unit merge entries in `zDepend_Horizons_{PJ,OG,QG,SG,OT}_CIV4UnitInfos.xml` (great-person
name lists; OT = worker builds), 13 legacy sets. Every name is in `names_existing_r6.tsv`
(source `module:Horizons`, column hz_batch; event titles from `catalog\data.json` as kind `eventtrigger-title` /
`saga-title`).

| round | batch | what | counts |
|---|---|---|---|
| 1 | HP HA HC HR HI HT HN | wonders + small buildings by era (Prehistoric, Ancient, Classical-Medieval, Renaissance, Industrial, Atomic, Information-Nanotech) | 19 / 19 / 26 / 17 / 20 / 19 / 18 buildings |
| 1 | HL | legacy-set national wonders | 12 NW |
| 1 | IG | ice-giant (Uranus / Neptune system) buildings | 24 |
| 1 | RS | Sol trade goods | 32 buildings, 14 bonuses |
| 1 | UN | space units (freighters, tug, infantry, corvette, lander) | 8 units |
| 1 | EV | space milestone / hazard events | 35 triggers, 108 events |
| 1 | PD, XX | guide pages Sol 01-12, Horizons 1-7 | 12 + 7 concepts |
| 2 | FW | late Earth wonders ("Works of a Grown-up Planet") | 36 (30 WW, 6 NW) |
| 2 | EE, EL | early / later history events | 28 + 28 triggers (82 + 92 events) |
| 2 | UA | era units | 16 units |
| 2 | PJ | world projects (+ great-person name lists) | 10 projects, 12 unit merges |
| 2 | LD | leaders and civilizations | 12 leaders, 4 civs, 8 merges |
| 2 | XY | guide Horizons 8-11 | 4 concepts |
| 3 | OH OW OP OT | orbital-city hulls/districts, orbital wonders, power-beaming goods, open-space improvements | 29 / 20 / 13 (+3 bonuses) / 2 buildings + 4 improvements |
| 3 | OU | seed ship, liners, ark, fleet, swarm seeder | 5 units |
| 3 | OE | orbital event chains | 18 triggers, 58 events |
| 3 | OG | guide Orbital 1-5 | 5 concepts |
| 4 | QF QC QZ | follies, cabinets of curiosity, event-only memorials | 12 / 12 / 4 buildings |
| 4 | QP | touring troupes (Perform action, Automate Tour) | 9 units |
| 4 | QA QH QZ | happy accidents, hoaxes, famous animals | 16 / 16 / 14 triggers |
| 4 | QG | guide Curiosities 1-4 | 4 concepts |
| 5 | SR | world races (14 + 14 _DONE triggers, trophies) | 14 buildings, 28 triggers, 70 events |
| 5 | SA SB | sagas (3 + 3, start + 6 chapters each, relics, crowns) | 12 + 12 buildings, 21 + 21 triggers |
| 5 | SG | guide Epics 1-4 | 4 concepts |

Earlier round-6-relevant pack content: BUILDING_HZ_YELLOWSTONE (+ event Geyser Season), BUILDING_HZ_ANTARCTIC_WORLD_
PARK, BUILDING_HZ_LEGACY_CONSERVATION, BUILDING_HZ_EARTH_HERITAGE_REGISTER, BUILDING_HZ_ORBITAL_HERITAGE_TRUST,
BUILDING_HZ_CALDERA_COOLING_WELLS (volcanic wonders), BUILDING_HZ_GOLDEN_RECORD, the OU emigrant units, the SR race
"The Summit of the World" (Everest race, tech-only, does not reference FEATURE_PLATY_EVEREST), "To the Oort Cloud",
"The Seas of Titan", saga chapter "Mercator's Atlas" (SB_MAP_C3 - note the round name "Atlas"; guide pages
"Atlas 1-n" are free).
