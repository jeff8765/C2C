# Batch IE - compare table (written by verify_ie.py --tables)

Columns are on the NEW grid (weave\grid_after.tsv / TECH_PLAN_R11.tsv). For each new civic: the live civic before and after it in its category, then the new civic.

## Habitat Guarantee (CIVIC_HZ_HABITAT_GUARANTEE) - WELFARE, column 165, UPKEEP_HIGH, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_SUPERHUMAN (live, before) | TECH_HOMO_SUPERIOR (154) | UPKEEP_LOW | iGreatGeneralRateModifier 25; iLargestCityHappiness -2; Yield 0/10/0; Commerce 0/10/0; BuildingHealthChanges[BUILDING_CLONING_LABORATORY 2,BUILDING_CLONING_FACTORY 1]; UnitCombatProductionModifiers[UNITCOMBAT_CLONES 20] |
| **CIVIC_HZ_HABITAT_GUARANTEE (NEW)** | TECH_HZ_LIFE_SUPPORT_RIGHTS (165) | UPKEEP_HIGH | iExtraHealth 2; iLargestCityHappiness 1; iCivicHappiness 2; iCivicPercentAnger -10 |
| CIVIC_CORNUCOPIA (live, after) | TECH_MOLECULAR_ASSEMBLY (173) | UPKEEP_EXTREME | iGreatPeopleRateModifier 25; iExtraHealth 3; iCivilianUnitUpkeepMod 10; iCivicHappiness 3; iWarWearinessModifier 100; Commerce 10/10/3; FreeSpecialistCounts[SPECIALIST_ARTIST 1]; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_AIR_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -50,PROPERTYSOURCE_CONSTANT PROPERTY_WATER_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -50,PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -10] |

## Bretton Woods Order (CIVIC_HZ_BRETTON_WOODS_ORDER) - CURRENCY, column 100, UPKEEP_HIGH, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_FIAT_MONEY (live, before) | TECH_REPLACEABLE_PARTS (72) | UPKEEP_HIGH | iNumCitiesMaintenanceModifier -10; iTradeRoutes 1; Yield 0/5/5; TradeYield 2/2/0; Commerce 5/3/0/0; Hurrys[HURRY_GOLD 1]; iInflation 10 |
| **CIVIC_HZ_BRETTON_WOODS_ORDER (NEW)** | TECH_APPLIED_ECONOMICS (100) | UPKEEP_HIGH | iTradeRoutes 1; TradeYield 2/0/2; Commerce 5/0/0/0; Hurrys[HURRY_GOLD 1]; iForeignTradeRouteModifier 15 |
| CIVIC_DIGITAL (live, after) | TECH_COMMUNICATION_NETWORKS (123) | UPKEEP_HIGH | iTradeRoutes 1; Commerce 5/0/0/2; Hurrys[HURRY_GOLD 1]; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -10]; iInflation 10; iForeignTradeRouteModifier 20 |

