# -*- coding: utf-8 -*-
"""Build the reference cache used by hz_validate.py (run once; ~1-2 minutes).

Scans every live XML info file of the mod (core + MLF-enabled modules) and records:
  types        every <Type> value anywhere, plus audio script ids and GlobalTypes values
  techs        tech -> era / x / y / enabled.  Round 7: when content/r7/cost_columns.tsv exists, 'x' is the FROZEN cost
               column of that file (the column of the unwoven tree, which the mod's cost table is indexed by), 'pos' the
               frozen place in the woven tree and 'gx' the live iGridX - so that nothing that reads 'x' for a cost ever
               sees a grid column shifted by the weave. A live technology without a row in the file stops the build.
  buildings    building -> prereq tech, live flag, wonder class
  kinds        per info kind: element paths with usage counts, and identifier-like values seen
  text_keys    every existing TXT_KEY tag
  names        lower-cased English names of all buildings
  cost_base    the mod's own building cost table (base cost per tech gridX)
"""
import json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SURVEY = os.path.join(os.path.dirname(HERE), 'survey')
sys.path.insert(0, SURVEY)
import c2c_model as M
from lxml import etree
sys.path.insert(0, HERE)
import hz_r7        # round 7: the frozen cost columns

KINDS = {
    # info element tag -> file-name suffix (case-insensitive)
    'BuildingInfo': 'CIV4BuildingInfos.xml',
    'BonusInfo': 'CIV4BonusInfos.xml',
    'EventInfo': 'CIV4EventInfos.xml',
    'EventTriggerInfo': 'CIV4EventTriggerInfos.xml',
    'UnitInfo': 'CIV4UnitInfos.xml',
    'PromotionInfo': 'CIV4PromotionInfos.xml',
    'OutcomeInfo': 'CIV4OutcomeInfos.xml',
    'MissionInfo': 'CIV4MissionInfos.xml',
    'BuildInfo': 'CIV4BuildInfos.xml',
    'ImprovementInfo': 'CIV4ImprovementInfos.xml',
    'NewConceptInfo': 'CIV4NewConceptInfos.xml',
    'HintInfo': 'CIV4Hints.xml',
    'TerrainInfo': 'CIV4TerrainInfos.xml',
    'FeatureInfo': 'CIV4FeatureInfos.xml',
    'BuildingArtInfo': 'CIV4ArtDefines_Building.xml',
    'BonusArtInfo': 'CIV4ArtDefines_Bonus.xml',
    'MovieArtInfo': 'CIV4ArtDefines_Movie.xml',
    'UnitArtInfo': 'CIV4ArtDefines_Unit.xml',
    'ImprovementArtInfo': 'CIV4ArtDefines_Improvement.xml',
    # second round (2026-11-11)
    'LeaderHeadInfo': 'CIV4LeaderHeadInfos.xml',
    'CivilizationInfo': 'CIV4CivilizationInfos.xml',
    'TraitInfo': 'CIV4TraitInfos.xml',
    'ProjectInfo': 'CIV4ProjectInfo.xml',
    'VoteInfo': 'CIV4VoteInfo.xml',
    'GoodyInfo': 'CIV4GoodyInfo.xml',
    'SpecialistInfo': 'CIV4SpecialistInfos.xml',
    'CivicInfo': 'CIV4CivicInfos.xml',
    'EraInfo': 'CIV4EraInfos.xml',
    'PlayerColorInfo': 'CIV4PlayerColorInfos.xml',
    'ColorVal': 'CIV4ColorVals.xml',
    'UnitArtStyleTypeInfo': 'CIV4UnitArtStyleTypeInfos.xml',
    'LeaderheadArtInfo': 'CIV4ArtDefines_Leaderhead.xml',
    'CivilizationArtInfo': 'CIV4ArtDefines_Civilization.xml',
    'InterfaceArtInfo': 'CIV4ArtDefines_Interface.xml',
    'MiscArtInfo': 'CIV4ArtDefines_Misc.xml',
}
IDENT = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$')


def live_files():
    """Every live xml file: core XML tree (no GameText / Schema / .bak) + enabled module leaves."""
    out = []
    for base, dirs, files in os.walk(M.XML):
        low = base.lower()
        if os.sep + 'gametext' in low or os.sep + 'schema' in low:
            continue
        for f in files:
            if f.lower().endswith('.xml'):
                out.append(os.path.join(base, f))
    leaves, disabled = M.module_leaf_dirs('listed')
    for d in leaves:
        for base, dirs, files in os.walk(d):
            for f in files:
                if f.lower().endswith('.xml') and f != M.MLF_NAME:
                    out.append(os.path.join(base, f))
    return out, leaves


