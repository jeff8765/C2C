# Writes ..\ai_tag_coverage.tsv: one row per building XML tag that is used by at least one building (tag_usage.tsv,
# from count_tags.py) and has a game effect, with the AI's treatment in the live engine c2cbuild19b (= rebuilt19b).
# Line numbers: bare numbers = live CvCityAI.cpp (copy _work/src/live_CvCityAI.cpp); "City" = live CvCity.cpp;
# "PAI" = live CvPlayerAI.cpp. The hand classification below was made by reading those files; tags not listed fall
# back to tag_getters.tsv (getter use found in CvCityAI.cpp or not).
# Columns:
#   status   SCORED / PARTIAL / IGNORED / CONDITIONAL  (brief's scale)
#   bucket   where the value lands in the value cache (CalculateAllBuildingValues 12972-14463):
#            PRODUCTION / FOOD / GOLD / RESEARCH / CULTURE / ESPIONAGE / HAPPY / HEALTHY / DEFENSE / EXPERIENCE /
#            SPECIALIST / GOLDANDMAINTENANCE / WORLDWONDER = a threshold bucket (+ ANY unless noted);
#            ANY = only the no-threshold ANY bucket; gate = construct test; none
#   in_1649  what the tag does in the dominant call AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2) at 1649:
#            pass1 = can make the building score; tiebreak = adds only when a production value already exists
#            (BuildingValueCache::GetValue 4588-4602); gate; none
import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'ai_tag_coverage.tsv'))

SKIP = {'ArtDefineTag', 'Civilopedia', 'Description', 'Strategy', 'Help', 'MovieDefineTag', 'ConstructSound',
        'fVisibilityPriority', 'Button', 'Advisor', 'bForceOverwrite', 'iDCMAirbombMission', 'bDCMNukesOkay',
        'AndDependencyTypes'}

P = 'pass1'; T = 'tiebreak'; G = 'gate'; N = 'none'
C = {}
def c(tag, status, bucket, in1649, where, note, patch=''):
    C[tag] = (status, bucket, in1649, where, patch, note)

# ---- yields (production-relevant) -----------------------------------------------------------------------------
c('YieldChanges', 'SCORED', 'PRODUCTION/FOOD + ANY; commerce part -> GOLD/RESEARCH/CULTURE/ESPIONAGE by slider', P,
  '6356-6366 (x8 via City 10884-10896 getBaseYieldRateFromBuilding100); 14412-14426; 13879-13901; 14402',
  'The strongest lever: production part is the only thing that wins call 1649. Production boost x(1+boost/50) when the gain is large against the city (15783-15794).', 'r15 P7 (15786-15793: boost capped at 100, 64-bit)')
c('YieldPerPopChanges', 'SCORED', 'as YieldChanges', P, 'City 10884-10896 (YieldPerPopChange x pop) -> 6357',
  'Per-citizen yields counted at the current population only (no growth forecast).')
c('YieldModifiers', 'SCORED', 'PRODUCTION/FOOD + ANY; commerce part also 14529', P, '6368-6386 (iBaseRate x iMod / 12); 12704/12719/12730 filter',
  'Percent of the city base rate: weak in small cities, strong in big ones.')
c('PowerYieldModifiers', 'IGNORED', 'filter only', N, '12706, 12732 (filter); 6381-6384 reads the CITY power modifier, never this building\'s',
  'A building that adds yield% while powered gets no value for it; only passes the PRODUCTION filter.')
c('RiverPlotYieldChanges', 'SCORED', 'PRODUCTION/FOOD/commerce', P, '6345-6353 (x river plots x min(pop,10))', '')
c('TerrainYieldChanges', 'SCORED', 'PRODUCTION/FOOD/commerce', P, '6332-6344, 6349-6353 (x workable plots x min(pop,10))',
  'Not in the PRODUCTION filter (12726-12744): counted only if the building enters the cache for another reason (in practice most do).')
c('PlotYieldChanges', 'SCORED', 'PRODUCTION/FOOD/commerce', P, '6319-6331, 6349-6353', 'As TerrainYieldChanges (not in the filter).')
c('BonusYieldModifiers', 'CONDITIONAL', 'PRODUCTION/FOOD/commerce', P, '6370-6374 (only bonuses the city has); 14555; filter 12696',
  'Zero until the city has the resource.')
c('BonusYieldChanges', 'PARTIAL', 'commerce only', T, '14557 (commerce); filter 12697',
  'Food and production parts are never valued: AI_buildingYieldValue (6311-6388) does not read them.')