## Craft Collegia (CIVIC_HZ_CRAFT_COLLEGIA) - WORKFORCE, column 45, UPKEEP_LOW, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_SPECIALIZED (live, before) | TECH_SPECIALIZATION (29) | UPKEEP_MEDIUM | iWorkerSpeedModifier 10; iImprovementUpgradeRateModifier 5; iMilitaryProductionModifier 5; iFreeSpecialist 1; Yield 2/3/2; TradeYield 2/2/2; Commerce 1/2/3/0; CapitalCommerce 1/1/1; BuildingHappinessChanges[BUILDING_ADVENTURE_TOURS_FRANCHISE -2,BUILDING_MILEHIGH_TRAVELS_INTERNATIONAL_FRANCHISE -2,BUILDING_ALUMINUM_CO_RESEARCH_AND_DEVELOPMENT -2,BUILDING_BIG_MCDOWELLS_RESTAURANT -2,BUILDING_MALLWART_STORE -2,BUILDING_BULLSEYE_STORE -2,BUILDING_BURGERWORLD_RESTAURANT -2,BUILDING_CEREAL_MILLS_FACTORY -2,BUILDING_CIVILIZED_JEWELERS_STORE -2,BUILDING_CREATIVE_CONSTRUCTIONS_CONTRACTORS -2,BUILDING_EAST_WEST_TRADERS_STORE -2,BUILDING_FASHION_HOUSE_STORE -2,BUILDING_MOBBY_MEATS_STORE -2,BUILDING_EMPERORS_CLOTHING_STORE -2,BUILDING_MINING_INC_SURVEY -2,BUILDING_MOONBEAN_COFFEESHOP -2,BUILDING_RED_CURTAINS_THEATRE -2,BUILDING_SAFARI_HUNTERS_GUIDE -2,BUILDING_SIDS_SUSHI_RESTAURANT -2,BUILDING_STANDARD_ETHANOL_DISTILLERY -2,BUILDING_ULTIMATE_SOLDIERS_TRAINER -2,BUILDING_WONKA_CONFECTIONERIES_SHOP -2] |
| **CIVIC_HZ_CRAFT_COLLEGIA (NEW)** | TECH_HZ_COLLEGIA (45) | UPKEEP_LOW | iGreatPeopleRateModifier 5; iCivicHappiness 1; Yield 0/2/1 |
| CIVIC_SERFDOM (live, after) | TECH_FEUDALISM (49) | UPKEEP_MEDIUM | iExtraHealth -1; iWorkerSpeedModifier 5; iImprovementUpgradeRateModifier 5; Yield 3/3/2; TradeYield 2/1/2; Commerce 0/1/0; CapitalCommerce 2/2/0; SpecialistExtraCommerces[]; ImprovementYieldChanges[IMPROVEMENT_FARM 1 0 0,IMPROVEMENT_VERTICAL_FARM 1 0 0]; iAttitudeShareMod 1 |

## Teleoperated Labor (CIVIC_HZ_TELEOPERATED_LABOR) - WORKFORCE, column 134, UPKEEP_MEDIUM, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_REMOTE_WORK (live, before) | TECH_HZ_HYPERTEXT (122) | UPKEEP_MEDIUM | iDistanceMaintenanceModifier -10; Yield 0/0/3; Commerce 2/4/-2/0; SpecialistValids[SPECIALIST_SCIENTIST 1,SPECIALIST_ENGINEER 1,SPECIALIST_MERCHANT 1,SPECIALIST_DOCTOR 1]; BuildingHappinessChanges[BUILDING_WORLDVIEW_SLAVERY_ACTIVE -3,BUILDING_EFFECT_EMANCIPATION_PROCLAMATION 1]; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_AIR_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -5] |
| **CIVIC_HZ_TELEOPERATED_LABOR (NEW)** | TECH_MILITARY_ROBOTICS (134) | UPKEEP_MEDIUM | iOtherAreaMaintenanceModifier -5; iWorkerSpeedModifier 15; Yield 0/4/0; SpecialistValids[SPECIALIST_SCIENTIST 1,SPECIALIST_ENGINEER 1,SPECIALIST_MERCHANT 1,SPECIALIST_DOCTOR 1]; BuildingHappinessChanges[BUILDING_WORLDVIEW_SLAVERY_ACTIVE -3,BUILDING_EFFECT_EMANCIPATION_PROCLAMATION 1] |
| CIVIC_AUTOMATED (live, after) | TECH_ANDROIDS (147) | UPKEEP_MEDIUM | iExtraHealth 3; iWorkerSpeedModifier 25; iFreeUnitUpkeepCivilian 5; iCivicHappiness 1; TradeYield 1/2/1; SpecialistExtraCommerces[,,,]; SpecialistValids[SPECIALIST_ENGINEER 1]; FreeSpecialistCounts[SPECIALIST_ANDROID_WORKER 3]; BuildingHappinessChanges[BUILDING_WORLDVIEW_SLAVERY_ACTIVE -5,BUILDING_EFFECT_EMANCIPATION_PROCLAMATION 1]; bUpgradeAnywhere 1 |

