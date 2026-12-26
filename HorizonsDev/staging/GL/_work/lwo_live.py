# -*- coding: utf-8 -*-
"""Batches GL / GW / GO (round 10 "Strata"), read-only helper: the facts of the INSTALLED game the generator needs.

    python lwo_live.py            -> writes _work\\live_lwo.json next to this file and prints a summary

Read (never written): <mod>\\Assets\\XML (core files, every file ending in the info suffix) and the enabled module
leaves in MLF order (HorizonsDev\\survey\\c2c_model.module_leaf_dirs). Merge rule: a later entry of the same Type
replaces the tags it carries (bForceOverwrite: the whole entry), EXCEPT the lists the engine unites on a merge
(unit Builds) - united here too.
What it keeps:
  types[kind]          every Type of techs, terrains, features, bonuses, routes, properties, improvements, builds, units
  builders[BUILD_X]    the units whose (merged) Builds list carries BUILD_X, in load order
  unit_restate[UNIT]   the loss-prone tags of a sparse unit merge entry (memory c2c-merge-entry-losses) the unit has
                       today, as XML text: FormationType, CivilizationNames, ExtraHoverText, iAttackCombatModifier,
                       iDefenseCombatModifier
  feature_structs[B]   the FeatureStructs block of BUILD_FARM and BUILD_SOLAR_PANELS, verbatim (serialised)
  fishing_bonuses      the bonuses IMPROVEMENT_FISHING_BOATS trades (BonusTypeStructs with bBonusTrade 1)
  imp_art[ART_DEF]     NIF / KFM / fScale / Button of every improvement art define (core + modules)
  build_buttons[B]     the Button of every build
  imp_prop[IMP]        PropertyManipulators of a few live improvements (shape reference)
"""
import collections
import glob
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M  # noqa: E402

OUT = os.path.join(HERE, 'live_lwo.json')
KINDS = {  # info tag: core file suffix
    'TechInfo': 'CIV4TechInfos.xml',
    'TerrainInfo': 'CIV4TerrainInfos.xml',
    'FeatureInfo': 'CIV4FeatureInfos.xml',
    'BonusInfo': 'CIV4BonusInfos.xml',
    'RouteInfo': 'CIV4RouteInfos.xml',
    'PropertyInfo': 'CIV4PropertyInfos.xml',
    'ImprovementInfo': 'CIV4ImprovementInfos.xml',
    'BuildInfo': 'CIV4BuildInfos.xml',
    'UnitInfo': 'CIV4UnitInfos.xml',
}
LOST_UNIT = ('FormationType', 'CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')
WATCH_BUILDS = ('BUILD_FARM', 'BUILD_WATERMILL', 'BUILD_MODERN_WINDMILL', 'BUILD_VERTICAL_FARM', 'BUILD_HZ_TIDE_MILL',
                'BUILD_SEA_MILL', 'BUILD_COLONY_SOLAR_ARRAY', 'BUILD_HZ_HABITAT_OUTPOST', 'BUILD_SOLAR_PANELS',
                'BUILD_LISTENING_NODE')


def files_for(suffix, leaves):
    core = []
    for base, dirs, files in os.walk(M.XML):
        dirs.sort(key=lambda s: s.upper())
        for f in files:
            if f.upper().endswith(suffix.upper()) and 'ARTDEFINES' not in f.upper():
                core.append(os.path.join(base, f))
    core.sort(key=lambda s: s.upper())
    mods = []
    for d in leaves:
        mods += [p for p in M.files_matching(d, suffix) if 'ARTDEFINES' not in os.path.basename(p).upper()]
    return core + mods


def ser(el, depth=0):
    name = M.ln(el)
    ch = [c for c in el if M.ln(c) is not None]
    pad = '\t' * depth
    if not ch:
        t = (el.text or '').strip()
        return ['%s<%s>%s</%s>' % (pad, name, t, name)] if t else ['%s<%s/>' % (pad, name)]
    out = ['%s<%s>' % (pad, name)]
    for c in ch:
        out += ser(c, depth + 1)
    out.append('%s</%s>' % (pad, name))
    return out