c('VicinityBonusYieldChanges', 'CONDITIONAL', 'PRODUCTION/FOOD/commerce', P, '6375-6377 (x8 with the vicinity bonus); 14558-14560', '')
c('GlobalYieldModifiers', 'PARTIAL', 'ANY', T, '15702-15727 (AI_getBuildingYieldValue)',
  'BUG: loops GET_PLAYER((PlayerTypes)iI).cities() with iI = the YIELD index (15706): sums cities of players 0/1/2, not the owner. Not in any filter; ANY only.')
c('AreaYieldModifiers', 'PARTIAL', 'ANY', T, '15704-15716', 'Same player-index bug as GlobalYieldModifiers.')
c('GlobalSeaPlotYieldChanges', 'IGNORED', 'none', N, 'not read in CvCityAI.cpp', '')
c('TechYieldChanges', 'SCORED', 'as YieldChanges (techs known)', P,
  'City 10884-10896 getBaseYieldRateFromBuilding100 -> CvTeam::getBuildingYieldTechChange (CvTeam.cpp 5687-5699, reads this building\'s TechYieldChanges100) -> 6356-6366',
  'CORRECTED 2026-12-13 (rebuilt20 work): the first audit version said IGNORED; the team helper reads the building\'s own tag.')
c('TechYieldModifiers', 'SCORED', 'as YieldModifiers (techs known)', P, '6369 CvTeam::getBuildingYieldTechModifier (CvTeam.cpp 5702-5714)', 'CORRECTED 2026-12-13 (was IGNORED).')
c('iFoodKept', 'PARTIAL', 'FOOD (+value/2 in ANY)', T, '14414 (raw % added to FOOD); 14012; 15698', 'Added as a raw percent; small.')

# ---- commerce -----------------------------------------------------------------------------------------------
c('CommerceChanges', 'SCORED', 'GOLD/RESEARCH/CULTURE/ESPIONAGE + ANY', T,
  '14465-14791 getBuildingCommerceValue (City 12180-12278 base x4); 14450-14454; 14428-14448',
  'Never pass1 in call 1649: commerce lands in the commerce buckets. Wins only in economy / gold / culture calls (2628, 2683, 3447, 3457, 1808, 2059, 3415).')
c('CommercePerPopChanges', 'SCORED', 'as CommerceChanges', T, 'City 12180-12278 (per pop) -> 14474', '')
c('CommerceChangeDoubleTimes', 'SCORED', 'as CommerceChanges', T, '14516-14518 (multiplier on the change)', '')
c('CommerceModifiers', 'SCORED', 'as CommerceChanges', T, '14569-14573 (x base rate / 15)', '')
c('GlobalCommerceModifiers', 'SCORED', 'as CommerceChanges', T, '14669 (x player rate / 8)', '')
c('SpecialistExtraCommerces', 'SCORED', 'as CommerceChanges', T, '14670', '')
c('StateReligionCommerces', 'CONDITIONAL', 'as CommerceChanges', T, '14676', 'Needs a state religion.')
c('BonusCommerceModifiers', 'CONDITIONAL', 'as CommerceChanges', T, '14573', 'Needs the resource.')
c('BonusCommercePercentChanges', 'CONDITIONAL', 'as CommerceChanges', T, 'City 12180-12278 -> 14474', 'Needs the resource.')
c('TechCommerceChanges', 'SCORED', 'as CommerceChanges', T, 'City 12270 (getTechCommerceChanges100) -> 14474', 'Only for techs already known.')
c('TechCommerceModifiers', 'SCORED', 'as CommerceModifiers (techs known)', T, '14569 CvTeam::getBuildingCommerceTechModifier (CvTeam.cpp 5732-5743, reads this building\'s TechCommerceModifiers)', 'CORRECTED 2026-12-13 (was IGNORED).')
c('GlobalBuildingExtraCommerces', 'SCORED', 'as CommerceChanges', T, '14474-14499',
  'Read since r18 A1 (amount x the owner\'s copies of the target). Before rebuilt18 the AI read none of it.', 'r18 A1/A2 (content\\r14\\ENGINE_R18.md)')
c('CommerceFlexibles', 'SCORED', 'ANY', T, '14745 (+40)', '')
c('GlobalReligionCommerce', 'CONDITIONAL', 'as CommerceChanges; passes every filter (12689)', T, '14678-14682', 'Needs the religion.')
c('GlobalCorporationCommerce', 'CONDITIONAL', 'as CommerceChanges; passes every filter (12689)', T, '14718-14722', '')
c('FoundsCorporation', 'SCORED', 'commerce; passes every filter (12689)', T, '14691', '')
c('iTradeRoutes', 'SCORED', 'all yields via tradeRouteValue; GOLD etc.', T, '14794-14867; 6314', 'Trade yields are commerce in practice, so no production pass1.')
c('iCoastalTradeRoutes', 'SCORED', 'as iTradeRoutes', T, '14832, 14848', '')
c('iGlobalTradeRoutes', 'SCORED', 'as iTradeRoutes', T, '14833, 14849', '')
c('iTradeRouteModifier', 'SCORED', 'as iTradeRoutes', T, '14837, 14851', '')
c('iForeignTradeRouteModifier', 'SCORED', 'as iTradeRoutes', T, '14840, 14854', '')
c('iWorldTradeRoutes', 'PARTIAL', 'uncached path only', N, '6494', '')
c('bForceAllTradeRoutes', 'SCORED', 'ANY', T, '14122-14133', '')

