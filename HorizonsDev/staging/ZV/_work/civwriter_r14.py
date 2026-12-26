# -*- coding: ascii -*-
"""Shared writer + checks for the round-14 civic batches ZV / ZW / ZX (r14-civics). Shape taken from round 11's
staging\\ID\\_work\\gen_id.py and staging\\IE\\_work\\gen_ie.py (their staged XML is the model); nothing here holds a name,
number or text - those live in each batch's gen_<b>.py table.

write(batch, folder, civics, extra_text=())  checks, then writes
    <folder>\\Modules\\Horizons\\Horizons_<B>_CIV4CivicInfos.xml
    <folder>\\XML\\GameText\\Modules\\Horizons\\Horizons_<B>_CIV4GameText.xml
    <folder>\\_work\\art_<B>.tsv        (one icon request per civic)
    <folder>\\_work\\table_<B>.txt      (short table)
A civic entry (dict): key, option (category without CIVICOPTION_), name, tech, upkeep (LOW..EXTREME), anarchy, ai (iAIWeight,
optional), eff [(tag, value)], conv [(tag, value)] (category conventions, not design lines), flav [(FLAVOR, n)],
pedia, strategy, icon (subject, brief).
"""
import os, re, sys, glob, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_r14

ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iStateReligionGreatPeopleRateModifier',
         'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iExtraHealth', 'iFreeExperience',
         'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier', 'iMilitaryProductionModifier',
         'iFreeUnitUpkeepMilitaryPopPercent', 'iFreeUnitUpkeepCivilianPopPercent', 'iHappyPerMilitaryUnit', 'iMaxConscript',
         'iExpInBorderModifier', 'iLargestCityHappiness', 'iCivicHappiness', 'iWarWearinessModifier', 'iFreeSpecialist',
         'iTradeRoutes', 'bNoForeignTrade', 'bNoCorporations', 'bNoForeignCorporations', 'iCivicPercentAnger', 'bStateReligion',
         'bNoNonStateReligionSpread', 'iStateReligionHappiness', 'iNonStateReligionHappiness',
         'iStateReligionUnitProductionModifier', 'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience',
         'YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers',
         'SpecialistExtraCommerces', 'Hurrys', 'SpecialistValids', 'BuildingHappinessChanges', 'BuildingHealthChanges',
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iNationalCaptureProbabilityModifier',
         'iNationalCaptureResistanceModifier', 'iAttitudeShareMod', 'UnitCombatProductionModifiers',
         'BuildingProductionModifiers', 'iMilitaryUnitUpkeepMod', 'iCivilianUnitUpkeepMod', 'iForeignTradeRouteModifier',
         'UnitProductionModifiers', 'CivicAttitudeChanges',
         'iPopulationgrowthratepercentage', 'iExtraCityDefense', 'Flavors']
