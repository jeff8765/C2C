# -*- coding: utf-8 -*-
"""Adds the revision-3 fact assertions to pd_check.py (run once from _work): python review/apply_check_rev3.py"""
import io
p = 'pd_check.py'
s = io.open(p, encoding='utf-8').read()
anchor = "# ================================================================== report\n"
assert s.count(anchor) == 1
assert 'revision 3 additions' not in s
new = r'''# ---- revision 3 additions
BODY = dict((n_, b_) for n_, t_, b_ in PB.PAGES)
# megastructure ladder: who needs resources, and where they come from
on = bld('DEEP_SPACE_ONEILL_CYLINDER')
eq(lst(on, 'PrereqInCityBuildings'), ['BUILDING_EFFECT_CISLUNAR_ECONOMY', 'BUILDING_SPACE_COLONY_DEEP_SPACE'], "O'Neill in-city prereqs")
chk(on.get('Bonus') in (None, 'NONE') and on.el('ConstructCondition') is None and on.el('PrereqBonuses') is None, "the O'Neill Cylinder needs no resource")
eq(lst(mk, 'PrereqInCityBuildings'), ['BUILDING_DEEP_SPACE_BISHOP_RING'], 'McKendree in-city prereq')
PROV = collections.defaultdict(list)
for r_ in rows:
    if r_['live']:
        for b_ in free_bonuses(r_['e']) + ([r_['e'].get('FreeBonus')] if r_['e'].get('FreeBonus') not in (None, 'NONE') else []):
            PROV[b_].append(r_)
ladder_bonuses = set([br.get('Bonus'), mk.get('Bonus')]) | set(re.findall(r'BONUS_[A-Z0-9_]+', etree.tostring(br.el('ConstructCondition'), encoding='unicode')))
ladder_bonuses |= set(lst(mk, 'PrereqBonuses'))
ladder_bonuses.discard(None)
chk(len(ladder_bonuses) >= 5, 'ladder resources found (%s)' % sorted(ladder_bonuses))
solar_only = [b_ for b_ in ladder_bonuses if PROV[b_] and all(r_['cats'] == ['MAPCATEGORY_SOLAR_SYSTEM'] for r_ in PROV[b_])]
chk(all(any(r_['cats'] == ['MAPCATEGORY_SOLAR_SYSTEM'] for r_ in PROV[b_]) for b_ in ladder_bonuses) and len(solar_only) * 2 > len(ladder_bonuses),
    'every ladder resource has a deep-space maker and most have no other (%d of %d)' % (len(solar_only), len(ladder_bonuses)))
chk(any(r_['cats'] != ['MAPCATEGORY_SOLAR_SYSTEM'] for r_ in PROV['BONUS_NANOTUBES']), 'Nanotubes are also made outside deep space ("mostly")')
# leaving Earth: the orbit ring and who can cross it
eq(TERR['TERRAIN_ORBIT'].get('bImpassable'), '1', 'Orbit terrain is impassable')
chk('K_ORBIT' in SOL_SCRIPT and 'elif d <= self.rOrbit:' in SOL_SCRIPT, 'the orbit ring lies between the ocean rim and cislunar space')
for u in ('UNIT_CISLUNARSETTLER', 'UNIT_LUNARSETTLER', 'UNIT_PLANETARYSETTLER', 'UNIT_ONEILLSETTLER', 'UNIT_SOLARSAIL_WORKER', 'UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER',
          'UNIT_CONSTRUCTION_SHIP'):
    e_ = S_[u]
    chk(e_.get('bCanMoveAllTerrain') == '1' and e_.get('bCanMoveImpassable') == '1' and e_.get('Domain') == 'DOMAIN_LAND',
        u + ' crosses water and impassable terrain')
    chk(set(['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR']) <= set(e_.list('MapCategoryTypes')), u + ' may enter Earth and cislunar plots')
chk('BUILDING_SPACE_STATION' in S_['UNIT_CISLUNARSETTLER'].list('PrereqOrBuildings') and cats(BYT['BUILDING_SPACE_STATION']['e']) == ['EARTH'],
    'settlers can be trained on Earth (Space Station)')
chk('BUILDING_EFFECT_LAUNCH_SITE' in S_['UNIT_MAGSAIL_WORKER'].list('PrereqOrBuildings') and cats(BYT['BUILDING_EFFECT_LAUNCH_SITE']['e']) == ['EARTH'],
    'worker ships can be trained on Earth (launch site)')
DLL_UNIT = os.path.join(S, 'mapfix', 'c2c_src', 'at_2024_09', 'CvUnit.cpp')
if os.path.isfile(DLL_UNIT):
    du = open(DLL_UNIT, encoding='utf-8', errors='replace').read()
    chk('if (!bValid && !canMoveImpassable())' in du and 'pPlot->isWater() && !canMoveAllTerrain()' in du, 'DLL: impassable plots and water stop units without those flags')
# Titan shore buildings
kp = bld('FB5_KRAKEN_MARE_PORT')
sp = bld('FB5_TITAN_SHORELINE_PROMENADE')
eq(terr_gate(kp), ['TERRAIN_METHANE_OCEAN'], 'Kraken Mare Port needs a methane sea')
eq(terr_gate(sp), ['TERRAIN_METHANE_OCEAN'], 'Shoreline Promenade needs a methane sea')
eq(lst(sp, 'PrereqInCityBuildings'), ['BUILDING_FB5_KRAKEN_MARE_PORT'], 'Shoreline Promenade needs the Port')
eq(kp.get('iTradeRoutes'), '2', 'Kraken Mare Port trade routes')
eq(cats(kp) + cats(sp), ['TITANIC', 'TITANIC'], 'both are Titan buildings')
chk('"TERRAIN_METHANE_OCEAN"' in SOL_SCRIPT and 'METHANE_SEAS' in SOL_SCRIPT and re.search(r'^MAX_METHANE = [23]$', SOL_SCRIPT, re.M), 'the map gives Titan a few small methane seas')
# setup advice: Time and Scientific
eq(VICT['VICTORY_TIME'].get('bEndScore'), '1', 'Time victory ends the game by score')
DLL_GAME = os.path.join(S, 'mapfix', 'c2c_src', 'at_2024_09', 'CvGame.cpp')
if os.path.isfile(DLL_GAME):
    dg = open(DLL_GAME, encoding='utf-8', errors='replace').read()
    chk('isEndScore() || GC.getVictoryInfo((VictoryTypes)iI).isTotalVictory()))' in dg and 'setMaxTurns(getEstimateEndTurn() - getGameTurn());' in dg,
        'DLL: a turn limit is set only when Time or Mastery is enabled')
ag = bld('ASCENSION_GATE')
eq(ag.get('VictoryPrereq'), 'VICTORY_SCIENTIFIC', 'Ascension Gate belongs to the Scientific victory')
sci = [r_['t'] for r_ in rows if r_['e'].el('VictoryThresholds') is not None and 'VICTORY_SCIENTIFIC' in etree.tostring(r_['e'].el('VictoryThresholds'), encoding='unicode')]
eq(sci, ['BUILDING_ASCENSION_GATE'], 'the Scientific victory is decided by the Ascension Gate alone')
sv = VICT['VICTORY_SCIENTIFIC']
chk(all(sv.get(k) in (None, '0', 'NONE') for k in ('bTargetScore', 'bEndScore', 'bConquest', 'bDiploVote', 'iPopulationPercentLead', 'iLandPercent', 'iReligionPercent',
                                                   'CityCulture', 'iNumCultureCities', 'iTotalCultureRatio')), 'Scientific victory has no other condition')
dead_need = [b_ for b_ in amount(ag) if not BYT[b_]['live']]
chk(len(dead_need) >= 1, 'the Ascension Gate needs buildings that cannot be built (%s)' % dead_need)
for b_ in dead_need:
    td_ = techs.get(BYT[b_]['pt'], {})
    chk(not td_.get('enabled'), '%s sits on a disabled technology (%s)' % (b_, BYT[b_]['pt']))
    chk(not any(b_ in lst(r_['e'], 'FreeBuilding') or r_['e'].get('FreeBuilding') == b_ for r_ in rows if r_['live']), '%s is not handed out free by a live building' % b_)
if dead_need:
    NOTES.append('Scientific victory is unwinnable in the live XML: BUILDING_ASCENSION_GATE needs %s (reported to the coordinator)' % ', '.join(dead_need))
# map size and the coordinator's staleness test for the Sol 12 page (tools/apply_sol12.py --if-stale)
std = [(int(a_), int(b_)) for ws_, num_, a_, b_ in GRIDS if ws_ == 'STANDARD'][0]
ratio_std = 16.0 * std[0] * std[1] / (16 * int(WORLD['WORLDSIZE_STANDARD'].get('iGridWidth')) * int(WORLD['WORLDSIZE_STANDARD'].get('iGridHeight')))
chk(3.5 <= ratio_std < 4.0, 'a Standard Sol map has nearly four times the plots of an ordinary Standard map (%.2f)' % ratio_std)
b12 = BODY['SOL_MAP']
chk(all(w_ in b12 for w_ in ('Uranus', 'Neptune', 'Triton', 'Umbriel')) and 'dice' not in b12 and 'no space features' not in b12,
    'Sol 12 passes the staleness test of tools/apply_sol12.py --if-stale (the coordinator leaves the page alone)')
chk('"Sol body terrain"' in SOL_SCRIPT and 'quota(mix, len(lPlots))' in SOL_SCRIPT, 'body terrain: fixed shares, random pattern')
for ft_, terr_ in (('FEATURE_ASTEROIDS', 'TERRAIN_INNER_SOLAR_SYSTEM'), ('FEATURE_PLANETARY_RING', 'TERRAIN_OUTER_SOLAR_SYSTEM'), ('FEATURE_SMALL_MOON', 'TERRAIN_OUTER_SOLAR_SYSTEM'),
                   ('FEATURE_OORT_CLOUD', 'TERRAIN_TRANSNEPTUNIAN_SPACE'), ('FEATURE_SEDNOID', 'TERRAIN_TRANSNEPTUNIAN_SPACE'), ('FEATURE_CRATER_SMALL', 'TERRAIN_LUNAR_REGOLITH')):
    fe_ = FEAT.get(ft_)
    chk(fe_ is not None and terr_ in etree.tostring(fe_.el('TerrainBooleans'), encoding='unicode'), '%s may stand on %s, where the script puts it' % (ft_, terr_))
# Mars: the terrains no city can stand on never become foundable on this map (no water, no rivers off Earth)
for t_ in ('MARTIAN_ICE', 'MARTIAN_DESERT', 'MARTIAN_DUNES'):
    chk(TERR['TERRAIN_' + t_].get('bFoundCoast') == '1' or TERR['TERRAIN_' + t_].get('bFoundFreshWater') == '1', 'TERRAIN_%s is foundable only beside water' % t_)
chk('setNOfRiver(False' in SOL_SCRIPT and 'for i in geo.earthPlots:' in SOL_SCRIPT, 'no rivers or lakes outside Earth, so those Martian terrains stay closed')

'''
s = s.replace(anchor, new + anchor)
# feature infos are needed by the new assertions
load_anchor = "MISS = load([os.path.join(P2K, 'P2K_CIV4MissionInfos.xml')], 'MissionInfo')\n"
assert s.count(load_anchor) == 1
s = s.replace(load_anchor, load_anchor + "FEAT = load([os.path.join(M.XML, 'Terrain', 'CIV4FeatureInfos.xml'), os.path.join(P2K, 'P2K_CIV4FeatureInfos.xml')], 'FeatureInfo')\n")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('pd_check.py patched (rev3)')