# ---- happiness / health ---------------------------------------------------------------------------------------
for t, w in (('iHappiness', 'City 8965-9119 getAdditionalHappinessByBuilding -> 13254-13488'),
             ('iAreaHappiness', '13438; City 8965-9119'), ('iGlobalHappiness', '13439; City 8965-9119'),
             ('iStateReligionHappiness', 'City 8965-9119'), ('BuildingHappinessChanges', '13449; City 8965-9119'),
             ('BonusHappinessChanges', 'City 8965-9119 (with the resource)'), ('TechHappinessChanges', 'City 8965-9119'),
             ('CommerceHappinesses', '13423; City 8965-9119'), ('iHappinessPercentPerPopulation', 'City 8965-9119'),
             ('bNoUnhappiness', '13401; City 8965-9119')):
    c(t, 'SCORED', 'HAPPY + ANY', T, w + '; happynessValue 15352-15415', 'HAPPY is in the economy flags; scores pass1 only in HAPPY calls (1659, 1738) and economy calls.')
c('iHappinessPercentPerPopulation', 'SCORED', 'HAPPY + ANY', T, 'City 8965-9119 -> 13254',
  'NOT in the HAPPY filter (12846-12856): a building whose only happiness is this tag is skipped by a HAPPY-only call unless something else pulls it into the cache.')
c('iWarWearinessModifier', 'SCORED', 'HAPPY + ANY', T, '13426-13434', '')
c('iGlobalWarWearinessModifier', 'SCORED', 'HAPPY + ANY', T, '13442', '')
c('iEnemyWarWearinessModifier', 'SCORED', 'ANY', T, '14097', '')
c('iHurryAngerModifier', 'SCORED', 'HAPPY', T, '13419', '')
for t, w in (('iHealth', 'City 9140-9263 getAdditionalHealthByBuilding -> 13170, 13490-13501'), ('iAreaHealth', '13498'),
             ('iGlobalHealth', '13499'), ('BonusHealthChanges', 'City 9140-9263'), ('TechHealthChanges', 'City 9140-9263'),
             ('iHealthPercentPerPopulation', 'City 9140-9263'), ('bNoUnhealthyPopulation', 'City 9140-9263'),
             ('bBuildingOnlyHealthy', 'City 9140-9263')):
    c(t, 'SCORED', 'HEALTHY + ANY', T, w + '; healthValue 15417-15469', 'HEALTHY calls 2001/2072/2079 and economy calls. A building that makes the city shrink from unhealth is skipped (13175).')

# ---- maintenance ----------------------------------------------------------------------------------------------
for t in ('iMaintenanceModifier', 'iGlobalMaintenanceModifier', 'iAreaMaintenanceModifier', 'iOtherAreaMaintenanceModifier',
          'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iCoastalDistanceMaintenanceModifier',
          'iConnectedCityMaintenanceModifier'):
    c(t, 'IGNORED', 'filter only (MAINTENANCE 12907-12919)', N,
      '12909-12916 filter; no accumulate into BUILDINGFOCUSINDEX_MAINTENANCE anywhere; iMaintenanceModifier only scales the building\'s OWN upkeep (13785-13809, 5521-5532)',
      'A negative modifier (cheaper upkeep for the city / empire) is worth 0. MAINTENANCE is in the economy flags but its bucket stays empty.')
c('iInflationModifier', 'IGNORED', 'none', N, 'not read', '')

# ---- production modifiers / hurry ------------------------------------------------------------------------------
c('iHurryCostModifier', 'IGNORED', 'filter only', N, '12734 (passes the PRODUCTION filter when < 0); no value', '2701 Horizons buildings carry it (mostly +, i.e. dearer to rush).')
c('iGlobalHurryModifier', 'SCORED', 'ANY', T, '14007', '')
c('iMilitaryProductionModifier', 'PARTIAL', 'ANY', T, '14030-14063; filter 12735', 'Passes the PRODUCTION filter but its value is ANY-only: cannot win call 1649.')
c('UnitCombatProdModifiers', 'PARTIAL', 'ANY', T, '14032-14035; filter 12739', 'As iMilitaryProductionModifier (/4).')
c('DomainProductionModifiers', 'PARTIAL', 'ANY; DOMAINSEA', T, '14112-14120, 13781-13783; filter 12738', '')
c('UnitProductionModifiers', 'PARTIAL', 'ANY', T, '14134-', '')
c('iSpaceProductionModifier', 'PARTIAL', 'ANY', T, '14064 (/5); filter 12736', '')
c('iGlobalSpaceProductionModifier', 'PARTIAL', 'ANY', T, '14065; filter 12737', '')
c('BuildingProductionModifiers', 'PARTIAL', 'ANY', T, '14205-14235',
  'Integer division 100 / (100 + iModifier) (14214-14235): any positive modifier rounds to "the building becomes free" - overvalued.')
