# -*- coding: utf-8 -*-
"""READ-ONLY survey of every live unit (core + MLF-enabled modules, merged, comments stripped).
Writes units_r8.tsv and survey_summary.txt next to this script. Nothing else is written."""
import os, sys, re, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'GALACTIC', 'COSMIC', 'TRANSCENDENT', 'FUTURE']
ERA_LABEL = dict((e, e.title()) for e in ERAS)
ERA_LABEL['GALACTIC'] = 'Stellar(GALACTIC)'

leaves, disabled = M.module_leaf_dirs('listed')


def files(suffix, coredir):
    out = M.files_matching(os.path.join(M.XML, coredir), suffix, recursive=True)
    for d in leaves:
        out += M.files_matching(d, suffix, recursive=True)
    return out


# ---- techs
techs = {}
tfiles = files('_CIV4TechInfos.xml', 'Technologies') + [os.path.join(M.XML, 'Technologies', 'CIV4TechInfos.xml')]
tfiles = [os.path.join(M.XML, 'Technologies', 'CIV4TechInfos.xml')] + [f for f in tfiles if not f.endswith(os.sep + 'CIV4TechInfos.xml')]
tm, _ = M.load_infos(tfiles, 'TechInfo')
for t, e in tm.items():
    techs[t] = dict(era=(e.get('Era') or '').replace('C2C_ERA_', ''), x=int(e.get('iGridX') or 0),
                    disabled=(e.get('bDisable') == '1') or t == 'TECH_DUMMY')

# ---- text
text, _, _, _, _ = M.load_gametext()

# ---- units
ufiles = files('CIV4UnitInfos.xml', 'Units')
# zDepend files load last in C2C (dependency pass); keep listed order otherwise
ufiles = [f for f in ufiles if not os.path.basename(f).lower().startswith('zdepend')] + \
         [f for f in ufiles if os.path.basename(f).lower().startswith('zdepend')]
um, log = M.load_infos(ufiles, 'UnitInfo')


def lst(e, name):
    el = e.el(name)
    if el is None:
        return []
    out = []
    for c in M.kids(el):
        if len(c):
            out.append('/'.join(M.txt(y) for y in M.kids(c)))
        else:
            out.append(M.txt(c))
    return out


def kind_of(t, e):
    f = os.path.basename(e.defined_in).lower()
    if 'cultures_cultural' in f:
        return 'culture'
    if 'cultures_heroes' in f:
        return 'hero'
    if 'subdued' in f or 'tamed' in f:
        return 'subdued'
    if 'animal' in f or 'megafauna' in f or 'exoticanimals' in f:
        return 'animal'
    if 'neanderthal' in f:
        return 'neanderthal'
    if (e.get('Combat') or '') == 'UNITCOMBAT_ANIMAL' or (e.get('DefaultUnitAI') or '') in ('UNITAI_ANIMAL', 'UNITAI_BARB_CRIMINAL'):
        return 'animal'
    if 'horizons' in e.defined_in.lower():
        return 'pack'
    return 'general'


