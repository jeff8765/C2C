# -*- coding: utf-8 -*-
"""Lists for the round-11 "Grandeur" bench scenarios (r11-bench, 2026-11-28), read from STAGING (the 58 batches as they
will be staged) and content\\r11\\TECH_PLAN_R11.tsv - so the scenarios know what the stage SHOULD give, and the offline
comparer (bench\\r11tools\\compare_r11.py) judges the game's dump against the same rows.

    python make_r11_lists.py            writes bench\\scenarios\\r11_lists.tsv and prints a summary

Rows: kind TAB Type TAB batch TAB key=value;...   (lists comma-separated)
  X   a round-11 technology: x (plan column), era, cost
  B   a building: tech, obs, ww (1 = World Wonder: iMaxGlobalInstances 1), np (iMaxPlayerInstances), cap (capstone),
      fpt (FreePromoTypes), water (bWater), cats (MapCategoryTypes), pab (PrereqAmountBuildings TYPE:n), repl, otb,
      desc (Description key), space (1 = no MAPCATEGORY_EARTH)
  U   a new unit: tech, and (TechTypes), obs, up (UnitUpgrades), fp (FreePromotions), dom, comb, maxg, bon (BonusType),
      orbon (PrereqBonuses), andb / orb (PrereqAndBuildings / PrereqOrBuildings), cond (1 = TrainCondition), cats,
      builds, desc, space
  UM  a unit MERGE entry (zDepend): up (the UnitUpgrades it adds), builds; pack (1 = the target is an earlier-pack unit
      UNIT_HZ_*)
  P   a promotion: tech, combats, line; PL a promotion line
  V   a civic: opt, tech, anarchy, desc;  O  a civic category: desc
  J   a project: tech, anyone (AnyonePrereqProject), maxg, cats
  C   a corporation: tech, bonuses (PrereqBonuses), produced (BonusProduced)
  R   a map resource: reveal, trade, cls;  I  an improvement (new);  IM an improvement merge entry;  D  a build: imp, tech
  T   an event trigger: tech list (OrPreReqs), python (PythonCanDo);  E an event;  K a concept page;  H a hint
  N   count of each kind (N <kind> - n=...)
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
ST = os.environ.get('R11_STAGING', os.path.join(HZ, 'staging'))
R11 = os.path.join(HZ, 'content', 'r11')
CODES = ('RW RP RH RC RF RM RG RB RU RJ RK RO RD RA RT RE RL RY RN RZ RX RR RV RQ LB LF LQ LE LM LA UB UC UD UE UM UR NA NB '
         'PA PB PC PF PG PH IA IB IC ID IE JB JC EA EB EC WM WN LG KZ').split()


def ln(e):
    return e.tag.split('}')[-1]


def kid(e, name):
    for c in e:
        if ln(c) == name:
            return c
    return None


def val(e, name, d=''):
    c = kid(e, name)
    return (c.text or '').strip() if c is not None and c.text is not None else d


def deep(e, path):
    """texts of the leaves under a path of tag names, e.g. ('UnitUpgrades', 'UnitType')"""
    cur = [e]
    for p in path:
        nxt = []
        for c in cur:
            nxt.extend([k for k in c if ln(k) == p])
        cur = nxt
    return [(c.text or '').strip() for c in cur if c.text and c.text.strip()]


def entries(code, suffix, tag):
    """(file, element, is_merge) of every <tag> in the batch's Modules files ending with suffix"""
    out = []
    md = os.path.join(ST, code, 'Modules')
    for dp, dn, fn in os.walk(md):
        for f in sorted(fn):
            if f.endswith(suffix) and re.match(r'^(zDepend_)?Horizons_%s_' % code, f):
                for lst in ET.parse(os.path.join(dp, f)).getroot():
                    for e in lst:
                        if ln(e) == tag:
                            out.append((f, e, f.startswith('zDepend_')))
    return out


def space(e):
    cats = deep(e, ('MapCategoryTypes', 'MapCategoryType'))
    return cats, ('1' if cats and 'MAPCATEGORY_EARTH' not in cats else '')