c('GlobalBuildingProductionModifiers', 'PARTIAL', 'ANY', T, '14224-14240', 'Same integer-division overvaluation.')
c('GlobalBuildingCostModifiers', 'PARTIAL', 'ANY', T, '14245', '')
c('BonusProductionModifiers', 'CONDITIONAL', 'cost of THIS building', G, 'CvBuildingInfo 2506; used in production cost, not as a benefit', 'Makes the building cheaper with a resource; enters the score only through turns-to-build (4399).')
c('iWorkerSpeedModifier', 'SCORED', 'ANY', T, '14028', '')
c('iPopulationgrowthratepercentage', 'SCORED', 'ANY', T, '14167-14171', '')
c('iGlobalPopulationgrowthratepercentage', 'SCORED', 'ANY', T, '14176-14201', '')

# ---- great people / specialists -------------------------------------------------------------------------------
c('iGreatPeopleRateChange', 'PARTIAL', 'ANY', T, '14073', 'ANY only: a GP building never wins a focus call (1019 Horizons buildings).')
c('GreatPeopleUnitType', 'PARTIAL', 'ANY', T, '14068-14071 (+1)', '"XXX improve this for diversity" - flat +1.')
c('iGreatPeopleRateModifier', 'PARTIAL', 'ANY', T, '13990-14003', 'Negative for a limited wonder in a city with GP rate < 10.')
c('iGlobalGreatPeopleRateModifier', 'SCORED', 'ANY', T, '14005', '')
c('iGreatGeneralRateModifier', 'IGNORED', 'none', N, 'not read', '')
c('iDomesticGreatGeneralRateModifier', 'SCORED', 'ANY', T, '13935-13937', '')
c('SpecialistCounts', 'PARTIAL', 'SPECIALIST + ANY', T, '13811-13863; filter 12923',
  'SPECIALIST is not in the AI economy flags (996-1031); only with a great-people emphasis.')
c('FreeSpecialistCounts', 'SCORED', 'ANY', T, '14099-14105 (AI_specialistValue / 50)', '')
c('iFreeSpecialist', 'SCORED', 'yields of the free specialist -> every bucket; passes every filter (12677)', P, '13235-13242 (aiFreeSpecialistYield) -> 6357', '')
c('iAreaFreeSpecialist', 'SCORED', 'ANY; passes every filter', T, '14026', '')
c('iGlobalFreeSpecialist', 'SCORED', 'ANY; passes every filter', T, '14027', '')
c('ImprovementFreeSpecialists', 'SCORED', 'ANY', T, '14107-14110', '')
c('TechSpecialistChanges', 'IGNORED', 'filter only (SPECIALIST)', N, '12926', '')
c('SpecialistYieldChanges', 'SCORED', 'ANY', T, '15729-15732 (x total pop / 5)', '')
c('SpecialistCommerceChanges', 'SCORED', 'ANY', T, '15814-15817', '')
c('LocalSpecialistYieldChanges', 'IGNORED', 'none', N, 'not read in CvCityAI.cpp', 'Round 3 recommends this tag for megacities; the AI sees none of it.')
c('LocalSpecialistCommerceChanges', 'IGNORED', 'none', N, 'not read in CvCityAI.cpp', '')

# ---- properties ------------------------------------------------------------------------------------------------
c('PropertyManipulators', 'PARTIAL', 'EXPERIENCE + ANY (sic); passes every filter (12677-12684)', T,
  'buildingPropertiesValue 14870-14923 (CONSTANT sources only), getPropertySourceValue 14934-14991; 13570-13577',
  'Only PROPERTYSOURCE_CONSTANT is read (property_usage.tsv: all building sources are CONSTANT, so nothing is lost there). Education (AIWeight 50, range 2,000,000) and tourism (AIWeight 1) score about 1 for any source (property_ai_value.tsv); crime/disease/flammability score well. Value goes to the EXPERIENCE bucket, which is not in the economy flags.')