rows = []
for t, e in um.items():
    tech = e.get('PrereqTech') or ''
    andt = lst(e, 'TechTypes')
    alltech = [x for x in [tech] + andt if x and x != 'NONE']
    dead = [x for x in alltech if x not in techs or techs[x]['disabled']]
    ti = techs.get(tech, {})
    era = ti.get('era', '')
    x = max([techs[z]['x'] for z in alltech if z in techs] or [0])
    gates = lst(e, 'PrereqAndBuildings') + ['OR:' + z for z in lst(e, 'PrereqOrBuildings')]
    culture_gate = [g for g in gates if 'CULTURE' in g]
    mesh = e.el('UnitMeshGroups')
    art = ''
    if mesh is not None:
        for g in M.kids(mesh, 'UnitMeshGroup'):
            art = M.kidtxt(g, 'EarlyArtDefineTag', '')
            break
    k = kind_of(t, e)
    cost = e.get('iCost') or '0'
    status = 'live'
    if dead:
        status = 'DEAD:' + ','.join(z.replace('TECH_', '') for z in dead)
    elif cost.strip() == '-1':
        status = 'unbuildable(cost-1)'
    elif not alltech and k in ('general', 'pack'):
        status = 'notech'
    special = []
    for tag in ('iMaxGlobalInstances', 'iMaxPlayerInstances', 'Special', 'bFound', 'iWorkRate', 'bSpy', 'iBaseTrade',
                'iBaseHurry', 'iBaseDiscover', 'iBaseCulture', 'iBaseFoodChange', 'bOnlyDefensive', 'iCargo',
                'iAirRange', 'iNukeRange', 'bInvestigate', 'bNoCapture', 'iBaseHeal', 'iNumHealSupport',
                'bCanMoveAllTerrain', 'bCommander', 'bGreatGeneral', 'iLeaderExperience', 'LeaderPromotion',
                'bMilitaryHappiness', 'iCollateralDamage', 'iBombardRate', 'iWithdrawalProb', 'bBlendIntoCity',
                'bGatherHerd', 'bHiddenNationality', 'bAlwaysHostile', 'iInvisibleType', 'bPillage', 'iCanMovePeak'):
        v = e.get(tag)
        if v and v not in ('0', 'NONE'):
            special.append('%s=%s' % (tag, v))
    for tag in ('Builds', 'Actions', 'Greats', 'Buildings', 'ForceBuildings', 'Religions', 'Corporations',
                'PropertyManipulators', 'HealUnitCombatTypes'):
        if e.el(tag) is not None:
            special.append(tag)
    rows.append(dict(
        Type=t, name=M.clean_name(text.get(e.get('Description') or '', '') or ''), module=M.rel(e.defined_in).replace('Assets\\', ''),
        kind=k, status=status, Combat=(e.get('Combat') or '').replace('UNITCOMBAT_', ''),
        Domain=(e.get('Domain') or '').replace('DOMAIN_', ''), AI=(e.get('DefaultUnitAI') or '').replace('UNITAI_', ''),
        tech=tech.replace('TECH_', ''), era=era, x=str(x), str=e.get('iCombat') or '0', cost=cost,
        moves=e.get('iMoves') or '', upg=','.join(z.replace('UNIT_', '') for z in lst(e, 'UnitUpgrades')),
        obs=(e.get('ObsoleteTech') or '').replace('TECH_', ''),
        cats=','.join(z.replace('MAPCATEGORY_', '') for z in lst(e, 'MapCategoryTypes')),
        gates=','.join(z.replace('BUILDING_', '') for z in gates),
        bonus=','.join(z.replace('BONUS_', '') for z in [e.get('BonusType') or ''] + ['OR:' + b for b in lst(e, 'PrereqBonuses')] if z and z != 'OR:'),
        art=art, freepromos=','.join(z.split('/')[0].replace('PROMOTION_', '') for z in lst(e, 'FreePromotions')),
        special=' '.join(special), patched=str(len(e.patched_by))))

cols = ['Type', 'name', 'module', 'kind', 'status', 'Combat', 'Domain', 'AI', 'tech', 'era', 'x', 'str', 'cost', 'moves',
        'upg', 'obs', 'cats', 'gates', 'bonus', 'art', 'freepromos', 'special', 'patched']
with open(os.path.join(HERE, 'units_r8.tsv'), 'w', encoding='utf-8') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]).replace('\t', ' ') for c in cols) + '\n')

# ---- summary
S = []
p = S.append
p('unit files (load order):')
for fpath in ufiles:
    p('  ' + M.rel(fpath))
p('total merged unit Types: %d' % len(rows))
cnt = collections.Counter((r['kind'], r['status'].split(':')[0]) for r in rows)
p('by kind/status: ' + json.dumps(sorted(['%s/%s=%d' % (a, b, n) for (a, b), n in cnt.items()])))
live = [r for r in rows if r['status'] == 'live']
for k in ('general', 'pack', 'culture', 'hero', 'subdued', 'neanderthal', 'animal'):
    sub = [r for r in live if r['kind'] == k]
    c = collections.Counter(r['era'] for r in sub)
    p('LIVE %s per era: %s' % (k, ', '.join('%s %d' % (ERA_LABEL.get(e, e), c[e]) for e in ERAS + [''] if c[e])))
gen = [r for r in live if r['kind'] in ('general', 'pack')]
p('')
p('GENERAL+PACK live: %d' % len(gen))
for fld in ('Combat', 'Domain', 'AI'):
    c = collections.Counter(r[fld] for r in gen)
    p('  by %s: %s' % (fld, ', '.join('%s %d' % kv for kv in c.most_common())))
# era x domain table
p('')
p('GENERAL+PACK live, era x domain:')
doms = sorted(set(r['Domain'] for r in gen))
p('  era\t' + '\t'.join(doms))
for e in ERAS:
    p('  %s\t%s' % (ERA_LABEL[e], '\t'.join(str(sum(1 for r in gen if r['era'] == e and r['Domain'] == d)) for d in doms)))
# dead counts
dead = [r for r in rows if r['status'].startswith('DEAD')]
c = collections.Counter((r['kind'], r['era']) for r in dead)
p('')
p('DEAD units (gated on disabled tech / TECH_DUMMY / unknown): %d -> %s' % (len(dead), ', '.join('%s/%s %d' % (a, b, n) for (a, b), n in sorted(c.items()))))
with open(os.path.join(HERE, 'survey_summary.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(S) + '\n')
print('\n'.join(S))