# tags allowed: ENGINE_FACTS_R7_CIVIC (a) whitelist (+ iExtraCityDefense, iMilitaryUnitUpkeepMod: read and applied,
# CvPlayer.cpp 18198 / 18270 per (2); both used by live civics - checked by the verifier against the live corpus)
YIELD3 = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers')
COMM4 = ('CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
PAIRS = {
    'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
    'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'iHealthChange'),
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
    'UnitProductionModifiers': ('UnitProductionModifier', 'UnitType', 'iProductionModifier'),
    'UnitCombatProductionModifiers': ('UnitCombatProductionModifier', 'UnitCombatType', 'iProductionModifier'),
    'SpecialistValids': ('SpecialistValid', 'SpecialistType', 'bValid'),
    'Hurrys': ('Hurry', 'HurryType', 'bHurry'),
    'Flavors': ('Flavor', 'FlavorType', 'iFlavor'),
}
UPKEEPS = ('LOW', 'MEDIUM', 'HIGH', 'EXTREME')


def xml_value(tag, v):
    if tag in YIELD3:
        assert len(v) == 3, tag
        return [('iYield', x) for x in v]
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    if tag == 'PropertyManipulators':
        return [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                    ('GameObjectType', 'GAMEOBJECT_CITY'), ('RelationType', 'RELATION_ASSOCIATED'),
                                    ('iAmountPerTurn', n)]) for p, n in v]
    if tag == 'ImprovementYieldChanges':
        return [('ImprovementYieldChange', [('ImprovementType', i), ('ImprovementYields', [('iYield', x) for x in y])])
                for i, y in v]
    if tag == 'CivicAttitudeChanges':
        return [('CivicAttitudeChange', [('CivicType', c), ('iAttitudeChange', n), ('Description', k)]) for c, n, k in v]
    assert isinstance(v, (int, str)), (tag, v)
    return v


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def civic_tags(e):
    t = 'CIVIC_HZ_' + e['key']
    d = [('CivicOptionType', 'CIVICOPTION_' + e['option']), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', e['tech']), ('iAnarchyLength', e['anarchy']), ('Upkeep', 'UPKEEP_' + e['upkeep'])]
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += list(e['eff']) + list(e.get('conv', []))
    if e.get('flav'):
        d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


# ------------------------------------------------------------------------------------------------ short forms
def short(tag, v):
    s = {'iCivicHappiness': '%+d happy', 'iLargestCityHappiness': '%+d happy in the largest cities',
         'iDistanceMaintenanceModifier': 'distance maint %+d', 'iNumCitiesMaintenanceModifier': 'city-count maint %+d',
         'iOtherAreaMaintenanceModifier': 'other-area maint %+d', 'iHomeAreaMaintenanceModifier': 'home-area maint %+d',
         'iCorporationMaintenanceModifier': 'corporation maint %+d',
         'iWarWearinessModifier': 'war weariness %+d', 'iMilitaryProductionModifier': 'military production %+d',
         'iGreatPeopleRateModifier': 'GP %+d', 'iGreatGeneralRateModifier': 'GG %+d', 'iFreeExperience': '%+d XP',
         'iCivicPercentAnger': 'anger %+d', 'iStateReligionHappiness': '%+d happy state religion',
         'iNonStateReligionHappiness': '%+d happy other religions', 'iExtraHealth': '%+d health',
         'iMaxConscript': 'draft %d', 'iForeignTradeRouteModifier': 'foreign routes %+d', 'iExpInBorderModifier': 'XP in borders %+d',
         'iNationalCaptureResistanceModifier': 'capture resistance %+d', 'iPopulationgrowthratepercentage': 'growth %+d',
         'iFreeUnitUpkeepMilitaryPopPercent': 'free mil upkeep %d', 'iFreeUnitUpkeepCivilianPopPercent': 'free civ upkeep %d',
         'iTradeRoutes': '%+d trade routes', 'iWorkerSpeedModifier': 'workers %+d', 'iAttitudeShareMod': 'shared attitude %+d',
         'iMilitaryUnitUpkeepMod': 'military unit upkeep %+d', 'iExtraCityDefense': 'city defence %+d',
         'iImprovementUpgradeRateModifier': 'improvement upgrades %+d', 'iStateReligionGreatPeopleRateModifier': 'state religion GP %+d'}
    if tag in s:
        return s[tag] % v
    if tag in YIELD3:
        return {'YieldModifiers': 'Y', 'CapitalYieldModifiers': 'capY', 'TradeYieldModifiers': 'trY'}[tag] + ' ' + '/'.join(map(str, v))
    if tag in COMM4:
        return {'CommerceModifiers': 'C', 'CapitalCommerceModifiers': 'capC', 'SpecialistExtraCommerces': 'per spec'}[tag] + \
            ' ' + '/'.join(map(str, v))
    if tag == 'PropertyManipulators':
        return ', '.join('%s %+d' % (p.replace('PROPERTY_', '').lower(), n) for p, n in v)
    if tag == 'ImprovementYieldChanges':
        return 'IY[%s]' % ' '.join('%s %s' % (i.replace('IMPROVEMENT_', ''), '/'.join(map(str, y))) for i, y in v)
    if tag == 'CivicAttitudeChanges':
        return 'attitude block (%d)' % len(v)
    if tag in PAIRS:
        return '%s[%s]' % ({'BuildingHappinessChanges': 'BH', 'BuildingHealthChanges': 'BHe', 'BuildingProductionModifiers': 'BP',
                             'UnitProductionModifiers': 'UP', 'UnitCombatProductionModifiers': 'UCP', 'SpecialistValids': 'SV',
                             'Hurrys': 'hurry'}.get(tag, tag),
                            ' '.join('%s %s' % (t.split('_', 1)[1], n) for t, n in v))
    return '%s %s' % (tag, v)


# ------------------------------------------------------------------------------------------------ building facts
_BLD = None


def building_facts():
    """Type -> (PrereqTech, ObsoleteTech, file) of every live building (core + modules; comments blanked)"""
    global _BLD
    if _BLD is not None:
        return _BLD
    _BLD = {}
    pats = [os.path.join(live_r14.MOD, 'Assets', 'XML', 'Buildings', '*BuildingInfos.xml'),
            os.path.join(live_r14.MOD, 'Assets', 'Modules', '**', '*BuildingInfos.xml')]
    for pat in pats:
        for p in glob.glob(pat, recursive=True):
            s = open(p, encoding='utf-8', errors='replace').read()
            s = re.sub(r'(?s)<!--.*?-->', lambda m: ' ' * len(m.group(0)), s)
            for m in re.finditer(r'(?s)<BuildingInfo>(.*?)</BuildingInfo>', s):
                b = m.group(1)
                t = re.search(r'<Type>([^<]+)</Type>', b)
                if not t:
                    continue
                pt = re.search(r'<PrereqTech>([^<]+)</PrereqTech>', b)
                ot = re.search(r'<ObsoleteTech>([^<]+)</ObsoleteTech>', b)
                rec = _BLD.setdefault(t.group(1), [None, None, os.path.basename(p)])
                if pt:
                    rec[0] = pt.group(1)
                if ot:
                    rec[1] = ot.group(1)
    return _BLD


# ------------------------------------------------------------------------------------------------ checks
def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def check(civics, batch):
    T = live_r14.techs()
    opts = set(d['CivicOptionType'] for d in live_r14.civics())
    live_types = set(d['Type'] for d in live_r14.civics())
    B = building_facts()
    refs = json.load(open(os.path.join(live_r14.R14, 'tools', 'hz_refs_r14.json'), encoding='utf-8'))
    types = set(refs['types'])
    problems, notes = [], []
    seen = set()
    for e in civics:
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        if 'CIVIC_HZ_' + k in live_types:
            problems.append('%s is a LIVE Type' % k)
        if 'CIVICOPTION_' + e['option'] not in opts:
            problems.append('%s: unknown category %s' % (k, e['option']))
        t = T.get(e['tech'])
        if not t:
            problems.append('%s: technology %s not live' % (k, e['tech']))
        else:
            e['_col'], e['_era'] = t['col'], t['era']
            if t['col'] < 40 or t['glob'] or t['dis']:
                problems.append('%s: technology %s col %d global %s disabled %s' % (k, e['tech'], t['col'], t['glob'], t['dis']))
        if e['upkeep'] not in UPKEEPS:
            problems.append('%s: upkeep %s' % (k, e['upkeep']))
        if (e.get('ai') or 0) > 10:
            problems.append('%s: iAIWeight > 10' % k)
        for tag, v in list(e['eff']) + list(e.get('conv', [])):
            if tag == 'iInflation':
                problems.append('%s: iInflation' % k)
            if tag in PAIRS and tag != 'Flavors':
                for ty, n in v:
                    if ty not in types:
                        problems.append('%s: %s names unknown %s' % (k, tag, ty))
                    if ty.startswith('BUILDING_') and t:
                        pt, ot, _ = B.get(ty, (None, None, None))
                        pc = T.get(pt, {}).get('col', 0) if pt else 0
                        oc = T.get(ot, {}).get('col') if ot else None
                        if pc > t['col']:
                            notes.append('%s: %s comes at column %d, after the civic (%d)' % (k, ty, pc, t['col']))
                        if oc is not None and oc <= t['col'] + 15:
                            notes.append('%s: %s obsolete at column %d (%s)' % (k, ty, oc, ot))
            if tag == 'CivicAttitudeChanges':
                for c, n, key in v:
                    if c not in live_types and c not in ['CIVIC_HZ_' + x['key'] for x in civics]:
                        problems.append('%s: attitude toward unknown civic %s' % (k, c))
            if tag == 'PropertyManipulators':
                for p, n in v:
                    if p not in types:
                        problems.append('%s: unknown property %s' % (k, p))
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
            if '--' in s:
                problems.append('%s %s: double hyphen' % (k, label))
        if ':' in e['name']:
            problems.append('%s: colon in the name' % k)
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 2:
            problems.append('%s strategy has %d sentences' % (k, sentences(e['strategy'])))
        if words(e['strategy']) > 45:
            problems.append('%s strategy has %d words (at most 45)' % (k, words(e['strategy'])))
        civic_tags(e)
    return problems, notes


# ------------------------------------------------------------------------------------------------ write
def write(batch, folder, civics, extra_text=(), title=''):
    problems, notes = check(civics, batch)
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)
    mod = os.path.join(folder, 'Modules', 'Horizons')
    txt = os.path.join(folder, 'XML', 'GameText', 'Modules', 'Horizons')
    work = os.path.join(folder, '_work')
    for p in (mod, txt):
        os.makedirs(p, exist_ok=True)

    def put(path, lines):
        with open(path, 'w', encoding='ascii', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch %s (round 14 "Cavalcade"): %d civics in live categories (%s). Generated by '
           '_work\\gen_%s.py - do not edit by hand. -->' % (batch, len(civics), title, batch.lower()),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e in civics:
        xml.append('\t\t<CivicInfo>')
        for tag, v in civic_tags(e):
            emit(xml, 3, tag, xml_value(tag, v))
        xml.append('\t\t</CivicInfo>')
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    put(os.path.join(mod, 'Horizons_%s_CIV4CivicInfos.xml' % batch), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    for e in civics:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    for k, v in extra_text:
        text(k, v)
    t.append('</Civ4GameText>')
    put(os.path.join(txt, 'Horizons_%s_CIV4GameText.xml' % batch), t)

    rows = ['id\tkind\tsubject\tbrief']
    for e in civics:
        rows.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                               'Civic button for "%s" (category %s). %s One bold symbol, no text, readable at 48 pixels.'
                               % (e['name'], e.get('optname', e['option'].title()), e['icon'][1]))))
    put(os.path.join(work, 'art_%s.tsv' % batch), rows)

    tab = ['category\tname\ttype\tkind\tera\ttech\tcol\tupkeep\tanarchy\tai\teffects']
    for e in civics:
        tab.append('\t'.join((e['option'], e['name'], 'CIVIC_HZ_' + e['key'], e.get('kind', ''), e['_era'], e['tech'], str(e['_col']),
                              e['upkeep'], str(e['anarchy']), str(e.get('ai', 0)),
                              '; '.join(short(k, v) for k, v in e['eff']))))
    put(os.path.join(work, 'table_%s.txt' % batch), tab)
    print('%s: civics %d; text keys %d; art rows %d' % (batch, len(civics), 3 * len(civics) + len(extra_text), len(rows) - 1))
    for e in civics:
        print('  %-12s %-30s %-34s x%-4d %-7s pedia %3d w strategy %2d w' % (
            e['option'][:12], e['name'][:30], e['tech'], e['_col'], e['upkeep'], words(e['pedia']), words(e['strategy'])))
    for n in notes:
        print('  NOTE ' + n)