c('Properties', 'PARTIAL', 'as PropertyManipulators', T, '14907-14923', 'Static flammability on 371 core / 90 Horizons buildings: a cost the AI sees.')
c('PropertiesAllCities', 'IGNORED', 'none', N, 'not read in CvCityAI.cpp', '')
c('PrereqMinProperties', 'CONDITIONAL', 'gate', G, 'canConstruct', '')
c('PrereqMaxProperties', 'CONDITIONAL', 'gate', G, 'canConstruct', '')
c('PropertySpawnUnit', 'IGNORED', 'none', N, 'not read', '')
c('PropertySpawnProperty', 'IGNORED', 'none', N, 'not read', '')
c('iInvestigation', 'PARTIAL', 'EXPERIENCE + ANY', T, '13564-13568',
  'The INVESTIGATION call (15575, bit 19) gets 0 from the cache: GetValue loops bits 0-17 only (4567, NUM_REAL 18 at line 60).')
c('iInsidiousness', 'IGNORED', 'uncached path only', N, '4991', '')

# ---- defence / military / experience ---------------------------------------------------------------------------
for t, w in (('iDefense', '13270'), ('iBombardDefense', '13319'), ('iAllCityDefense', '13366'), ('iLineOfSight', '13284'),
             ('iAdjacentDamagePercent', '13304'), ('bProtectedCulture', '13307'), ('iOccupationTimeModifier', '13308'),
             ('iNoEntryDefenseLevel', '13310-13312'), ('iNumUnitFullHeal', '13314-13316'), ('iLocalDynamicDefense', '13323'),
             ('iLocalCaptureProbabilityModifier', '13335'), ('iLocalCaptureResistanceModifier', '13336'),
             ('iRiverDefensePenalty', '13337'), ('iLocalRepel', '13338'), ('iMinDefense', '13339'),
             ('iBuildingDefenseRecoverySpeedModifier', '13340'), ('iCityDefenseRecoverySpeedModifier', '13341'),
             ('iNationalCaptureResistanceModifier', '13343'), ('UnitCombatRepelModifiers', '13350'),
             ('UnitCombatRepelAgainstModifiers', '13351'), ('UnitCombatDefenseAgainstModifiers', '13352'),
             ('MayDamageAttackingUnitCombatTypes', '13353'), ('iDamageAttackerChance', '13355-13360'),
             ('iDamageToAttacker', '13355-13360'), ('bDamageAllAttackers', '13358'), ('UnitCombatExtraStrengths', '13286'),
             ('bZoneOfControl', '13282'), ('bBorderObstacle', '13369'), ('iAirModifier', '14016-14022'),
             ('iNukeModifier', '14025'), ('iAirlift', '14014'), ('iAirUnitCapacity', '14024')):
    c(t, 'SCORED', 'DEFENSE + ANY' if int(w.split('-')[0]) < 13400 else 'ANY', T, w,
      'DEFENSE is not in the economy flags; scored in danger / defence calls.' if int(w.split('-')[0]) < 13400 else '')
c('bNukeImmune', 'IGNORED', 'filter only (DEFENSE)', N, '12810 (filter); nothing in the defence block 13262-13377', '1055 Horizons buildings (markers mostly).')
c('bNeverCapture', 'IGNORED', 'filter only (DEFENSE)', N, '12809', '')
c('iConquestProb', 'IGNORED', 'none', N, 'not read', '')
c('iEspionageDefense', 'SCORED', 'ESPIONAGE + ANY', T, '13379 (/8); filter 12935', '')
c('iExperience', 'SCORED', 'EXPERIENCE + ANY', T, '13505-13756 (13505, 13761)', 'EXPERIENCE is not in the economy flags (calls 2303).')
c('iGlobalExperience', 'SCORED', 'ANY', T, '14008', '')
c('UnitCombatFreeExperiences', 'SCORED', 'EXPERIENCE + ANY', T, '13507, 13770', '')
c('DomainFreeExperiences', 'SCORED', 'EXPERIENCE/DOMAINSEA + ANY', T, '13535, 13779-13783', '')
c('FreePromoTypes', 'SCORED', 'EXPERIENCE + ANY', T, '13539-13551 (AI_promotionValue)', '')
c('bApplyFreePromotionOnMove', 'SCORED', 'EXPERIENCE', T, '13551', '')
c('UnitCombatRetrainTypes', 'SCORED', 'EXPERIENCE', T, '13517, 13772', '')
c('iNationalCaptureProbabilityModifier', 'SCORED', 'EXPERIENCE', T, '13562', '')
c('HealUnitCombatTypes', 'SCORED', 'ANY', T, '14077-14079', '')
c('iHealRateChange', 'SCORED', 'ANY', T, '14081', '')
c('AidRateChanges', 'SCORED', 'ANY', T, '14082-14084', '')
c('BonusAidModifiers', 'CONDITIONAL', 'ANY', T, '14086-14091', '')
c('iFrontSupportPercentModifier', 'CONDITIONAL', 'DEFENSE (Strength in Numbers option)', T, '13328', '')
for t in ('iShortRangeSupportPercentModifier', 'iMediumRangeSupportPercentModifier', 'iLongRangeSupportPercentModifier', 'iFlankSupportPercentModifier'):
    c(t, 'CONDITIONAL', 'DEFENSE (option)', T, '13329-13332', '')