## Assisted Passage (CIVIC_HZ_ASSISTED_PASSAGE) - IMMIGRATION, column 80, UPKEEP_MEDIUM, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_SETTLER_CHARTERS (live, before) | TECH_HZ_FULL_RIGGED_SHIPS (62) | UPKEEP_MEDIUM | iDistanceMaintenanceModifier -10; Commerce -2/0/0/0; UnitCombatProductionModifiers[UNITCOMBAT_SETTLER 20]; iPopulationgrowthratepercentage -10 |
| **CIVIC_HZ_ASSISTED_PASSAGE (NEW)** | TECH_RAILROAD (80) | UPKEEP_MEDIUM | iOtherAreaMaintenanceModifier -10; Commerce -3/0/0/0; iPopulationgrowthratepercentage -10 |
| CIVIC_SECURED_BORDERS (live, after) | TECH_FOREIGN_POLICY (87) | UPKEEP_HIGH | iMilitaryProductionModifier 5; iCivicHappiness 1; Yield 2/2/2; TradeYield 5/5/5; BuildingHappinessChanges[BUILDING_DEPARTMENT_OF_FOREIGN_POLICY 3]; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -3,PROPERTYSOURCE_CONSTANT PROPERTY_DISEASE GAMEOBJECT_CITY RELATION_ASSOCIATED -2]; iForeignTradeRouteModifier 20; bFixedBorders 1 |

## Points-Based Immigration (CIVIC_HZ_POINTS_BASED_IMMIGRATION) - IMMIGRATION, column 109, UPKEEP_HIGH, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_RIGHT_OF_ASYLUM (live, before) | TECH_HZ_HUMAN_RIGHTS (104) | UPKEEP_HIGH | iGreatPeopleRateModifier 15; Commerce -2/3/6/0; iPopulationgrowthratepercentage -15 |
| **CIVIC_HZ_POINTS_BASED_IMMIGRATION (NEW)** | TECH_MINORITY_RIGHTS (109) | UPKEEP_HIGH | iGreatPeopleRateModifier 10; Yield 0/2/0; Commerce 0/3/0/0; iPopulationgrowthratepercentage 5 |
| CIVIC_HZ_CLIMATE_PASSPORT (live, after) | TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS (139) | UPKEEP_HIGH | iLargestCityHappiness -1; Yield 0/4/0; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_DISEASE GAMEOBJECT_CITY RELATION_ASSOCIATED 3]; iPopulationgrowthratepercentage -15; attitudes 2 |

## Catch Quotas (CIVIC_HZ_CATCH_QUOTAS) - AGRICULTURE, column 116, UPKEEP_MEDIUM, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_ORGANIC_FARMING (live, before) | TECH_ECOLOGY (106) | UPKEEP_MEDIUM | iExtraHealth 3; iLargestCityHappiness 2; iCivicHappiness 1; Yield 6/2/4; TradeYield 10/0/5; Commerce 3/3/2/0; iPopulationgrowthratepercentage 20; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_AIR_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -5,PROPERTYSOURCE_CONSTANT PROPERTY_WATER_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -5] |
| **CIVIC_HZ_CATCH_QUOTAS (NEW)** | TECH_HZ_FISHERIES_MANAGEMENT (116) | UPKEEP_MEDIUM | iExtraHealth 1; Yield 2/0/1; ImprovementYieldChanges[IMPROVEMENT_FISHING_BOATS 1 0 0,IMPROVEMENT_HARVEST_KELP 1 0 0] |
| CIVIC_HZ_PRECISION_FARMING (live, after) | TECH_HZ_PRECISION_AGRICULTURE (129) | UPKEEP_HIGH | iNumCitiesMaintenanceModifier 5; Yield 4/0/2; ImprovementYieldChanges[IMPROVEMENT_FARM 1 0 0,IMPROVEMENT_VERTICAL_FARM 1 0 0]; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_WATER_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -8]; BuildingProductionModifiers[BUILDING_PRECISION_FARM 20] |

