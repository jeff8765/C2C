# -*- coding: utf-8 -*-
"""Writes content\\r11\\civics\\CIVICS_PLAN_R11.tsv from the rows below and checks them.

    python gen_plan.py            write the TSV + run the checks (techs live / draft must, columns >= 25, ladders, Language ladder)
    python gen_plan.py --names    also run tools\\names_r11.py --exact on every Type=name pair

Effect shorthand (whitelist tags of ENGINE_FACTS_R7_CIVIC (a)):
  Y f/p/c = YieldModifiers   C g/r/c/e = CommerceModifiers   capC = CapitalCommerceModifiers   trY = TradeYieldModifiers
  GR = iPopulationgrowthratepercentage (negative = faster)   H = iCivicHappiness   HE = iExtraHealth   GP = iGreatPeopleRateModifier
  GG = iGreatGeneralRateModifier   dGG = iDomesticGreatGeneralRateModifier   XPB = iExpInBorderModifier   WW = iWarWearinessModifier
  DM / CM / OAM = iDistance / iNumCities / iOtherArea MaintenanceModifier (negative = cheaper)   CORP = iCorporationMaintenanceModifier
  CAPR = iNationalCaptureResistanceModifier   ANG = iCivicPercentAnger (negative = calmer)   LCH = iLargestCityHappiness
  TR = iTradeRoutes   FTR = iForeignTradeRouteModifier   MP = iMilitaryProductionModifier   XP = iFreeExperience   CONS = iMaxConscript
  FMU = iFreeUnitUpkeepMilitaryPopPercent   WS = iWorkerSpeedModifier   IUR = iImprovementUpgradeRateModifier   SRH = iStateReligionHappiness
  NSRH = iNonStateReligionHappiness   SR = bStateReligion 1   SHARE = iAttitudeShareMod
  SEC g/r/c/e = SpecialistExtraCommerces   UCP[COMBAT:n] = UnitCombatProductionModifiers   BP[BUILDING:n] = BuildingProductionModifiers
  BH[BUILDING:n] = BuildingHappinessChanges   SV[SPECIALIST] = SpecialistValids   ATT[CIVIC:n] = CivicAttitudeChanges
  PROP[PROPERTY:n] = PropertyManipulators (constant, per turn per city)   HURRY = Hurrys HURRY_GOLD   NV = CivicAttitudeChanges CIVIC_NONVERBAL -3 (all Language civics)
  (short building / combat names drop the BUILDING_ / UNITCOMBAT_ prefix; authors write the full Type)
"""
import csv, os, re, subprocess, sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
OUT = os.path.join(HZ, r'content\r11\civics\CIVICS_PLAN_R11.tsv')
COLS = ['batch', 'option', 'type', 'name', 'era', 'tech', 'col', 'fallback', 'upkeep', 'anarchy', 'ai_weight', 'effects', 'flavors',
        'neighbours', 'why', 'idea']

F = 'CIVICOPTION_HZ_FAMILY'
C = 'CIVICOPTION_HZ_CITIES'
D = 'CIVICOPTION_HZ_DOCTRINE'