c('BonusDefenseChanges', 'CONDITIONAL', 'DEFENSE', T, '13276', '')
c('iUnitUpgradePriceModifier', 'IGNORED', 'none', N, 'not read', '')
c('iPillageGoldModifier', 'IGNORED', 'none', N, 'not read', '')

# ---- free things / misc ANY -----------------------------------------------------------------------------------
c('ExtraFreeBonuses', 'SCORED', 'ANY (+ EXPERIENCE when it enables units 13589-13660)', T, '13963-13975 (AI_bonusVal x cities)', 'Strong when the bonus is new to the empire.')
c('FreeBuilding', 'SCORED', 'added in the scorer', T, '4252-4258 (AI_buildingValue x cities without it)', 'Uses AI_buildingValue (with flavour) of the free building.')
c('FreeAreaBuilding', 'SCORED', 'added in the scorer', T, '4336-4350', '')
c('NewCityFree', 'IGNORED', 'none', N, 'not read in CvCityAI.cpp', '')
c('iFreeTechs', 'SCORED', 'ANY', T, '14096 (x80)', '')
c('FreeSpecialTech', 'IGNORED', 'none', N, 'not read', '')
c('iGlobalPopulationChange', 'SCORED', 'ANY', T, '14095', '')
c('iPopulationChange', 'PARTIAL', 'uncached path only', N, '5823-5838 (uncached); absent from the cache', '')
c('FreeTraitTypes', 'SCORED', 'ANY', T, '13906-13921', '')
c('bGovernmentCenter', 'SCORED', 'ANY', T, '13954', '')
c('bMapCentering', 'SCORED', 'ANY', T, '13958 (+1)', '')
c('CivicOption', 'SCORED', 'ANY', T, '13977-13987 (AI_civicValue / 10)', '')
c('ReligionChanges', 'CONDITIONAL', 'ANY; building SKIPPED without the holy city', T, '14436-14442; 13192-13200 skip', '')
c('DiploVoteType', 'SCORED', 'ANY', T, '14375-14400, 14444 (+100)', '')
c('VictoryThresholds', 'PARTIAL', 'uncached path only', N, '6474', 'Destiny stations carry no VictoryPrereq by design; the threshold value is not in the cache.')
c('Flavors', 'IGNORED', 'not in the production choice', N, '4643-4672 (AI_buildingValue only); 14459 comment; 13914-13921 (trait flavours)',
  'Flavour is added only in AI_buildingValue (free buildings, tech and civic value), never in AI_buildingValueThreshold used by AI_chooseBuilding.')
c('iAIWeight', 'PARTIAL', 'ANY', T, '14456-14460 (AI players only)', 'ANY only: it never makes a building win a focus call; it adds once some focus value exists or in the general call 3587.')
c('iAsset', 'IGNORED', 'none', N, 'not read by building choice', 'Power-graph / score only.')
c('iPower', 'IGNORED', 'none', N, 'not read by building choice', '')
c('bPower', 'CONDITIONAL', 'yields of all buckets; passes every filter (12685)', P, '6381-6384 (only if the city is not yet powered)', '')
c('PowerBonus', 'CONDITIONAL', 'as bPower', P, '6381-6384, 12685', '')
c('bProvidesFreshWater', 'SCORED', 'HEALTHY/ANY', T, '14279-14285', '')
c('iWorkableRadius', 'IGNORED', 'none', N, 'not read', '')
c('iMaxPopulationAllowed', 'IGNORED', 'none', N, 'not read', '')
c('iMaxPopulationChange', 'IGNORED', 'none', N, 'not read', '')
c('iAnarchyModifier', 'SCORED', 'ANY', T, '14006', '')
c('iGoldenAgeModifier', 'IGNORED', 'none', N, 'not read', '')
c('bGoldenAge', 'IGNORED', 'none', N, 'not read in CvCityAI.cpp', '')
c('iRevIdxLocal', 'CONDITIONAL', 'HAPPY (Revolution option)', T, '13456-13468', 'Revolution option is off in the player\'s games.')
c('iRevIdxNational', 'CONDITIONAL', 'HAPPY (option)', T, '13470-13472', '')
c('iRevIdxDistanceModifier', 'CONDITIONAL', 'HAPPY (option)', T, '13474-13481', '')
c('bAllowsNukes', 'PARTIAL', 'uncached only', N, '6407', '')
c('bCapital', 'IGNORED', 'Palace skipped from the cache', N, '13166', '')
c('Hurrys', 'SCORED', 'ANY', T, '13928', '')
c('iNukeExplosionRand', 'IGNORED', 'none', N, 'not read', '')
c('bTeamShare', 'IGNORED', 'none', N, 'not read', '')
c('bNoEnemyPillagingIncome', 'IGNORED', 'none', N, 'not read', '')
c('bForceTeamVoteEligible', 'IGNORED', 'none', N, 'not read', '')
c('bQuarantine', 'IGNORED', 'none', N, 'not read', '')
c('ObsoleteTech', 'IGNORED', 'none', N, 'not read by building valuation', 'A building about to go obsolete is valued as if permanent.')
c('ObsoletesToBuilding', 'IGNORED', 'none', N, 'not read', '')
c('iExtraPlayerInstances', 'SCORED', 'limit', G, '4155', '')