def main():
    files, leaves = live_files()
    print('live xml files:', len(files))
    types = set()
    kinds = dict((k, {'paths': collections.Counter(), 'values': set(), 'n': 0, 'files': []}) for k in KINDS)
    suffix_kind = dict((v.lower(), k) for k, v in KINDS.items())
    art_tags = collections.defaultdict(set)
    for path in files:
        try:
            root = M.parse_xml(path)
        except Exception as e:
            print('PARSE FAIL', path, e)
            continue
        fl = os.path.basename(path).lower()
        kind = None
        for suf, k in suffix_kind.items():
            if fl.endswith(suf):
                kind = k
        for el in root.iter():
            n = M.ln(el)
            if n is None:
                continue
            if n in ('Type', 'ScriptID'):
                v = M.txt(el)
                if v:
                    types.add(v)
            if kind and n == kind:
                rec = kinds[kind]
                rec['n'] += 1
                stack = [(el, '')]
                while stack:
                    cur, pth = stack.pop()
                    for c in cur:
                        cn = M.ln(c)
                        if cn is None:
                            continue
                        p2 = pth + '/' + cn if pth else cn
                        rec['paths'][p2] += 1
                        v = (c.text or '').strip()
                        if v and len(c) == 0 and IDENT.match(v):
                            rec['values'].add(v)
                        if len(c):
                            stack.append((c, p2))
        if kind:
            kinds[kind]['files'].append(M.rel(path))
    # GlobalTypes.xml: every leaf text is a type name
    gt = M.parse_xml(os.path.join(M.XML, 'GlobalTypes.xml'))
    for el in gt.iter():
        if M.ln(el) and len(el) == 0:
            v = M.txt(el)
            if v and IDENT.match(v):
                types.add(v)

    m = M.build()
    techs = {}
    # round 7: cost columns are FROZEN in content/r7/cost_columns.tsv; whenever that file exists it decides 'x', the
    # live iGridX (shifted by the weave) is only kept as 'gx'
    frozen, frozen_notes = hz_r7.cost_columns_view()
    unfrozen = []
    for t, e in m.techs.items():
        gx = int(e.get('iGridX') or 0)
        techs[t] = {'era': e.get('Era'), 'x': gx, 'y': int(e.get('iGridY') or 0),
                    'enabled': e.get('bDisable') != '1' and t != 'TECH_DUMMY', 'desc': M.english(m, e.get('Description'))}
        if frozen is not None:
            techs[t]['gx'] = gx
            if t in frozen:
                techs[t]['x'] = frozen[t]['cc']
                techs[t]['pos'] = frozen[t]['pos']
            else:
                unfrozen.append(t)
    if frozen is None:
        print('NOTE: content/r7/cost_columns.tsv does not exist: tech columns are the live iGridX')
    else:
        moved = sum(1 for t in techs.values() if t['gx'] != t['x'])
        print('tech columns: FROZEN cost columns of content/r7/cost_columns.tsv (%d techs; %d differ from the live iGridX)'
              % (len(techs), moved))
        for n in frozen_notes:
            print('NOTE: ' + n)
        if unfrozen:
            raise SystemExit('STOPPED: %d live technologies have no row in content/r7/cost_columns.tsv, and the live grid '
                             'column is never used for a cost: %s (add them: python tools/build_cost_columns.py, or a '
                             'row by hand)' % (len(unfrozen), ', '.join(sorted(unfrozen)[:20])))
    buildings = {}
    for t, e in m.buildings.items():
        pt = e.get('PrereqTech')
        live = (pt is None) or (pt in techs and techs[pt]['enabled'])
        cls = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
        buildings[t] = {'tech': pt, 'live': live, 'cls': cls, 'cost': e.get('iCost'), 'name': M.english(m, e.get('Description')),
                        'cats': e.list('MapCategoryTypes'), 'art': e.get('ArtDefineTag')}
    cost_base = {}
    for line in open(os.path.join(SURVEY, 'house_cost_rule.txt'), encoding='utf-8'):
        parts = line.rstrip('\n').split('\t')
        if len(parts) >= 3 and parts[0].isdigit():
            cost_base[int(parts[0])] = int(parts[2])
    out = {
        'types': sorted(types),
        'techs': techs,
        'buildings': buildings,
        'kinds': dict((k, {'paths': dict(v['paths']), 'values': sorted(v['values']), 'n': v['n'], 'files': v['files']}) for k, v in kinds.items()),
        'text_keys': sorted(m.text.keys()),
        'names': sorted(set((b['name'] or '').lower() for b in buildings.values() if b['name'])),
        'cost_base': cost_base,
        'eras': m.eras,
        'module_leaves': [M.rel(d) for d in leaves],
    }
    json.dump(out, open(os.path.join(HERE, os.environ.get('HZ_REFS_OUT', 'hz_refs.json')), 'w', encoding='utf-8'))
    print('types', len(types), 'techs', len(techs), 'buildings', len(buildings), 'text keys', len(out['text_keys']))
    for k, v in kinds.items():
        print('  %-18s entries %6d  paths %5d  values %6d  files %d' % (k, v['n'], len(v['paths']), len(v['values']), len(v['files'])))


if __name__ == '__main__':
    main()