## Producer Responsibility (CIVIC_HZ_PRODUCER_RESPONSIBILITY) - GARBAGE, column 131, UPKEEP_HIGH, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_DEBRIS_MITIGATION (live, before) | TECH_HZ_SPACE_DOMAIN_AWARENESS (127) | UPKEEP_HIGH | Commerce -3/6/0/0; BuildingHappinessChanges[BUILDING_COMMUNICATIONS_SATELLITE 2]; BuildingHealthChanges[BUILDING_CLIMATE_SATELLITE 2]; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_AIR_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -5]; BuildingProductionModifiers[BUILDING_FB8_DEBRIS_SENTINEL 20]; attitudes 3 |
| **CIVIC_HZ_PRODUCER_RESPONSIBILITY (NEW)** | TECH_INDUSTRIAL_ECOLOGY (131) | UPKEEP_HIGH | iExtraHealth 2; iCivicHappiness 1; Yield 0/-2/0; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_AIR_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -10,PROPERTYSOURCE_CONSTANT PROPERTY_WATER_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -10]; attitudes 2 |
| CIVIC_OFF_PLANET_DUMPING (live, after) | TECH_LEVITATION (148) | UPKEEP_EXTREME | iExtraHealth 3; iCivicHappiness 1; iPopulationgrowthratepercentage -15; attitudes 2 |

## Proxeny (CIVIC_HZ_PROXENY) - HZ_FOREIGN, column 34, UPKEEP_LOW, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_TREATY_DIPLOMACY (live, before) | TECH_HZ_TREATIES (32) | UPKEEP_MEDIUM | iWarWearinessModifier 10; iTradeRoutes 1; BuildingProductionModifiers[BUILDING_AMBASSADORS_HOUSE 20]; attitudes 4; iForeignTradeRouteModifier 10 |
| **CIVIC_HZ_PROXENY (NEW)** | TECH_HZ_DAUGHTER_COLONIES (34) | UPKEEP_LOW | iTradeRoutes 1; Commerce 0/0/2/0; iForeignTradeRouteModifier 10; attitudes 1 |
| CIVIC_HZ_BALANCE_OF_POWER (live, after) | TECH_HZ_LAW_OF_NATIONS (68) | UPKEEP_HIGH | iGreatGeneralRateModifier 10; iMilitaryProductionModifier 5; iWarWearinessModifier -10; Commerce 0/0/0/5; attitudes 2; iForeignTradeRouteModifier -10 |

## Porto Franco (CIVIC_HZ_PORTO_FRANCO) - HZ_FOREIGN, column 64, UPKEEP_MEDIUM, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_TREATY_DIPLOMACY (live, before) | TECH_HZ_TREATIES (32) | UPKEEP_MEDIUM | iWarWearinessModifier 10; iTradeRoutes 1; BuildingProductionModifiers[BUILDING_AMBASSADORS_HOUSE 20]; attitudes 4; iForeignTradeRouteModifier 10 |
| **CIVIC_HZ_PORTO_FRANCO (NEW)** | TECH_COLONIALISM (64) | UPKEEP_MEDIUM | iWarWearinessModifier 5; TradeYield 0/0/3; Commerce 3/0/0/0; iForeignTradeRouteModifier 20 |
| CIVIC_HZ_BALANCE_OF_POWER (live, after) | TECH_HZ_LAW_OF_NATIONS (68) | UPKEEP_HIGH | iGreatGeneralRateModifier 10; iMilitaryProductionModifier 5; iWarWearinessModifier -10; Commerce 0/0/0/5; attitudes 2; iForeignTradeRouteModifier -10 |

## Habeas Corpus (CIVIC_HZ_HABEAS_CORPUS) - HZ_JUSTICE, column 71, UPKEEP_MEDIUM, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_PENAL_COLONIES (live, before) | TECH_COLONIALISM (64) | UPKEEP_MEDIUM | iWorkerSpeedModifier 10; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -6]; UnitProductionModifiers[UNIT_SETTLER 20,UNIT_COLONIST 20,UNIT_PIONEER 20]; iPopulationgrowthratepercentage 10 |
| **CIVIC_HZ_HABEAS_CORPUS (NEW)** | TECH_CONSTITUTION (71) | UPKEEP_MEDIUM | iGreatPeopleRateModifier 5; iCivicHappiness 1; Commerce 0/0/2/-3; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -2] |
| CIVIC_HZ_PENITENTIARIES (live, after) | TECH_CRIMINOLOGY (85) | UPKEEP_HIGH | Yield 0/2/0; BuildingHealthChanges[BUILDING_JAIL -1]; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -10]; BuildingProductionModifiers[BUILDING_JAIL 20] |