# ---- replacement / prerequisites / gates -----------------------------------------------------------------------
c('ReplacementBuildings', 'CONDITIONAL', 'skip + subtraction', G,
  '13182-13190 (skipped while any replacement is constructible); 4270-4285 (value of replaced buildings subtracted)',
  'A building with a buildable replacement is never chosen; 430 Horizons buildings carry the tag.')
c('PrereqInCityBuildings', 'CONDITIONAL', 'gate + "enables" bonus', G, '4290-4333 (half the enabled building\'s value), 13124-13135 via hzGetDependents',
  'Gate for this building; the prerequisite gets half the value of what it enables.', 'r15 P1 (hzGetDependents, 4306-4307, 13120-13121; performance only)')
c('PrereqOrBuildings', 'CONDITIONAL', 'gate + "enables" bonus', G, '13130 (isPrereqOrBuilding), 4290-4333', '', 'r15 P1')
c('PrereqNotInCityBuildings', 'CONDITIONAL', 'gate', G, 'canConstruct', '')
c('PrereqAmountBuildings', 'CONDITIONAL', 'gate', G, 'canConstruct; 4240 (automated production skips them)',
  'Capstones need N thread buildings in the empire; the AI has no plan to reach N (no value for the Nth copy).')
c('ConstructCondition', 'CONDITIONAL', 'gate + "enables"', G, 'canConstruct; 13132 (evaluateChange: enabling counted)', '')
for t in ('PrereqTech', 'TechTypes', 'Bonus', 'PrereqBonuses', 'PrereqOrHeritage', 'PrereqVicinityBonuses',
          'PrereqRawVicinityBonuses', 'VicinityBonus', 'RawVicinityBonus', 'PrereqOrTerrain', 'PrereqAndTerrain',
          'PrereqOrFeature', 'PrereqOrImprovement', 'PrereqReligion', 'PrereqCorporation', 'StateReligion',
          'bNeedStateReligionInCity', 'PrereqOrCivics', 'PrereqAndCivics', 'bRequiresActiveCivics', 'bPrereqPower',
          'iPrereqPopulation', 'bWater', 'bRiver', 'bFreshWater', 'iMinAreaSize', 'iMinLatitude', 'iMaxLatitude',
          'PrereqCultureLevel', 'iCitiesPrereq', 'iTeamsPrereq', 'iLevelPrereq', 'PrereqGameOption', 'NotGameOption',
          'FreeStartEra', 'MaxStartEra', 'MapCategoryTypes', 'EnabledCivilizationTypes', 'VictoryPrereq',
          'bForceNoPrereqScaling', 'bPrereqWar', 'SpecialBuildingType', 'bOrbital', 'bOrbitalInfrastructure',
          'bNoHolyCity', 'bCenterInCity', 'HolyCity', 'ReligionType', 'PrereqAnyoneBuilding', 'iObsoletePopulation',
          'ExtendsBuilding', 'ProductionContinueBuilding'):
    C.setdefault(t, ('CONDITIONAL', 'gate', G, 'canConstruct (4238); not a value', '', ''))
C['Bonus'] = ('CONDITIONAL', 'gate', G, 'canConstruct; not a value', '',
              'Bonus-gated buildings are invisible until the resource is connected; the AI\'s resource trade / worker value does not count the buildings a resource would unlock (no hook in AI_bonusVal for buildings) - UNVERIFIED in detail.')