def main():
    leaves, _ = M.module_leaf_dirs('listed')
    data = {'types': {}, 'builders': {}, 'unit_restate': {}, 'feature_structs': {}, 'fishing_bonuses': [],
            'imp_art': {}, 'build_buttons': {}, 'imp_prop': {}, 'files': {}}
    merged_all = {}
    for kind, suf in KINDS.items():
        fl = files_for(suf, leaves)
        data['files'][kind] = [M.rel(p) for p in fl]
        if kind == 'UnitInfo':
            # own pass: Builds united, the loss-prone tags followed as the engine does (sparse entry without the tag
            # loses it, except FormationType FORMATION_TYPE_DEFAULT which inherits)
            units = collections.OrderedDict()
            for p in fl:
                root = M.parse_xml(p)
                for e in M.descend(root, 'UnitInfo'):
                    tags, _d = M.entry_tags(e)
                    t = M.txt(tags.get('Type'))
                    if not t or 'ReplacementID' in tags:
                        continue
                    builds = [M.txt(c) for c in M.kids(tags['Builds'])] if 'Builds' in tags else []
                    force = M.txt(tags.get('bForceOverwrite')) == '1'
                    if t not in units or force:
                        units[t] = {'builds': list(builds), 'lost': {}, 'file': M.rel(p)}
                        for x in LOST_UNIT:
                            if x in tags and ((tags[x].text or '').strip() or len(tags[x])):
                                units[t]['lost'][x] = '\n'.join(ser(tags[x]))
                    else:
                        u = units[t]
                        for b in builds:
                            if b not in u['builds']:
                                u['builds'].append(b)
                        for x in LOST_UNIT:
                            if x in tags:
                                v = '\n'.join(ser(tags[x]))
                                if x == 'FormationType' and M.txt(tags[x]) == 'FORMATION_TYPE_DEFAULT':
                                    continue
                                u['lost'][x] = v
                            else:
                                u['lost'].pop(x, None)   # dropped by this live merge already
            data['types'][kind] = list(units)
            for b in WATCH_BUILDS:
                data['builders'][b] = [t for t, u in units.items() if b in u['builds']]
            for t, u in units.items():
                if u['lost']:
                    data['unit_restate'][t] = u['lost']
            continue
        merged, _log = M.load_infos(fl, kind)
        merged_all[kind] = merged
        data['types'][kind] = list(merged)
    # builds: feature structs and buttons
    for t, e in merged_all['BuildInfo'].items():
        data['build_buttons'][t] = e.get('Button', '')
        if t in ('BUILD_FARM', 'BUILD_SOLAR_PANELS') and e.el('FeatureStructs') is not None:
            data['feature_structs'][t] = '\n'.join(ser(e.el('FeatureStructs')))
    # fishing boats: traded bonuses
    # (the engine unites BonusTypeStructs over merge entries: every entry of every file counts)
    for p in data['files']['ImprovementInfo']:
        root = M.parse_xml(os.path.join(M.MOD, p))
        for e in M.descend(root, 'ImprovementInfo'):
            if M.kidtxt(e, 'Type') != 'IMPROVEMENT_FISHING_BOATS' or M.kid(e, 'BonusTypeStructs') is None:
                continue
            for s in M.kids(M.kid(e, 'BonusTypeStructs'), 'BonusTypeStruct'):
                b = M.kidtxt(s, 'BonusType')
                if M.kidtxt(s, 'bBonusTrade') == '1' and b not in data['fishing_bonuses']:
                    data['fishing_bonuses'].append(b)
    for t in ('IMPROVEMENT_FARM', 'IMPROVEMENT_HYBRID_FOREST', 'IMPROVEMENT_HZ_KELP_FARM', 'IMPROVEMENT_HYDROCARBON_WELL'):
        e = merged_all['ImprovementInfo'].get(t)
        if e is not None and e.el('PropertyManipulators') is not None:
            data['imp_prop'][t] = '\n'.join(ser(e.el('PropertyManipulators')))
    data['imp_tech'] = dict((t, e.get('PrereqTech', '')) for t, e in merged_all['ImprovementInfo'].items())
    # where each live improvement may stand (for the same-home pair check of verify_lwo.py): terrains, features and
    # bonuses that make it valid, and the plot-type flags (lists as the last entry has them)
    data['imp_where'] = {}
    for t, e in merged_all['ImprovementInfo'].items():
        def bl(outer, key):
            o = e.el(outer)
            return [M.kidtxt(c, key) for c in M.kids(o)] if o is not None else []
        data['imp_where'][t] = {'terr': bl('TerrainMakesValids', 'TerrainType'),
                                'feat': bl('FeatureMakesValids', 'FeatureType'),
                                'water': e.get('bWaterImprovement') == '1', 'hills': e.get('bHillsMakesValid') == '1',
                                'peak': e.get('bPeakImprovement') == '1', 'flat': e.get('bRequiresFlatlands') == '1'}
    data['imp_artdef'] = dict((t, e.get('ArtDefineTag', '')) for t, e in merged_all['ImprovementInfo'].items())
    # improvement art defines
    afiles = [os.path.join(M.XML, 'Art', 'CIV4ArtDefines_Improvement.xml')]
    for d in leaves:
        afiles += M.files_matching(d, 'ArtDefines_Improvement.xml')
    for p in afiles:
        root = M.parse_xml(p)
        for e in M.descend(root, 'ImprovementArtInfo'):
            t = M.kidtxt(e, 'Type')
            data['imp_art'][t] = {'nif': M.kidtxt(e, 'NIF', ''), 'kfm': M.kidtxt(e, 'KFM', ''),
                                  'scale': M.kidtxt(e, 'fScale', ''), 'button': M.kidtxt(e, 'Button', ''),
                                  'file': M.rel(p)}
    # feature art (coral) for the reef's fallback
    data['feature_art'] = {}
    for p in [os.path.join(M.XML, 'Art', 'CIV4ArtDefines_Feature.xml')] + sum((M.files_matching(d, 'ArtDefines_Feature.xml') for d in leaves), []):
        if not os.path.isfile(p):
            continue
        txtall = open(p, encoding='latin-1').read()
        for m in re.finditer(r'<ModelFile>([^<]*coral[^<]*)</ModelFile>', txtall, re.I):
            data['feature_art'].setdefault('coral', []).append(m.group(1))
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=1, sort_keys=True)
    print('wrote', OUT)
    for k, v in data['types'].items():
        print('  %-16s %d types' % (k, len(v)))
    for b, us in data['builders'].items():
        print('  %-28s %2d units: %s' % (b, len(us), ' '.join(u[5:] for u in us)))
    print('  fishing boats trade:', ' '.join(data['fishing_bonuses']))
    print('  coral models:', data['feature_art'].get('coral'))
    print('  units with loss-prone tags among the builders:')
    seen = set()
    for us in data['builders'].values():
        for u in us:
            if u in seen:
                continue
            seen.add(u)
            r = data['unit_restate'].get(u, {})
            extra = [k for k in r if k != 'FormationType']
            print('    %-28s %s%s' % (u, r.get('FormationType', '(no FormationType)').replace('\n', ' '),
                                      ('  + ' + ' '.join(extra)) if extra else ''))


if __name__ == '__main__':
    main()