# batch, option, type suffix, name, era, tech, col (live = number, draft = window to ask the architect for), fallback, upkeep, anarchy, aiw,
# effects, flavors, neighbours, why, idea
R = [
# ---------------------------------------------------------------- IA Family (ladder)
('IA', F, 'KIN_BAND', 'Kin Band', 'Prehistoric', 'NONE', '-', '-', '-', 0, 0, '(default: no effect tag at all)', '-', '-',
 'it is what every people starts with', 'the band of relatives who live, hunt and raise children together; kinship by daily life, no written rule'),
('IA', F, 'MATRILINEAL_CLANS', 'Matrilineal Clans', 'Ancient', 'TECH_MATRIARCHY', '29', '-', 'LOW', 1, 0,
 'GR -5; HE +1', 'GROWTH:2', 'sidegrade of Patrilineal Clans',
 'faster growth and healthier towns from the first family rule', 'descent and land through the mother line: the Minangkabau, the Akan, the Haudenosaunee clan mothers; children belong to the mother\'s clan'),
('IA', F, 'PATRILINEAL_CLANS', 'Patrilineal Clans', 'Ancient', 'TECH_PATRIARCHY', '30', '-', 'LOW', 1, 0,
 'GR -5; Y 0/2/0', 'GROWTH:1,PRODUCTION:1', 'sidegrade of Matrilineal Clans',
 'faster growth and a little more work from the household', 'descent and inheritance through the father line: the Chinese zongzu, the Roman gens, the clans of the steppe'),
('IA', F, 'FILIAL_DUTY', 'Filial Duty', 'Classical', 'TECH_CONFUCIANISM', '40', '-', 'LOW', 0, 0,
 'GR -5; HE +1; H +1; GP +5', 'GROWTH:2,CULTURE:1', 'above both clan civics',
 'the first family civic that pays in contentment and talent', 'care of parents and elders as the root virtue: the Xiaojing, the Han recruitment of the "filial and incorrupt" (xiaolian, from 134 BC), Roman pietas, the fifth commandment'),
('IA', F, 'MARRIAGE_BY_CONSENT', 'Marriage by Consent', 'Medieval', 'TECH_THEOLOGY', '46', '-', 'MEDIUM', 0, 0,
 'GR -8; HE +1; H +1; GP +5; C 0/0/2/0', 'GROWTH:2,CULTURE:2', 'above Filial Duty',
 'more growth and some culture on top of everything the older family order gave', 'canon law made the consent of bride and groom the core of marriage (Peter Lombard, Pope Alexander III, 12th century); the Fourth Lateran Council (1215) required banns'),
('IA', F, 'COMPANIONATE_MARRIAGE', 'Companionate Marriage', 'Renaissance', 'TECH_ENLIGHTENMENT', '64', '-', 'MEDIUM', 0, 0,
 'GR -8; HE +1; H +2; GP +10; C 0/0/3/0', 'GROWTH:2,CULTURE:3', 'above Marriage by Consent',
 'happier households and more great people', 'marriage for affection and partnership in the early modern household (the "European marriage pattern": late marriage, own household, Hajnal 1965); Stone, The Family, Sex and Marriage in England (1977)'),
('IA', F, 'PROTECTED_CHILDHOOD', 'Protected Childhood', 'Industrial', 'TECH_HZ_CHILD_PROTECTION', 'draft 74-79', 'TECH_HZ_PEDAGOGY (73)', 'MEDIUM', 0, 0,
 'GR -10; HE +2; H +2; GP +10; C 0/2/3/0; BH[HZ_KINDERGARTEN:1, ORPHANAGE:1]', 'GROWTH:3,SCIENCE:2', 'above Companionate Marriage',
 'children kept alive and in school: growth, health and research', 'the child under law: the New York Society for the Prevention of Cruelty to Children (1875), the British Act of 1889, the first juvenile court (Chicago 1899), the Declaration of Geneva (1924)'),
('IA', F, 'PLANNED_FAMILIES', 'Planned Families', 'Atomic', 'TECH_HZ_FAMILY_PLANNING', 'draft 85-95', 'TECH_COUNTERCULTURE (96)', 'HIGH', 0, 1,
 'GR -10; HE +2; H +2; GP +15; C 2/3/3/0; BH[DAY_CARE_CENTER:1, HZ_KINDERGARTEN:1]', 'GROWTH:3,SCIENCE:2,GOLD:1', 'above Protected Childhood',
 'fewer, healthier, better-schooled children: gold and research join growth', 'the demographic transition by choice: Aletta Jacobs\' clinic (1882), Margaret Sanger (1916), India\'s national programme (1952), the pill (1960), the Tehran Proclamation (1968) on the right to decide the number of children'),
('IA', F, 'BEANPOLE_FAMILIES', 'Beanpole Families', 'Information', 'TECH_HZ_GERONTOLOGY', 'draft 105-116', 'TECH_MOLECULAR_MEDICINE (112)', 'HIGH', 0, 1,
 'GR -12; HE +3; H +3; GP +15; C 2/4/4/0; BH[RETIREMENT_HOME:1, DAY_CARE_CENTER:1]', 'GROWTH:4,SCIENCE:2', 'above Planned Families',
 'four living generations: the old raise the young, the cities grow faster still', 'long lives make families tall and thin - four or five generations alive, few people in each (Bengtson, Rosenthal and Burton, 1990); grandparents as the second line of child care'),
('IA', F, 'HABITAT_NATALISM', 'Habitat Natalism', 'Nanotech', 'TECH_HZ_SPACEBORN_CHILDHOOD', 'draft 130-136', 'TECH_HZ_SPIN_GRAVITY (129)', 'HIGH', 0, 1,
 'GR -15; HE +3; H +3; GP +20; C 2/5/4/0; BH[HZ_SPIN_NURSERY:2, RETIREMENT_HOME:1]', 'GROWTH:5,SCIENCE:2', 'above Beanpole Families',
 'space cities grow their own citizens: the strongest growth line of the category before the Stellar era', 'a habitat that wants to last must raise children in it: the first vertebrates bred in orbit (quail on Mir 1990, medaka on STS-65 1994), mouse embryos grown on the ISS (2021-23); spin-gravity nurseries'),
('IA', F, 'GENERATIONAL_KINSHIP', 'Generational Kinship', 'Stellar', 'TECH_HZ_WORLDSHIP_SOCIETIES', '152', '-', 'HIGH', 0, 2,
 'GR -15; HE +3; H +4; GP +25; C 3/6/5/0; ANG -5; BH[HZ_SPIN_NURSERY:2, RETIREMENT_HOME:1]', 'GROWTH:5,SCIENCE:3,CULTURE:2', 'the top of the ladder',
 'the best family order: calmer megacities (ANG scales with population), growth, talent', 'kin rules for closed habitats and worldships: kin-based colonisation (J. H. Moore, 2003), founder-population sizes for multigenerational voyages (C. Smith, Acta Astronautica 2014; F. Marin, 2018)'),
# ---------------------------------------------------------------- IB Cities (ladder)
('IB', C, 'ORGANIC_GROWTH', 'Organic Growth', 'Prehistoric', 'NONE', '-', '-', '-', 0, 0, '(default: no effect tag at all)', '-', '-',
 'it is what every people starts with', 'houses go up where paths meet; no plan, no office, no rule but custom'),
('IB', C, 'TEMPLE_CITIES', 'Temple Cities', 'Ancient', 'TECH_HZ_CENSUS', '33', '-', 'LOW', 1, 0,
 'Y 1/1/1; C 0/0/2/0; CM -5', 'PRODUCTION:1,CULTURE:1', 'the first rung',
 'every city a little more productive and cheaper to hold', 'the city run from the temple household and its storehouses: Uruk and Eridu; the archaic Uruk tablets (c. 3200 BC) are temple accounts of rations and land'),
('IB', C, 'HIPPODAMIAN_PLAN', 'Hippodamian Plan', 'Classical', 'TECH_CITY_PLANNING', '37', '-', 'LOW', 1, 0,
 'Y 1/2/2; C 0/0/2/0; CM -5; HE +1', 'PRODUCTION:2,GROWTH:1', 'above Temple Cities',
 'the grid: more production and commerce, healthier streets', 'the orthogonal grid with zones for temples, market and houses, named after Hippodamus of Miletus (Aristotle, Politics II.8); Miletus, Piraeus, Priene, Olynthus; the Roman castrum plan'),
('IB', C, 'CHARTERED_TOWNS', 'Chartered Towns', 'Medieval', 'TECH_HZ_PLANNED_TOWNS', 'draft 53-55', 'TECH_CHARTERS (52)', 'MEDIUM', 1, 0,
 'Y 2/2/2; C 2/0/2/0; CM -10', 'GOLD:2,PRODUCTION:1', 'above Hippodamian Plan',
 'new towns founded by charter: gold, yields and lower city upkeep', 'lords and kings founded towns on a plan with a charter of liberties: Freiburg im Breisgau (1120), the bastides of the south of France (Monpazier 1284), Edward I\'s towns; the locators of the east'),
('IB', C, 'GRAND_MANNER', 'Grand Manner', 'Renaissance', 'TECH_DIVINE_RIGHT', '59', '-', 'MEDIUM', 1, 0,
 'Y 2/3/3; C 2/0/3/0; capC 0/0/5/0; CM -10; HE +1', 'CULTURE:3,PRODUCTION:1', 'above Chartered Towns',
 'avenues, squares and vistas: a cultured capital and better cities', 'baroque planning by the crown: Sixtus V\'s straight streets between Rome\'s basilicas (1585-90), Versailles and its town (from 1661), L\'Enfant\'s plan of Washington (1791)'),
('IB', C, 'GRAND_BOULEVARDS', 'Grand Boulevards', 'Industrial', 'TECH_HZ_BOULEVARD_PLANNING', 'draft 76-80', 'TECH_MODERN_SANITATION (75)', 'HIGH', 1, 0,
 'Y 2/4/3; C 2/1/3/0; CM -10; HE +2; H +1', 'PRODUCTION:3,GROWTH:1', 'above Grand Manner',
 'the city rebuilt as a whole with sewers, water and boulevards', 'Haussmann\'s Paris (1853-70) with Belgrand\'s sewers and Alphand\'s parks; Vienna\'s Ringstrasse (1857); Cerda\'s Eixample in Barcelona (1859)'),
('IB', C, 'TOWN_AND_COUNTRY_PLANNING', 'Town and Country Planning', 'Atomic', 'TECH_HZ_NEW_TOWNS', 'draft 91-104', 'TECH_NEW_URBANISM (99)', 'HIGH', 1, 0,
 'Y 3/4/4; C 2/2/3/0; CM -15; DM -5; HE +2; H +1', 'GROWTH:2,PRODUCTION:2', 'above Grand Boulevards',
 'every city planned: green belts, new towns, cheaper provinces', 'the state plans all land use: the UK Town and Country Planning Act 1947, green belts (1938, 1955), the New Towns Act 1946; Tapiola, Vallingby, Milton Keynes (1967)'),
('IB', C, 'COMPACT_CITY', 'Compact City', 'Information', 'TECH_MEGACITIES', '117', '-', 'HIGH', 1, 0,
 'Y 3/5/4; C 3/2/3/0; CM -15; DM -10; HE +2; H +1; LCH +1', 'PRODUCTION:2,GOLD:2,GROWTH:1', 'above Town and Country Planning',
 'dense, mixed and transit-served: the largest cities gain most', 'Dantzig and Saaty, Compact City (1973); the European Commission\'s Green Paper on the Urban Environment (1990); the densification and transit-oriented development of the 1990s-2000s'),
('IB', C, 'ARCOLOGICAL_PLANNING', 'Arcological Planning', 'Nanotech', 'TECH_HZ_ARCOLOGY_THEORY', 'draft 125-136', 'TECH_AUTOMATED_URBANIZATION (128)', 'HIGH', 1, 1,
 'Y 3/6/5; C 3/3/3/0; CM -15; DM -10; HE +3; H +2; LCH +1; BH[ARCOLOGY:2]', 'PRODUCTION:3,GROWTH:2', 'above Compact City; sidegrade of Habitat Zoning (yields, Earth arcologies)',
 'the strongest yield rung for Earth megacities and arcologies', 'Paolo Soleri\'s arcology: architecture plus ecology in one dense structure (Arcology: The City in the Image of Man, 1969; Arcosanti from 1970); later million-person tower proposals'),
('IB', C, 'HABITAT_ZONING', 'Habitat Zoning', 'Nanotech', 'TECH_HZ_SPACE_SETTLEMENT_DESIGN', 'draft 130-136', 'TECH_HZ_SPIN_GRAVITY (129)', 'HIGH', 1, 2,
 'Y 3/5/4; C 3/3/3/0; CM -15; DM -10; OAM -10; HE +2; H +2; LCH +2; SEC 1/0/0/0; ANG -5', 'GROWTH:3,GOLD:2', 'above Compact City; sidegrade of Arcological Planning (specialists, calm: orbital megacities)',
 'for 300-citizen habitats: every specialist pays, a twentieth of the anger goes', 'zoning a town on a curved floor by gravity: the 1975 Ames-Stanford summer study (Space Settlements: A Design Study, NASA SP-413, 1977) with its densities and land-use budget; O\'Neill\'s cylinders (1974); Kalpana One (2007)'),
('IB', C, 'HABITAT_CLUSTERS', 'Habitat Clusters', 'Stellar', 'TECH_COLONY_ARCOLOGY', '151', '-', 'EXTREME', 1, 2,
 'Y 4/8/6; C 4/4/4/0; CM -20; DM -10; OAM -10; HE +3; H +3; LCH +2; SEC 1/1/0/0; ANG -10; BH[ARCOLOGY:2]', 'PRODUCTION:3,GROWTH:3,GOLD:2', 'the top of the ladder',
 'the best city order on Earth and in space: yields, specialists and the calm of the megacity', 'many habitats planned as one city, each specialised, linked by short trips: O\'Neill\'s Island Three pairs and colony clusters (The High Frontier, 1976); the 1975 study\'s "settlement in a system of settlements"'),
# ---------------------------------------------------------------- IC Doctrine (ladder)
('IC', D, 'CUSTOMARY_WAR', 'Customary War', 'Prehistoric', 'NONE', '-', '-', '-', 0, 0, '(default: no effect tag at all)', '-', '-',
 'it is what every people starts with', 'war fought as custom and rite: raids, feud, the display of courage; no theory of war'),
('IC', D, 'HEROIC_WARFARE', 'Heroic Warfare', 'Ancient', 'TECH_BRONZE_WORKING', '30', '-', 'LOW', 1, 0,
 'GG +10; UCP[MELEE:10]', 'MILITARY:3', 'the first rung',
 'champions and their followers: more generals, cheaper warriors', 'battle as the deeds of champions: the Iliad\'s aristeia, David and Goliath, the chariot nobility of Shang and Mycenae'),
('IC', D, 'COMBINED_ARMS', 'Combined Arms', 'Classical', 'TECH_HZ_MILITARY_TREATISES', 'draft 37-39', 'TECH_SIEGE_WARFARE (40)', 'LOW', 1, 0,
 'GG +10; XPB +10; UCP[MELEE:10, ARCHER:10, MOUNTED:10]', 'MILITARY:4', 'above Heroic Warfare',
 'infantry, archers and horse trained to fight together', 'Philip II and Alexander: the phalanx holds, the Companion cavalry strikes, light troops screen (Arrian, Anabasis); war written down as a body of teachable knowledge (Sunzi, Aeneas Tacticus)'),
('IC', D, 'CHIVALRIC_WARFARE', 'Chivalric Warfare', 'Medieval', 'TECH_CHIVALRY', '53', '-', 'MEDIUM', 1, 0,
 'GG +10; dGG +5; XPB +10; CAPR +10; UCP[MELEE:10, ARCHER:10, MOUNTED:15]', 'MILITARY:4,CULTURE:1', 'above Combined Arms',
 'the knightly charge and its code: horse, generals at home, fewer losses to capture', 'the couched lance and the mounted charge (11th century), tournaments, ransom and the laws of war as a code of honour (Geoffroi de Charny, Book of Chivalry, c. 1350)'),
('IC', D, 'DRILL_AND_VOLLEY', 'Drill and Volley', 'Renaissance', 'TECH_HZ_MILITARY_DRILL', 'draft 59-67', 'TECH_MILITARY_TRADITION (68)', 'MEDIUM', 1, 1,
 'GG +15; dGG +5; XPB +15; CAPR +10; WW -5; UCP[GUN:15, MOUNTED:10, SIEGE:10]', 'MILITARY:5', 'above Chivalric Warfare',
 'drilled gunpowder armies: the first big step in generals and training', 'Maurice of Nassau\'s countermarch and drill from Aelian\'s Tactica (1594), Jacob de Gheyn\'s drill book (1607), Gustavus Adolphus\' salvo'),
('IC', D, 'MISSION_COMMAND', 'Mission Command', 'Industrial', 'TECH_HZ_GENERAL_STAFF', 'draft 73-85', 'TECH_MILITARY_SCIENCE (71)', 'HIGH', 1, 2,
 'GG +15; dGG +10; XPB +20; CAPR +15; WW -10; UCP[GUN:15, SIEGE:15, MOUNTED:10]; BP[MILITARY_ACADEMY:20]', 'MILITARY:6', 'above Drill and Volley',
 'a general staff and orders that state the aim, not the method', 'the Prussian General Staff (Scharnhorst 1808, Moltke from 1857) and Auftragstaktik: subordinates told the intent and left to find the way'),
('IC', D, 'DEEP_OPERATIONS', 'Deep Operations', 'Atomic', 'TECH_HZ_OPERATIONAL_ART', 'draft 87-88', 'TECH_MECHANIZED_WARFARE (89)', 'HIGH', 1, 2,
 'GG +20; dGG +10; XPB +20; CAPR +15; WW -10; UCP[TRACKED:15, WHEELED:15, GUN:15, SIEGE:15]; BP[MILITARY_ACADEMY:20]', 'MILITARY:7', 'above Mission Command',
 'armour and artillery through the whole depth of the enemy', 'Soviet operational art: Svechin (Strategy, 1927), Triandafillov (1929), Tukhachevsky\'s deep battle; the field regulations of 1936'),
('IC', D, 'NETWORKED_FORCES', 'Networked Forces', 'Information', 'TECH_HZ_NETWORK_CENTRIC_WARFARE', 'draft 109-110', 'TECH_WAR_SIMULATIONS (110)', 'HIGH', 1, 2,
 'GG +20; dGG +10; XPB +25; CAPR +20; WW -15; C 0/0/0/5; UCP[GUN:15, TRACKED:15, HELICOPTER:15]; BP[MILITARY_ACADEMY:20]', 'MILITARY:7,ESPIONAGE:2', 'above Deep Operations',
 'sensors, shooters and commanders on one network: intelligence joins the doctrine', 'network-centric warfare (Cebrowski and Garstka, Proceedings, 1998); joint operations after the Goldwater-Nichols Act (1986)'),
('IC', D, 'SPACE_CONTROL', 'Space Control', 'Nanotech', 'TECH_HZ_SPACEPOWER_DOCTRINE', 'draft 123-136', 'TECH_WARMACHINES (129)', 'HIGH', 1, 2,
 'GG +20; dGG +15; XPB +30; CAPR +20; WW -15; C 0/0/0/5; UCP[ORBITAL_AIRCRAFT:15, ROBOT:15, GUN:15]', 'MILITARY:8,ESPIONAGE:2', 'above Networked Forces',
 'orbit as the high ground: generals, defence at home, orbital craft', 'spacepower theory: Dolman, Astropolitik (2002); "space control" in US joint doctrine (JP 3-14); the first national space forces (2019-20)'),
('IC', D, 'DETERRENCE_BY_DENIAL', 'Deterrence by Denial', 'Transhuman', 'TECH_PLANETARY_DEFENSES', '146', '-', 'HIGH', 1, 3,
 'GG +25; dGG +15; XPB +35; CAPR +25; WW -20; C 0/0/0/5; UCP[ORBITAL_AIRCRAFT:15, ROBOT:15, MISSILE:15]; BP[PLANETARY_DEFENSE_COMMAND:20]', 'MILITARY:8,GROWTH:1', 'above Space Control',
 'defences so strong that attack cannot pay: the best home-front rung so far', 'Glenn Snyder\'s distinction of deterrence by punishment and by denial (Deterrence and Defense, 1961), applied to defended habitats and planets'),
('IC', D, 'LIGHT_LAG_COMMAND', 'Light-Lag Command', 'Stellar', 'TECH_HZ_INTERSTELLAR_LASER_LINKS', '153', '-', 'EXTREME', 1, 3,
 'GG +25; dGG +20; XPB +40; CAPR +30; WW -25; C 0/0/0/8; UCP[ORBITAL_AIRCRAFT:20, ROBOT:20, MISSILE:15]; BP[PLANETARY_DEFENSE_COMMAND:20]', 'MILITARY:9,ESPIONAGE:2', 'the top of the ladder',
 'command across light-minutes: every fleet and habitat fights on its own intent', 'when orders take minutes to hours to arrive (Earth to Mars 3-22 light-minutes), command must be delegated in advance: mission command carried to its physical limit'),
# ---------------------------------------------------------------- ID live categories Government .. Economy
('ID', 'CIVICOPTION_GOVERNMENT', 'TWO_PARTY_SYSTEM', 'Two-Party System', 'Industrial', 'TECH_HZ_POLITICAL_PARTIES', 'draft 78-86', 'TECH_JOURNALISM (72)', 'MEDIUM', 1, 0,
 'H +2; WW -10; C 3/2/0/0; CM +10', 'GOLD:3,GROWTH:2', 'Democracy (68), Totalitarianism (87); gap 68-87',
 'cheaper than Democracy, calmer and steadier in war', 'two great parties alternate in power: Whigs and Tories, the American party system after 1828; Duverger\'s law (1951)'),
('ID', 'CIVICOPTION_GOVERNMENT', 'SOCIAL_DEMOCRACY', 'Social Democracy', 'Atomic', 'TECH_HZ_WELFARE_STATE', 'draft 90-92', 'TECH_APPLIED_ECONOMICS (89)', 'HIGH', 1, 0,
 'Y 2/3/2; C -2/0/0/0; H +2; CM +10', 'GROWTH:4,PRODUCTION:2', 'Totalitarianism (87), Liquid Democracy (114); gap 87-114',
 'contentment and steady yields, paid in gold', 'democracy that builds a welfare state through elections: the Swedish Social Democrats from 1932, the "people\'s home" (folkhemmet), the Nordic model'),
('ID', 'CIVICOPTION_GOVERNMENT', 'DELIBERATIVE_DEMOCRACY', 'Deliberative Democracy', 'Information', 'TECH_HZ_CITIZENS_ASSEMBLIES', 'draft 117-133', 'TECH_COMPUTATIONAL_SOCIOLOGY (116)', 'HIGH', 1, 2,
 'C 0/4/4/0; H +1; ANG -5; WW +15; CM +10', 'CULTURE:4,SCIENCE:3', 'Technocracy (115), Futarchy (134); gap 115-134',
 'reasoned public choice: research, culture and calm, weak in war', 'citizens chosen by lot deliberate and advise: Fishkin\'s deliberative polls (1988), the British Columbia Citizens\' Assembly (2004), the Irish Citizens\' Assembly (2016-18)'),
('ID', 'CIVICOPTION_RULE', 'HOME_RULE', 'Home Rule', 'Atomic', 'TECH_HZ_SELF_DETERMINATION', 'draft 85-92', 'TECH_HZ_INTERNATIONAL_ORGANIZATIONS (80)', 'MEDIUM', 1, 0,
 'DM -15; capC -3/-3/0/0; H +1; C 0/0/3/0', 'GROWTH:3,CULTURE:2', 'Federalism (66), Martial Law (87), Subsidiarity (93); gap 66-87',
 'far provinces cheap and content, the capital gives up a little', 'devolved self-government inside the realm: the dominions (Canada 1867), the Irish Home Rule bills (1886-1914), devolution in Scotland and Wales (1998)'),
('ID', 'CIVICOPTION_RULE', 'DIGITAL_RESIDENCY', 'Digital Residency', 'Information', 'TECH_HZ_DIGITAL_STATEHOOD', 'draft 112-124', 'TECH_HZ_E_GOVERNMENT (109)', 'MEDIUM', 1, 0,
 'C 4/2/0/0; DM -10; TR +1; FTR +10', 'GOLD:4,SCIENCE:1', 'Open Government (109), Grid (125), Polystate (125); gap 109-125',
 'the state as a service anyone can join: gold, trade, cheap distance', 'the state offered as an online service: the Estonian digital identity card (2002) and digital residency (2014); data embassies (2017)'),
('ID', 'CIVICOPTION_RULE', 'SELF_GOVERNING_COLONIES', 'Self-Governing Colonies', 'Transhuman', 'TECH_HZ_FOUNDER_POPULATIONS', 'draft 140-151', 'TECH_DEEP_SPACE_COLONIES (138)', 'HIGH', 1, 3,
 'OAM -15; DM -10; capC -3/0/-3/0; H +1', 'GROWTH:3,GOLD:1', 'Mind Control (139), Polycentric Governance (154); gap 139-154',
 'distant habitats rule themselves: cities on other areas cost far less', 'colonies too far to be ruled from home govern themselves: the Mayflower Compact (1620), responsible government (Durham Report 1839); light-delay as the modern reason'),
('ID', 'CIVICOPTION_POWER', 'UNIVERSAL_SUFFRAGE', 'Universal Suffrage', 'Industrial', 'TECH_WOMENS_SUFFRAGE', '77', '-', 'MEDIUM', 1, 0,
 'H +2; GP +10; C 0/2/2/0; WW +10', 'GROWTH:3,CULTURE:2', 'Separation of Power (68), Single Party (87); gap 68-87',
 'every adult votes: content cities and talent, less patience for war', 'the vote for all adults: New Zealand (1893), Finland (1906), the UK (1918/1928), the US (1920); the Universal Declaration art. 21 (1948)'),
('ID', 'CIVICOPTION_POWER', 'TRIPARTISM', 'Tripartism', 'Atomic', 'TECH_HZ_OCCUPATIONAL_SAFETY', 'draft 88-93', 'TECH_LABOR_UNIONS (76)', 'MEDIUM', 1, 0,
 'Y 0/4/0; H +1; CM +5; BH[LABOR_UNION:1]', 'PRODUCTION:4,GROWTH:2', 'Single Party (87), Trustees of Posterity (122); gap 87-122',
 'state, employers and unions share power: production and labour peace', 'government, employers and workers decide together: the ILO constitution (1919), the Saltsjobaden Agreement in Sweden (1938), Austria\'s social partnership'),
('ID', 'CIVICOPTION_POWER', 'CONSTITUTIONAL_COURT', 'Constitutional Court', 'Atomic', 'TECH_HZ_HUMAN_RIGHTS', '93', '-', 'HIGH', 1, 0,
 'C 2/2/2/0; H +1; CAPR +15; WW +5', 'CULTURE:3,GOLD:2', 'Single Party (87), Trustees of Posterity (122); gap 87-122',
 'judges guard the constitution: a little of everything, harder to conquer', 'a court with power to strike down laws: Kelsen\'s Austrian court (1920), the German Federal Constitutional Court (1951); Marbury v. Madison (1803) as the American root'),
('ID', 'CIVICOPTION_MILITARY', 'CONDOTTIERI', 'Condottieri', 'Medieval', 'TECH_HZ_FREE_COMPANIES', 'draft 50-57', 'TECH_CHIVALRY (53)', 'MEDIUM', 1, 0,
 'XP +3; FMU +20; WW -10; C -3/0/0/0', 'MILITARY:5,GOLD:1', 'Vassal Levies (47), Standing Army (61); gap 47-61',
 'hired captains: veterans and cheap upkeep for gold, and no grief at home', 'war under written contract (condotta): the Catalan Company (1303), the White Company and John Hawkwood (1364), Francesco Sforza Duke of Milan (1450)'),
('ID', 'CIVICOPTION_MILITARY', 'RESERVE_SYSTEM', 'Reserve System', 'Industrial', 'TECH_HZ_GENERAL_STAFF', 'draft 73-85', 'TECH_MILITARY_SCIENCE (71)', 'MEDIUM', 1, 0,
 'CONS 3; FMU +25; MP +5; WW +10', 'MILITARY:6', 'Mass Mobilization (68), Deterrence (89); gap 68-89',
 'short service, long reserves: a big army on call, cheap in peace', 'trained men return to civil life and are recalled in war: the Prussian Landwehr (1813) and reserve system, mobilisation by railway timetable (1866, 1870); the Swiss militia'),
('ID', 'CIVICOPTION_RELIGION', 'CIVIL_RELIGION', 'Civil Religion', 'Industrial', 'TECH_HZ_NATIONAL_SYMBOLS', 'draft 75-81', 'TECH_ROMANTICISM (71)', 'MEDIUM', 1, 0,
 'C 0/0/4/0; H +1; NSRH +1; WW -10', 'CULTURE:4,MILITARY:1', 'Religious Toleration (60), Antireligion (80), Interfaith Dialogue (92); gap 60-80',
 'shared national rites beside every faith: culture and calm', 'the shared civic creed and rites of a nation, beside its churches: Rousseau (The Social Contract IV.8, 1762), Bellah, "Civil Religion in America" (1967)'),
('ID', 'CIVICOPTION_RELIGION', 'LIBERATION_THEOLOGY', 'Liberation Theology', 'Information', 'TECH_HZ_SLUM_UPGRADING', 'draft 105-116', 'TECH_URBAN_CULTURE (101)', 'LOW', 1, 2,
 'SR; SRH +1; ANG -5; C -2/0/2/0', 'RELIGION:4,GROWTH:2', 'Interfaith Dialogue (92), Ecotheology (132); gap 92-132',
 'the faith beside the poor: calmer cities, some gold given away', 'the "preferential option for the poor" in Latin American Catholicism: the Medellin conference (1968), Gustavo Gutierrez, A Theology of Liberation (1971), the base communities'),
('ID', 'CIVICOPTION_SOCIETY', 'CIVIC_NATIONALISM', 'Civic Nationalism', 'Industrial', 'TECH_HZ_NATIONAL_SYMBOLS', 'draft 75-81', 'TECH_ROMANTICISM (71)', 'MEDIUM', 1, 0,
 'C 0/0/3/0; dGG +10; H +1; CAPR +15', 'CULTURE:3,MILITARY:2', 'Marxist (75), Open Society (93), Nationalist (67); gap 75-93',
 'a nation of citizens, not of blood: culture, home defence, loyalty', 'the nation as a community of citizens sharing laws and symbols: Renan, "What is a Nation?" (1882, "a daily plebiscite"); the French and American civic traditions'),
('ID', 'CIVICOPTION_SOCIETY', 'FREE_PRESS', 'Free Press', 'Renaissance', 'TECH_HZ_PAMPHLETEERING', 'draft 58-64', 'TECH_LIBERALISM (65)', 'MEDIUM', 1, 0,
 'C 0/3/3/-3; GP +5; WW +10', 'SCIENCE:3,CULTURE:3', 'Estates of the Realm (53), Egalitarian (65); gap 53-65',
 'printers free of the censor: research and culture, less secrecy', 'Milton\'s Areopagitica (1644), the lapse of the English Licensing Act (1695), Sweden\'s Freedom of the Press Act (1766), the First Amendment (1791)'),
('ID', 'CIVICOPTION_ECONOMY', 'JUST_WEIGHTS', 'Just Weights', 'Classical', 'TECH_HZ_MARKET_WARDENS', 'draft 37-44', 'TECH_CODE_OF_LAWS (36)', 'LOW', 1, 0,
 'C 3/0/0/0; trY 0/0/3; PROP[CRIME:-2]', 'GOLD:4', 'Palace Economy (26), Guilds (49); gap 26-49',
 'honest measures in the market: gold and trade', 'market officials checked weights, measures and coin: the Athenian agoranomoi and metronomoi, the Roman aediles, later the muhtasib of the hisba'),
('ID', 'CIVICOPTION_ECONOMY', 'MARKET_DESIGN', 'Market Design', 'Information', 'TECH_HZ_MECHANISM_DESIGN', 'draft 100-113', 'TECH_HZ_DISTRIBUTED_LEDGERS (111)', 'MEDIUM', 1, 0,
 'C 5/2/0/0; trY 0/0/2; CORP -15', 'GOLD:5', 'Green (95), Platform Economy (114); gap 95-114',
 'auctions and matching rules built by economists: gold and cheaper corporations', 'markets engineered from mechanism design: the US spectrum auctions (1994), the kidney exchanges and school-choice matching of Roth (Nobel 2012)'),
('ID', 'CIVICOPTION_ECONOMY', 'DISTRIBUTED_MANUFACTURING', 'Distributed Manufacturing', 'Nanotech', 'TECH_HZ_PERSONAL_FABRICATION', 'draft 116-125', 'TECH_RAPID_PROTOTYPING (115)', 'MEDIUM', 1, 0,
 'Y 0/5/0; CM -10; CORP +15', 'PRODUCTION:5,GROWTH:1', 'Platform Economy (114), Peer Production (135); gap 114-135',
 'every town makes its own goods: production, cheap cities, costly corporations', 'fabrication near the user: Gershenfeld\'s Fab Labs (2001), RepRap (2005), the open-hardware and maker movements'),
# ---------------------------------------------------------------- IE the other live categories + Language
('IE', 'CIVICOPTION_WELFARE', 'HABITAT_GUARANTEE', 'Habitat Guarantee', 'Transhuman', 'TECH_HZ_LIFE_SUPPORT_RIGHTS', 'draft 145-151', 'TECH_HZ_HABITAT_BIOSECURITY (145)', 'HIGH', 0, 0,
 'H +2; HE +2; ANG -10; LCH +1', 'GROWTH:4', 'Superhuman (139), Cornucopia (156); gap 139-156',
 'nobody in a habitat may lose air or water: the calm of the megacity', 'air, water and pressure as rights where losing them kills: life-support governance in the space-settlement literature; the "right to air" debated for Mars (Cockell, 2015-)'),
('IE', 'CIVICOPTION_CURRENCY', 'BRETTON_WOODS_ORDER', 'Bretton Woods Order', 'Atomic', 'TECH_HZ_NATIONAL_ACCOUNTS', 'draft 85-88', 'TECH_APPLIED_ECONOMICS (89)', 'HIGH', 1, 0,
 'C 4/0/0/0; TR +1; FTR +15; HURRY', 'GOLD:4', 'Fiat Money (67), Gold Standard (67), Credit (89); gap 67-89',
 'pegged money and open trade: gold and foreign routes', 'currencies pegged to the dollar, the dollar to gold: the Bretton Woods conference (1944), the IMF and World Bank, ended 1971'),
('IE', 'CIVICOPTION_WORKFORCE', 'CRAFT_COLLEGIA', 'Craft Collegia', 'Classical', 'TECH_HZ_COLLEGIA', 'draft 36-44', 'TECH_CODE_OF_LAWS (36)', 'LOW', 1, 0,
 'Y 0/2/1; H +1; GP +5', 'PRODUCTION:3,GROWTH:1', 'Specialized (29), Serfdom (47); gap 29-47',
 'craftsmen in their associations: production and content workers', 'Roman collegia of smiths, bakers, builders and boatmen: dining and burial clubs under a patron, regulated by the Lex Julia de collegiis'),
('IE', 'CIVICOPTION_WORKFORCE', 'TELEOPERATED_LABOR', 'Teleoperated Labor', 'Nanotech', 'TECH_HZ_TELEROBOTICS', 'draft 121-125', 'TECH_MILITARY_ROBOTICS (119)', 'MEDIUM', 1, 0,
 'Y 0/4/0; WS +15; SV[ENGINEER]; OAM -5', 'PRODUCTION:4,SCIENCE:1', 'Remote Work (107), Automated (132); gap 107-132',
 'operators at home work machines in orbit and on the Moon', 'work done through robots far away: Goertz\'s master-slave manipulators (1948), Lunokhod driven from Earth (1970), surgical and space telerobotics'),
('IE', 'CIVICOPTION_IMMIGRATION', 'ASSISTED_PASSAGE', 'Assisted Passage', 'Industrial', 'TECH_HZ_MASS_EMIGRATION', 'draft 73-75', 'TECH_RAILROAD', 'MEDIUM', 0, 0,
 'GR -10; OAM -10; C -3/0/0/0', 'GROWTH:5', 'Settler Charters (57), Secured Borders (79); gap 57-79',
 'the state pays the fare: faster growth, cheaper overseas cities', 'paid passages for emigrants: the Wakefield schemes and Australian assisted immigration (from the 1830s), the Canadian and New Zealand schemes; the "Ten Pound Poms" (1945-72)'),
('IE', 'CIVICOPTION_IMMIGRATION', 'POINTS_BASED_IMMIGRATION', 'Points-Based Immigration', 'Atomic', 'TECH_MINORITY_RIGHTS', '98', '-', 'HIGH', 0, 0,
 'GP +10; Y 0/2/0; C 0/3/0/0; GR +5', 'SCIENCE:3,PRODUCTION:2', 'Right of Asylum (93), Climate Passport (124); gap 93-124',
 'choose newcomers by skill: talent and research, slower growth', 'immigrants scored on skills instead of origin: Canada\'s points system (1967), after the end of national-origin quotas (US Hart-Celler Act 1965)'),
('IE', 'CIVICOPTION_AGRICULTURE', 'CATCH_QUOTAS', 'Catch Quotas', 'Atomic', 'TECH_HZ_FISHERIES_MANAGEMENT', 'draft 96-104', 'TECH_AQUACULTURE (106)', 'MEDIUM', 1, 0,
 'Y 2/0/1; HE +1; IYC[FISHING_BOATS:1/0/0] (author: the live sea-food improvements, as Organic Farming lists land ones)', 'GROWTH:4', 'Organic Farming (95), Precision Farming (114); gap 95-114',
 'fish taken within the sea\'s yield: more food from the coast', 'catches limited to what the stock can bear: maximum sustainable yield, the 200-mile zones (1977), individual transferable quotas (New Zealand 1986, Iceland 1990)'),
('IE', 'CIVICOPTION_GARBAGE', 'PRODUCER_RESPONSIBILITY', 'Producer Responsibility', 'Information', 'TECH_INDUSTRIAL_ECOLOGY', '116', '-', 'HIGH', 0, 3,
 'Y 0/-2/0; HE +2; H +1; PROP[AIR_POLLUTION:-10, WATER_POLLUTION:-10]', 'GROWTH:3', 'Debris Mitigation (112), Off-Planet Dumping (133); gap 112-133',
 'makers take back what they sell: cleaner, healthier cities for a little production', 'extended producer responsibility (Lindhqvist, 1990): the German Packaging Ordinance (1991), the EU directives on end-of-life vehicles (2000) and electronic waste (2002)'),
('IE', 'CIVICOPTION_HZ_FOREIGN', 'PROXENY', 'Proxeny', 'Ancient', 'TECH_HZ_DAUGHTER_COLONIES', 'draft 32-36', 'TECH_ARISTOCRACY (35)', 'LOW', 1, 0,
 'TR +1; FTR +10; C 0/0/2/0; ATT[CIVIC_HZ_PROXENY:1]', 'GOLD:3,CULTURE:2', 'Marriage Alliances (32), Balance of Power (63); gap 32-63',
 'citizens who host and speak for foreign cities: trade and goodwill', 'a citizen appointed by another city to look after its people and envoys: the Greek proxenos (from the 6th century BC; Corcyra\'s Menekrates stele), the root of the consul'),
('IE', 'CIVICOPTION_HZ_FOREIGN', 'PORTO_FRANCO', 'Porto Franco', 'Renaissance', 'TECH_HZ_FREE_PORTS', 'draft 58-60', 'TECH_COLONIALISM (59)', 'MEDIUM', 1, 0,
 'FTR +20; trY 0/0/3; C 3/0/0/0; WW +5', 'GOLD:5', 'Treaty Diplomacy (32), Balance of Power (63); gap 32-63',
 'a free port open to every flag: foreign trade and gold', 'ports without customs open to all merchants and faiths: the Leggi Livornine of Livorno (1591-93), Genoa\'s porto franco, later Singapore (1819) and Hong Kong (1841)'),
('IE', 'CIVICOPTION_HZ_JUSTICE', 'HABEAS_CORPUS', 'Habeas Corpus', 'Renaissance', 'TECH_CONSTITUTION', '66', '-', 'MEDIUM', 1, 0,
 'H +1; GP +5; C 0/0/2/-3', 'CULTURE:3,GROWTH:1', 'Inquisitorial Courts (59), Penitentiaries (77); gap 59-77',
 'no one held without a judge: content citizens and culture, a weaker secret police', 'the writ that brings a prisoner before a court: Magna Carta art. 39 (1215), the Habeas Corpus Act (1679), the US Constitution art. I.9'),
('IE', 'CIVICOPTION_HZ_JUSTICE', 'INTERGENERATIONAL_JUSTICE', 'Intergenerational Justice', 'Stellar', 'TECH_HZ_MILLENNIAL_INSTITUTIONS', '155', '-', 'HIGH', 1, 2,
 'HE +2; H +1; C 0/3/3/0; PROP[AIR_POLLUTION:-15]', 'GROWTH:3,CULTURE:2', 'Cognitive Liberty (138), open end; gap 138-',
 'courts that hear the unborn: health, research and culture', 'future generations given standing in court: Oposa v. Factoran (Philippines 1993), the Colombian Supreme Court on the Amazon (2018), the German Constitutional Court\'s climate ruling (2021)'),
('IE', 'CIVICOPTION_HZ_PURPOSE', 'SPIRIT_OF_ADVENTURE', 'Spirit of Adventure', 'Information', 'TECH_HZ_ANALOG_MISSIONS', 'draft 100-114', 'TECH_EXOPLANET_DISCOVERY (108)', 'LOW', 1, 0,
 'GP +10; C 0/2/4/0; WW -10', 'SCIENCE:3,CULTURE:2', 'Great-Power Rivalry (89), The High Frontier (115); gap 89-115',
 'the nation lives for the first ascent and the far station', 'the age of polar, mountain and deep-sea firsts and their successors: the International Geophysical Year (1957-58), Antarctic stations, Mars analogue habitats (FMARS 2000, Mars-500 2010-11)'),
# Language (ladder of decision 1; values depend on the column the architect gives the tech: see notes)
('IE', 'CIVICOPTION_LANGUAGE', 'STANDARD_TONGUE', 'Standard Tongue', 'Renaissance', 'TECH_HZ_STANDARD_LANGUAGES', 'draft 58-64', 'TECH_HUMANISM (57) - would stay between rungs 5 and 6', 'MEDIUM', 0, 0,
 'C 25/27/5/0; CM -5; NV', 'CULTURE:4', 'rung 5 Vernacular 24/26 (52) < this < rung 6 Language Academies 26/28 (65)',
 'one written standard for the realm: more gold and research than Vernacular', 'one standard for law and schooling: Hangul (1446), Nebrija\'s grammar (1492), the Ordinance of Villers-Cotterets (1539), the Crusca dictionary (1612), Johnson\'s Dictionary (1755)'),
('IE', 'CIVICOPTION_LANGUAGE', 'AUXILIARY_LANGUAGE', 'Auxiliary Language', 'Industrial', 'TECH_HZ_CONSTRUCTED_LANGUAGES', 'draft 75-79', 'TECH_TELEGRAPH (col of the live tech, must be 66-79)', 'MEDIUM', 0, 0,
 'C 28/29/5/0; FTR +10; SHARE +1; NV', 'CULTURE:3,GOLD:2', 'rung 6 Language Academies 26/28 (65) < this < rung 7 Codified 30/30 (80)',
 'a neutral second tongue for trade and diplomacy', 'languages designed for all: Volapuk (1879), Zamenhof\'s Esperanto (1887) and the first congress at Boulogne (1905), the League of Nations report (1922), Basic English (1930)'),
('IE', 'CIVICOPTION_LANGUAGE', 'MACHINE_AIDED_TRANSLATION', 'Machine-Aided Translation', 'Atomic', 'TECH_HZ_MACHINE_TRANSLATION', 'draft 99-111 (or 93-97)', 'none: Computer Science is col 92 = World Language - drop the rung', 'MEDIUM', 0, 0,
 'C 43/43/4/0 at col 99-111 (39/39/7/0 at col 93-97); FTR +15; NV', 'GOLD:2,SCIENCE:2', 'col 99-111: rung 9 Multilingualism 41/41 (98) < this < rung 10 Plain Language 45/45 (112)',
 'every document in every tongue', 'Weaver\'s memorandum (1949), the Georgetown-IBM demonstration (1954), the ALPAC report (1966), METEO (1977); the Transformer was built for translation (2017)'),
('IE', 'CIVICOPTION_LANGUAGE', 'INTERSPECIES_ACCORD', 'Interspecies Accord', 'Nanotech', 'TECH_HZ_INTERSPECIES_COMMUNICATION', 'draft 123-132 (or 134-137)', 'TECH_HZ_ETHOLOGY (102) is too early: no live fallback inside the window - drop the rung', 'HIGH', 0, 0,
 'C 47/48/4/0 at col 123-132 (55/55/12/-3 at col 134-137); H +1; NV', 'CULTURE:3,SCIENCE:2', 'col 123-132: rung 10 Plain Language 45/45 (112) < this < rung 11 Universal Translator 50/50 (133)',
 'the empire listens to whales and apes', 'animal signals read as language: the bee dance (von Frisch), humpback song (Payne and McVay 1971), vervet alarm calls (Seyfarth, Cheney, Marler 1980), sperm-whale codas decoded by machine learning (reported 2024)'),
('IE', 'CIVICOPTION_LANGUAGE', 'HABITAT_CREOLES', 'Habitat Creoles', 'Stellar', 'TECH_HZ_COLONY_DIALECTS', 'draft 142-153 (or 139-140)', 'none inside the window - drop the rung', 'EXTREME', 0, 0,
 'C 65/70/16/-5 at col 142-153 (55/55/12/-3 at col 139-140); H +2; NV', 'CULTURE:4,SCIENCE:2', 'col 142-153: rung 12 Telepathic 60/60 (141) < this < rung 13 Pansemiotics 70/80 (159)',
 'each habitat\'s own speech, bridged by machines', 'isolated communities grow their own speech: Pitkern (from 1790), Tristan da Cunha English, the measurable accent shift of an Antarctic winter crew (Harrington et al., JASA 2019); light-delay between habitats'),
]