C['iPrereqPopulation'] = ('CONDITIONAL', 'gate (continuous)', G, 'canConstruct', '', 'canConstruct ignores population change for a turn (stale cache, PRIMER_R11 8.2).')
C['bPrereqPower'] = ('CONDITIONAL', 'gate', G, 'canConstruct', '', '290 Horizons buildings need power: a city without power never sees them.')
for t in ('iMaxGlobalInstances', 'iMaxTeamInstances', 'iMaxPlayerInstances', 'bNoLimit'):
    C[t] = ('CONDITIONAL', 'limited-wonder rules', G,
            '4221-4234 (limited wonders only in calls with flags 0 / WONDEROK / WORLDWONDER); 13258-13261 (+10 WORLDWONDER only in production rank <= 3); 15752, 15774, 15839 (value negated outside the top 3 + limit ranks); 4363-4377 (random bonus, rank <= min(3,(cities+2)/3))',
            '', 'Wonders never compete in call 1649; national wonders score 0 in WORLDWONDER calls (index 14 is world wonders only).')
C['iCost'] = ('SCORED', 'denominator', G, '4399 (value x 100 / (turns + 3)); 12651 (cost <= 0: never chosen)', '', '')
for t in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'):
    C[t] = ('SCORED', 'denominator (via production cost)', G, 'turns to build in 4399', '', '')
C['bAutoBuild'] = ('CONDITIONAL', 'never chosen', G, '12651', '', '')
C['GreatPeopleUnitType'] = C['GreatPeopleUnitType']

def main():
    usage = {}
    with open(os.path.join(HERE, 'tag_usage.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            usage[r['tag']] = (int(r['n_core']), int(r['n_futurebuildings']), int(r['n_horizons']))
    getters = {}
    with open(os.path.join(HERE, 'tag_getters.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            getters[r['tag']] = r
    rows = []
    for tag, (nc, nf, nh) in usage.items():
        if tag in SKIP:
            continue
        if tag in C:
            st, b, p1, w, patch, note = C[tag]
        else:
            g = getters.get(tag)
            if g and g['cityai_lines']:
                st, b, p1, w, patch, note = ('PARTIAL', '?', T, g['cityai_lines'], '', 'auto: getter used in CvCityAI.cpp; not hand-checked')
            else:
                st, b, p1, w, patch, note = ('IGNORED', 'none', N, 'no getter use found in CvCityAI.cpp (tag_getters.tsv)', '', 'auto')
        rows.append([tag, st, b, p1, w, patch, nc, nf, nh, note])
    # special rows (mechanics, not single tags)
    rows += [
        ['[PROPERTY focus call]', 'IGNORED', 'bit 18 outside GetValue loop', N, '15154 -> 4244-4248 -> 4553-4618 (loop i < 18, line 60); value stored in EXPERIENCE 13570-13577',
         '', '', '', '', 'AI_chooseBuilding(BUILDINGFOCUS_PROPERTY, 4, ...) from AI_choosePropertyControlUnit returns 0 for every building from the cache (threshold 4 never reached): the "property control building" branch cannot fire except through FreeBuilding / enables. The uncached path (6213-6218) would have worked.'],
        ['[INVESTIGATION focus call]', 'IGNORED', 'bit 19 outside GetValue loop', N, '15575; 13564-13568; 4567', '', '', '', '', 'Same defect for crime-investigation buildings.'],
        ['[MAINTENANCE focus]', 'IGNORED', 'empty bucket', N, 'BUILDINGFOCUSINDEX_MAINTENANCE never accumulated (grep: only 13809 GOLDANDMAINTENANCE = upkeep cost)', '', '', '', '', 'Economy flags include MAINTENANCE (996-1031) but no building ever scores in it.'],
        ['[Python-only effects]', 'IGNORED', 'none', N, 'value = XML tags only', '', '', '', '',
         'Effects applied by Python (HzCrescendo, HzVoyages, HzSunward, HzWorldwright markers, onBuildingBuilt) are invisible; markers are iCost -1 (never chosen, 12651) - see building_visibility.tsv NOT_CHOSEN/NONE.'],
        ['[Limited wonders in call 1649]', 'IGNORED', 'excluded', N, '4221-4234', '', '', '', '', 'Bench T12 (content\\r14\\BENCH_R14.md): 97% of value lines are production calls; no call that scores limited wonders was seen.'],
    ]
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['tag', 'status', 'bucket', 'in_1649', 'where', 'patch', 'n_core', 'n_futurebuildings', 'n_horizons', 'note'])
        w.writerows(rows)
    from collections import Counter
    cnt = Counter(r[1] for r in rows if not r[0].startswith('['))
    wt = Counter()
    for r in rows:
        if not r[0].startswith('['):
            wt[r[1]] += r[8]
    print('rows', len(rows), dict(cnt))
    print('horizons building-uses by status', dict(wt))
    p1 = Counter(r[3] for r in rows if not r[0].startswith('['))
    print('in_1649', dict(p1))

main()