## Intergenerational Justice (CIVIC_HZ_INTERGENERATIONAL_JUSTICE) - HZ_JUSTICE, column 172, UPKEEP_HIGH, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_COGNITIVE_LIBERTY (live, before) | TECH_NEURON_ENGINEERING (153) | UPKEEP_HIGH | iCivicHappiness 2; Commerce 0/6/0/-10; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -2] |
| **CIVIC_HZ_INTERGENERATIONAL_JUSTICE (NEW)** | TECH_HZ_MILLENNIAL_INSTITUTIONS (172) | UPKEEP_HIGH | iExtraHealth 2; iCivicHappiness 1; Commerce 0/3/3/0; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_CRIME GAMEOBJECT_CITY RELATION_ASSOCIATED -5,PROPERTYSOURCE_CONSTANT PROPERTY_AIR_POLLUTION GAMEOBJECT_CITY RELATION_ASSOCIATED -15] |

## Spirit of Adventure (CIVIC_HZ_SPIRIT_OF_ADVENTURE) - HZ_PURPOSE, column 123, UPKEEP_LOW, anarchy 1

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_GREAT_POWER_RIVALRY (live, before) | TECH_ROCKETRY (100) | UPKEEP_LOW | iMilitaryProductionModifier 10; Commerce -3/6/0/3; iAttitudeShareMod -1 |
| **CIVIC_HZ_SPIRIT_OF_ADVENTURE (NEW)** | TECH_EXOPLANET_DISCOVERY (123) | UPKEEP_LOW | iGreatPeopleRateModifier 10; iWarWearinessModifier -10; Commerce 0/2/4/0 |
| CIVIC_HZ_HIGH_FRONTIER (live, after) | TECH_COMMERCIAL_SPACEFLIGHT (130) | UPKEEP_LOW | iHomeAreaMaintenanceModifier 10; iOtherAreaMaintenanceModifier -15; UnitProductionModifiers[UNIT_CISLUNARSETTLER 20,UNIT_LUNARSETTLER 20,UNIT_PLANETARYSETTLER 20,UNIT_MARSSETTLER 20,UNIT_VENUS_SETTLER 20,UNIT_ONEILLSETTLER 20] |

## Standard Tongue (CIVIC_HZ_STANDARD_TONGUE) - LANGUAGE, column 69, UPKEEP_MEDIUM, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_VERNACULAR (live, before) | TECH_HZ_WOODBLOCK_PRINTING (54) | UPKEEP_LOW | iGreatPeopleRateModifier 5; iCivicHappiness 1; Commerce 24/26/5/0; PropertyManipulators[PROPERTYSOURCE_CONSTANT PROPERTY_EDUCATION GAMEOBJECT_CITY RELATION_ASSOCIATED 3]; attitudes 8 |
| **CIVIC_HZ_STANDARD_TONGUE (NEW)** | TECH_HZ_STANDARD_LANGUAGES (69) | UPKEEP_MEDIUM | iNumCitiesMaintenanceModifier -5; Commerce 28/29/5/0; BuildingHappinessChanges[BUILDING_HZ_LANGUAGE_ACADEMY 1]; attitudes 8 |
| CIVIC_HZ_LANGUAGE_ACADEMIES (live, after) | TECH_HZ_ENCYCLOPEDISM (70) | UPKEEP_MEDIUM | iDistanceMaintenanceModifier -10; Commerce 26/28/6/0; attitudes 8 |