LADDER = {F: 'IA', C: 'IB', D: 'IC'}
LANG = [('NONVERBAL', 0, 0, 0), ('NATIVE_LANGUAGE', 1, 6, 6), ('TRADE_LANGUAGE', 25, 13, 13), ('INTERPRETERS', 29, 19, 19),
        ('HZ_SACRED_LANGUAGE', 39, 22, 23), ('HZ_VERNACULAR', 52, 24, 26), ('HZ_LANGUAGE_ACADEMIES', 65, 26, 28), ('CODIFIED', 80, 30, 30),
        ('WORLD_LANGUAGE', 92, 37, 37), ('HZ_MULTILINGUALISM', 98, 41, 41), ('HZ_PLAIN_LANGUAGE', 112, 45, 45),
        ('UNIVERSAL_TRANSLATOR', 133, 50, 50), ('TELEPATHIC', 141, 60, 60), ('XENOSEMIOTIC', 159, 70, 80)]
NEW_LANG = [('HZ_STANDARD_TONGUE', 61, 25, 27), ('HZ_AUXILIARY_LANGUAGE', 77, 28, 29), ('HZ_MACHINE_AIDED_TRANSLATION', 105, 43, 43),
            ('HZ_INTERSPECIES_ACCORD', 128, 47, 48), ('HZ_HABITAT_CREOLES', 150, 65, 70)]