def main():
    rows = []
    # technologies of round 11
    lines = io.open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for l in lines[1:]:
        d = dict(zip(head, l.split('\t')))
        if d.get('round') == '11':
            rows.append(('X', d['type'], d['thread'], {'x': d['x_new'], 'era': d['era'], 'cost': d['cost']}))
    for code in CODES:
        for f, e, m in entries(code, '_CIV4BuildingInfos.xml', 'BuildingInfo'):
            ty = val(e, 'Type')
            cats, sp = space(e)
            pe = kid(e, 'PrereqAmountBuildings')
            pab = ['%s:%s' % (val(pb, 'BuildingType'), val(pb, 'iNumBuildingNeeded', '1')) for pb in (pe if pe is not None else [])]
            rows.append(('BM' if m else 'B', ty, code, {
                'tech': val(e, 'PrereqTech'), 'obs': val(e, 'ObsoleteTech'), 'ww': '1' if val(e, 'iMaxGlobalInstances') == '1' else '',
                'np': val(e, 'iMaxPlayerInstances'), 'cap': '1' if ty.startswith('BUILDING_HZ_CAPSTONE_') else '',
                'fpt': ','.join(deep(e, ('FreePromoTypes', 'FreePromoType', 'PromotionType'))), 'water': val(e, 'bWater'),
                'cats': ','.join(cats), 'space': sp, 'pab': ','.join(pab),
                'repl': ','.join(deep(e, ('ReplacementBuildings', 'BuildingType'))), 'otb': val(e, 'ObsoletesToBuilding'),
                'desc': val(e, 'Description'), 'cost': val(e, 'iCost')}))
        for f, e, m in entries(code, '_CIV4UnitInfos.xml', 'UnitInfo'):
            ty = val(e, 'Type')
            cats, sp = space(e)
            d = {'up': ','.join(deep(e, ('UnitUpgrades', 'UnitType'))), 'builds': ','.join(deep(e, ('Builds', 'BuildType')))}
            if m:
                d['pack'] = '1' if ty.startswith('UNIT_HZ_') else ''
                d['file'] = f
                rows.append(('UM', ty, code, d))
                continue
            d.update({'tech': val(e, 'PrereqTech'), 'and': ','.join(deep(e, ('TechTypes', 'PrereqTech'))), 'obs': val(e, 'ObsoleteTech'),
                      'fp': ','.join(deep(e, ('FreePromotions', 'FreePromotion', 'PromotionType'))), 'dom': val(e, 'Domain'),
                      'comb': val(e, 'Combat'), 'maxg': val(e, 'iMaxGlobalInstances'), 'bon': val(e, 'BonusType'),
                      'orbon': ','.join(deep(e, ('PrereqBonuses', 'BonusType'))),
                      'andb': ','.join(deep(e, ('PrereqAndBuildings', 'PrereqBuilding'))) or ','.join(deep(e, ('PrereqAndBuildings', 'BuildingType'))),
                      'orb': ','.join(deep(e, ('PrereqOrBuildings', 'PrereqBuilding'))) or ','.join(deep(e, ('PrereqOrBuildings', 'BuildingType'))),
                      'cond': '1' if kid(e, 'TrainCondition') is not None else '', 'cats': ','.join(cats), 'space': sp,
                      'desc': val(e, 'Description'), 'cost': val(e, 'iCost')})
            rows.append(('U', ty, code, d))
        for f, e, m in entries(code, '_CIV4PromotionInfos.xml', 'PromotionInfo'):
            rows.append(('P', val(e, 'Type'), code, {'tech': val(e, 'TechPrereq'), 'combats': ','.join(deep(e, ('UnitCombats', 'UnitCombat', 'UnitCombatType'))),
                                                      'line': val(e, 'PromotionLine'), 'desc': val(e, 'Description')}))
        for f, e, m in entries(code, '_CIV4PromotionLineInfos.xml', 'PromotionLineInfo'):
            rows.append(('PL', val(e, 'Type'), code, {}))
        for f, e, m in entries(code, '_CIV4CivicInfos.xml', 'CivicInfo'):
            rows.append(('V', val(e, 'Type'), code, {'opt': val(e, 'CivicOptionType'), 'tech': val(e, 'TechPrereq'),
                                                      'anarchy': val(e, 'iAnarchyLength'), 'desc': val(e, 'Description')}))
        for f, e, m in entries(code, '_CIV4CivicOptionInfos.xml', 'CivicOptionInfo'):
            rows.append(('O', val(e, 'Type'), code, {'desc': val(e, 'Description')}))
        for f, e, m in entries(code, '_CIV4ProjectInfo.xml', 'ProjectInfo'):
            cats, sp = space(e)
            rows.append(('J', val(e, 'Type'), code, {'tech': val(e, 'TechPrereq'), 'anyone': val(e, 'AnyonePrereqProject'),
                                                      'maxg': val(e, 'iMaxGlobalInstances'), 'maxt': val(e, 'iMaxTeamInstances'),
                                                      'cats': ','.join(cats), 'desc': val(e, 'Description'), 'cost': val(e, 'iCost')}))
        for f, e, m in entries(code, '_CIV4CorporationInfo.xml', 'CorporationInfo'):
            rows.append(('C', val(e, 'Type'), code, {'tech': val(e, 'TechPrereq'), 'bonuses': ','.join(deep(e, ('PrereqBonuses', 'BonusType'))),
                                                      'produced': val(e, 'BonusProduced'), 'desc': val(e, 'Description')}))
        for f, e, m in entries(code, '_CIV4BonusInfos.xml', 'BonusInfo'):
            rows.append(('R', val(e, 'Type'), code, {'reveal': val(e, 'TechReveal'), 'trade': val(e, 'TechCityTrade'), 'cls': val(e, 'BonusClassType'),
                                                      'desc': val(e, 'Description')}))
        for f, e, m in entries(code, '_CIV4ImprovementInfos.xml', 'ImprovementInfo'):
            rows.append(('IM' if m else 'I', val(e, 'Type'), code, {'desc': val(e, 'Description'), 'art': val(e, 'ArtDefineTag')}))
        for f, e, m in entries(code, '_CIV4BuildInfos.xml', 'BuildInfo'):
            rows.append(('D', val(e, 'Type'), code, {'imp': val(e, 'ImprovementType'), 'tech': val(e, 'PrereqTech')}))
        for f, e, m in entries(code, '_CIV4EventTriggerInfos.xml', 'EventTriggerInfo'):
            rows.append(('T', val(e, 'Type'), code, {'tech': ','.join(deep(e, ('OrPreReqs', 'PrereqTech'))),
                                                      'and': ','.join(deep(e, ('AndPreReqs', 'PrereqTech'))),
                                                      'obs': ','.join(deep(e, ('ObsoleteTechs', 'ObsoleteTech'))),
                                                      'python': val(e, 'PythonCanDo'), 'events': ','.join(deep(e, ('Events', 'Event'))),
                                                      'weight': val(e, 'iWeight'), 'glob': val(e, 'bGlobal'), 'pick': val(e, 'bPickCity'),
                                                      'minpop': val(e, 'iMinPopulation'), 'terr': ','.join(deep(e, ('TerrainsRequired', 'TerrainType'))),
                                                      'nplots': val(e, 'iNumPlotsRequired'),
                                                      'text': ','.join(deep(e, ('TriggerTexts', 'TriggerText', 'Text')) or deep(e, ('TriggerTexts', 'Text'))),
                                                      'news': ','.join(deep(e, ('WorldNewsTexts', 'Text'))), 'art': val(e, 'EventArt')}))
        for f, e, m in entries(code, '_CIV4EventInfos.xml', 'EventInfo'):
            spec = []
            sc = kid(e, 'FreeSpecialistCounts')
            for x in (sc if sc is not None else []):
                v = [(y.text or '').strip() for y in x]
                if len(v) == 2:
                    spec.append('%s:%s' % (v[0], v[1]))
            known = set(('Type', 'Description', 'bPickCity', 'iGold', 'iRandomGold', 'bGameSpeedScale', 'Button', 'iAIValue', 'iHealth',
                         'iHappy', 'iHappyTurns', 'FreeSpecialistCounts', 'PythonCallback', 'PythonCanDo', 'PythonHelp', 'bGlobal'))
            rows.append(('E', val(e, 'Type'), code, {'desc': val(e, 'Description'), 'gold': val(e, 'iGold'), 'rgold': val(e, 'iRandomGold'),
                                                      'speed': val(e, 'bGameSpeedScale'), 'happy': val(e, 'iHappy'), 'health': val(e, 'iHealth'),
                                                      'hturns': val(e, 'iHappyTurns'), 'spec': ','.join(spec), 'culture': val(e, 'iCulture'),
                                                      'other': ','.join(sorted(set(ln(c) for c in e) - known))}))
        for f, e, m in entries(code, '_CIV4NewConceptInfos.xml', 'NewConceptInfo'):
            rows.append(('K', val(e, 'Type'), code, {}))
        for f, e, m in entries(code, '_CIV4Hints.xml', 'HintInfo'):
            rows.append(('H', val(e, 'Text') or val(e, 'Type'), code, {}))
    out = []
    n = {}
    for kind, ty, batch, d in rows:
        n[kind] = n.get(kind, 0) + 1
        out.append('%s\t%s\t%s\t%s' % (kind, ty, batch, ';'.join('%s=%s' % (k, v) for k, v in sorted(d.items()) if v not in ('', None))))
    for k in sorted(n):
        out.append('N\t%s\t-\tn=%d' % (k, n[k]))
    io.open(os.path.join(HERE, 'r11_lists.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(out) + '\n')
    print('r11_lists.tsv: %d rows; %s' % (len(rows), ', '.join('%s %d' % kv for kv in sorted(n.items()))))
    caps = [r for r in rows if r[0] == 'B' and r[3].get('cap')]
    print('capstones %d (with FreePromoTypes %d); World Wonders %d; space buildings %d; units %d (space %d); merge entries '
          'on units %d (into earlier-pack units %d, with UnitUpgrades %d)' % (
              len(caps), len([r for r in caps if r[3].get('fpt')]), len([r for r in rows if r[0] == 'B' and r[3].get('ww')]),
              len([r for r in rows if r[0] == 'B' and r[3].get('space')]), len([r for r in rows if r[0] == 'U']),
              len([r for r in rows if r[0] == 'U' and r[3].get('space')]), len([r for r in rows if r[0] == 'UM']),
              len([r for r in rows if r[0] == 'UM' and r[3].get('pack')]), len([r for r in rows if r[0] == 'UM' and r[3].get('up')])))


if __name__ == '__main__':
    main()