## Auxiliary Language (CIVIC_HZ_AUXILIARY_LANGUAGE) - LANGUAGE, column 94, UPKEEP_HIGH, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_CODIFIED (live, before) | TECH_COMPULSORY_EDUCATION (88) | UPKEEP_HIGH | Commerce 30/30/5/0; attitudes 8 |
| **CIVIC_HZ_AUXILIARY_LANGUAGE (NEW)** | TECH_HZ_CONSTRUCTED_LANGUAGES (94) | UPKEEP_HIGH | iDistanceMaintenanceModifier -10; Commerce 38/38/6/0; BuildingHappinessChanges[BUILDING_HZ_ESPERANTO_SOCIETY 1]; iAttitudeShareMod 1; iForeignTradeRouteModifier 10; attitudes 8 |
| CIVIC_WORLD_LANGUAGE (live, after) | TECH_GLOBALIZATION (103) | UPKEEP_HIGH | Commerce 37/37/7/-2; attitudes 8 |

## Machine-Aided Translation (CIVIC_HZ_MACHINE_AIDED_TRANSLATION) - LANGUAGE, column 116, UPKEEP_MEDIUM, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_HZ_MULTILINGUALISM (live, before) | TECH_MINORITY_RIGHTS (109) | UPKEEP_MEDIUM | iNumCitiesMaintenanceModifier 5; iCivicHappiness 2; Commerce 41/41/8/0; attitudes 8; iForeignTradeRouteModifier 15 |
| **CIVIC_HZ_MACHINE_AIDED_TRANSLATION (NEW)** | TECH_HZ_MACHINE_TRANSLATION (116) | UPKEEP_MEDIUM | iCivicHappiness 1; Commerce 50/50/8/0; BuildingHappinessChanges[BUILDING_HZ_TRANSLATION_BUREAU 1]; iForeignTradeRouteModifier 15; attitudes 8 |
| CIVIC_HZ_PLAIN_LANGUAGE (live, after) | TECH_DIGITIZATION (127) | UPKEEP_MEDIUM | iNumCitiesMaintenanceModifier -10; iCivicHappiness 1; Commerce 45/45/0/0; attitudes 8 |

## Habitat Creoles (CIVIC_HZ_HABITAT_CREOLES) - LANGUAGE, column 170, UPKEEP_EXTREME, anarchy 0

| civic | tech (col) | upkeep | lines |
|---|---|---|---|
| CIVIC_TELEPATHIC (live, before) | TECH_MIND_UPLOADING (156) | UPKEEP_EXTREME | iCivicHappiness 2; Commerce 60/60/15/-10; attitudes 8 |
| **CIVIC_HZ_HABITAT_CREOLES (NEW)** | TECH_HZ_COLONY_DIALECTS (170) | UPKEEP_EXTREME | iOtherAreaMaintenanceModifier -10; iCivicHappiness 1; Commerce 76/80/16/-5; BuildingHappinessChanges[BUILDING_HZ_HABITAT_CREOLE_SOCIETY 1,BUILDING_HZ_LINGUA_FRANCA_SCHOOL 1]; attitudes 8 |
| CIVIC_XENOSEMIOTIC (live, after) | TECH_ASTROANTHROPOLOGY (176) | UPKEEP_EXTREME | iGreatPeopleRateModifier 5; iDistanceMaintenanceModifier 5; iCivicHappiness 1; CapitalYield 0/0/5; Commerce 70/80/20/-5; BuildingProductionModifiers[BUILDING_GALACTIC_CANTINA 20]; attitudes 8 |

## The language ladder after the install

Nonverbal 0/0 < Native Language 6/6 < Trade Language 13/13 < Interpreters 19/19 < Sacred Language 22/23 < Vernacular 25/26 < Standard Tongue 28/29 (NEW) < Language Academies 31/32 < Codified 34/35 < Auxiliary Language 38/38 (NEW) < World Language 44/44 < Multilingualism 47/47 < Machine Aided Translation 50/50 (NEW) < Plain Language 53/53 < Universal Translator 61/61 < Telepathic 70/70 < Habitat Creoles 76/80 (NEW) < Xenosemiotic 82/90

