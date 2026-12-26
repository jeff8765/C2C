# -*- coding: utf-8 -*-
"""READ-ONLY promotion / promotion line / unit combat survey. Writes promo_summary.txt and promos_r8.tsv here."""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

leaves, disabled = M.module_leaf_dirs('listed')


def files(suffix, coredir):
    out = M.files_matching(os.path.join(M.XML, coredir), suffix, recursive=True)
    for d in leaves:
        out += M.files_matching(d, suffix, recursive=True)
    return out


techs = {}
tm, _ = M.load_infos([os.path.join(M.XML, 'Technologies', 'CIV4TechInfos.xml')] + [f for f in files('_CIV4TechInfos.xml', 'Technologies')], 'TechInfo')
for t, e in tm.items():
    techs[t] = dict(era=(e.get('Era') or '').replace('C2C_ERA_', ''), x=int(e.get('iGridX') or 0), disabled=(e.get('bDisable') == '1') or t == 'TECH_DUMMY')

pf = files('CIV4PromotionInfos.xml', 'Units')
lf = files('CIV4PromotionLineInfos.xml', 'Units')
cf = files('CIV4UnitCombatInfos.xml', 'Units')
pm, plog = M.load_infos(pf, 'PromotionInfo')
lm, llog = M.load_infos(lf, 'PromotionLineInfo')
cm, clog = M.load_infos(cf, 'UnitCombatInfo')
text, _, _, _, _ = M.load_gametext()
S = []
p = S.append
p('promotion files: ' + '; '.join(M.rel(x) + ' (%d)' % n for x, n in plog['file_counts']))
p('promotion line files: ' + '; '.join(M.rel(x) + ' (%d)' % n for x, n in llog['file_counts']))
p('unit combat files: ' + '; '.join(M.rel(x) + ' (%d)' % n for x, n in clog['file_counts']))
p('merged: promotions %d, lines %d, unit combats %d' % (len(pm), len(lm), len(cm)))
p('promotion patches by modules: %d; force overwrites: %d' % (len(plog['patch']), len(plog['force_overwrite'])))

# tag frequencies
tf = collections.Counter()
for e in pm.values():
    for k in e.tags:
        tf[k] += 1
p('')
p('PromotionInfo tag frequency (top 120):')
p('  ' + ', '.join('%s %d' % kv for kv in tf.most_common(120)))
lt = collections.Counter()
for e in lm.values():
    for k in e.tags:
        lt[k] += 1
p('PromotionLineInfo tag frequency: ' + ', '.join('%s %d' % kv for kv in lt.most_common()))
ct = collections.Counter()
for e in cm.values():
    for k in e.tags:
        ct[k] += 1
p('UnitCombatInfo tag frequency (top 80): ' + ', '.join('%s %d' % kv for kv in ct.most_common(80)))

# categories of promotions
flags = ['bLeader', 'bEquipment', 'bAffliction', 'bStatus', 'bCritical', 'bOutbreak' , 'bAfflictOnAttack', 'bZoneOfControl',
         'bNoAutoEquipToCombatClass', 'bRemoveAfterSet', 'bQuick', 'bSelfHeal', 'bDefensiveVictoryMove', 'bHiddenNationality']
p('')
for fl in flags:
    p('  promotions with %s=1: %d' % (fl, sum(1 for e in pm.values() if e.get(fl) == '1')))
# line info
lineflags = collections.Counter()
for e in lm.values():
    for fl in ('bAffliction', 'bEquipment', 'bCritical', 'bNoSpreadonBattle', 'bNoSpreadUnitProximity', 'bNoSpreadCityProximity', 'bBuildUp', 'bPoison'):
        if e.get(fl) == '1':
            lineflags[fl] += 1
p('lines by flag: ' + str(dict(lineflags)))
# promotions per line
per = collections.defaultdict(list)
for t, e in pm.items():
    per[e.get('PromotionLine') or '(none)'].append(t)
p('promotions with no PromotionLine: %d' % len(per['(none)']))
sizes = collections.Counter(len(v) for k, v in per.items() if k != '(none)')
p('line sizes (ranks): ' + ', '.join('%d ranks: %d lines' % kv for kv in sorted(sizes.items())))
# tech prereqs
dead = []
techp = 0
for t, e in pm.items():
    tp = e.get('TechPrereq') or ''
    if tp and tp != 'NONE':
        techp += 1
        if tp not in techs or techs[tp]['disabled']:
            dead.append((t, tp))
p('promotions with TechPrereq: %d; behind disabled tech: %d -> %s' % (techp, len(dead), ', '.join('%s(%s)' % d for d in dead[:60])))
# free promotion sources counts (units / buildings / civics / traits)
p('')
srcs = collections.Counter()
for suffix, tag, kind in (('CIV4UnitInfos.xml', 'FreePromotions', 'UnitInfo'), ('CIV4BuildingInfos.xml', 'FreePromoTypes', 'BuildingInfo'),
                          ('CIV4BuildingInfos.xml', 'FreePromotion', 'BuildingInfo'), ('CIV4CivicInfos.xml', 'FreePromoTypes', 'CivicInfo'),
                          ('CIV4TraitInfos.xml', 'FreePromotions', 'TraitInfo'), ('CIV4TraitInfos.xml', 'FreePromoTypes', 'TraitInfo'),
                          ('CIV4TraitInfos.xml', 'FreePromotionUnitCombatTypes', 'TraitInfo')):
    d = {'CIV4UnitInfos.xml': 'Units', 'CIV4BuildingInfos.xml': 'Buildings', 'CIV4CivicInfos.xml': 'GameInfo', 'CIV4TraitInfos.xml': 'Civilizations'}[suffix]
    fl = files(suffix, d)
    n = 0
    for f in fl:
        root = M.parse_xml(f)
        for info in M.descend(root, kind):
            if M.kid(info, tag) is not None:
                n += 1
    srcs['%s.%s' % (kind, tag)] = n
p('entries that grant promotions: ' + ', '.join('%s %d' % kv for kv in srcs.items()))

# unit combats: by prefix
pre = collections.Counter()
for t in cm:
    parts = t.replace('UNITCOMBAT_', '').split('_')
    pre[parts[0]] += 1
p('')
p('unit combat Types by first word (top 60): ' + ', '.join('%s %d' % kv for kv in pre.most_common(60)))

with open(os.path.join(HERE, 'promos_r8.tsv'), 'w', encoding='utf-8') as f:
    f.write('Type\tname\tline\tprio\tprereq\tprereqOr\ttech\tflags\tfile\n')
    for t, e in pm.items():
        f.write('\t'.join([t, M.clean_name(text.get(e.get('Description') or '', '') or ''), e.get('PromotionLine') or '', e.get('iLinePriority') or '',
                           e.get('PromotionPrereq') or '', ','.join(e.list('PromotionPrereqOr1') + e.list('PromotionPrereqOr2')),
                           e.get('TechPrereq') or '', ','.join(fl for fl in flags if e.get(fl) == '1'), os.path.basename(e.defined_in)]) + '\n')
open(os.path.join(HERE, 'promo_summary.txt'), 'w', encoding='utf-8').write('\n'.join(S) + '\n')
print('\n'.join(S))