def main():
    techs = {}
    for r in csv.DictReader(open(HZ + r'\content\r11\scout\r11-scout-state\techs_live.tsv', encoding='utf-8'), delimiter='\t'):
        if r['x'] and r['dis'] != '1':
            techs[r['type']] = int(r['x'])
    draft = {}
    for r in csv.DictReader(open(HZ + r'\content\r11\TECH_DRAFT_R11.tsv', encoding='utf-8'), delimiter='\t'):
        draft[r['type']] = r['priority']
    errs = []
    w = csv.writer(open(OUT, 'w', encoding='utf-8', newline=''), delimiter='\t', lineterminator='\n')
    w.writerow(COLS)
    names = []
    for row in R:
        b, opt, suf, name, era, tech, col, fb, up, an, aiw, fx, fl, nb, why, idea = row
        t = 'CIVIC_HZ_' + suf
        names.append((t, name))
        w.writerow([b, opt, t, name, era, tech, col, fb, up, an, aiw, fx, fl, nb, why, idea])
        for s in row:
            if isinstance(s, str):
                try:
                    s.encode('ascii')
                except UnicodeError:
                    errs.append('non-ASCII in ' + t)
                if '%' in s:
                    errs.append('percent sign in ' + t)
        if tech == 'NONE':
            if opt not in LADDER:
                errs.append('tech-less civic in an old category: ' + t)
            continue
        if tech in techs:
            if techs[tech] < 25:
                errs.append('%s: %s at column %d (< 25)' % (t, tech, techs[tech]))
            if not col.startswith('draft') and str(techs[tech]) != col:
                errs.append('%s: column says %s, live %d' % (t, col, techs[tech]))
        elif draft.get(tech) == 'must':
            m = re.match(r'draft (\d+)-(\d+)', col)
            if not m or int(m.group(1)) < 25:
                errs.append('%s: draft window %s' % (t, col))
            fbt = re.match(r'(TECH_[A-Z0-9_]+)', fb)
            if not fbt or (fbt.group(1) not in techs):
                if 'drop the rung' not in fb:
                    errs.append('%s: no live fallback (%s)' % (t, fb))
            elif techs[fbt.group(1)] < 25:
                errs.append('%s: fallback %s at column %d' % (t, fbt.group(1), techs[fbt.group(1)]))
        else:
            errs.append('%s: tech %s neither live nor draft must (%s)' % (t, tech, draft.get(tech)))
    # each new category: exactly one tech-less civic and it is first
    for opt in LADDER:
        rows = [r for r in R if r[1] == opt]
        if rows[0][5] != 'NONE' or sum(1 for r in rows if r[5] == 'NONE') != 1:
            errs.append('default rule broken in ' + opt)
        if not 9 <= len(rows) <= 11:
            errs.append('%s has %d civics' % (opt, len(rows)))
    # language ladder
    lad = sorted(LANG + NEW_LANG, key=lambda x: x[1])
    for i in range(1, len(lad)):
        a, b2 = lad[i - 1], lad[i]
        if not (b2[2] > a[2] and b2[3] > a[3]):
            errs.append('language ladder not rising at %s -> %s' % (a[0], b2[0]))
    counts = {}
    for r in R:
        counts[r[0]] = counts.get(r[0], 0) + 1
    print('rows', len(R), counts)
    print('language ladder:', ' < '.join('%s %d/%d@%d' % (x[0].replace('HZ_', ''), x[2], x[3], x[1]) for x in lad))
    for e in errs:
        print('ERROR', e)
    print('CHECK', 'OK' if not errs else 'FAIL %d' % len(errs))
    if '--names' in sys.argv:
        args = [sys.executable, os.path.join(HZ, r'tools\names_r11.py'), '--exact'] + ['%s=%s' % (t, n) for t, n in names] + \
               ['CIVICOPTION_HZ_FAMILY=Family', 'CIVICOPTION_HZ_CITIES=Urbanism', 'CIVICOPTION_HZ_DOCTRINE=Doctrine']
        p = subprocess.run(args, capture_output=True, text=True, cwd=HZ)
        open(os.path.join(HZ, r'content\r11\civics\_work\names_check.txt'), 'w', encoding='utf-8').write(p.stdout + p.stderr)
        print('names_r11 exit', p.returncode)


main()
