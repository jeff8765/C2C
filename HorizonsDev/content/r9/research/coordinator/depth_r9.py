# -*- coding: utf-8 -*-
"""Round 9: per-technology depth of what an Earth city and an orbital city can build (live files, read-only).

    python depth_r9.py            writes into HZ\\content\\r9:
        TECH_DEPTH_R9.tsv            one row per enabled technology of the Nanotech, Transhuman and Stellar eras
        orbital_buildings_now_r9.tsv every live player-built building an orbital city can build
        research\\coordinator\\orb_rows.tsv  every live player-built building with its city kinds
"""
import collections
import csv
import io
import os

import orbmodel_r9 as O

HERE = os.path.dirname(os.path.abspath(__file__))
R9 = os.path.normpath(os.path.join(HERE, '..', '..'))
HZ = O.HZ
M = O.M
LATE = ['C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC']


def read_tsv(p):
    with io.open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


cost_col = {}
for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')):
    cost_col[r['type']] = r['cost_col']
for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')):
    if r.get('cost_col'):
        cost_col[r['type']] = r['cost_col']

T = O.by('tech')


def tname(t):
    v = O.text.get(O.T(T[t], 'Description'))
    return M.clean_name(v) if v else t


def flavors(t):
    e = T[t].tags.get('Flavors')
    out = []
    if e is None:
        return out
    for sub in e:
        if not isinstance(sub.tag, str):
            continue
        ft = fv = None
        for c in sub:
            n = M.ln(c)
            if n == 'FlavorType':
                ft = (c.text or '').strip().replace('FLAVOR_', '')
            elif n == 'iFlavor':
                fv = (c.text or '').strip()
        if ft and fv and fv != '0':
            out.append((ft, int(fv)))
    return sorted(out, key=lambda x: -x[1])


on = collections.defaultdict(list)
for t in O.live:
    i = O.info[t]
    if i['tech']:
        on[i['tech']].append(t)


def adv(t):
    return O.T(O.info[t]['r'], 'Advisor', '-').replace('ADVISOR_', '')[:3]


rows = []
for t, v in O.techs.items():
    if v['dead'] or v['era'] not in LATE:
        continue
    bl = on.get(t, [])
    e = [b for b in bl if b in O.can['earth']]
    c = [b for b in bl if b in O.can['cislunar']]
    d = [b for b in bl if b in O.can['deep_open']]
    da = [b for b in bl if b in O.can['deep_any']]
    orb = [b for b in bl if b in O.can['cislunar'] or b in O.can['deep_any']]
    ea = collections.Counter(adv(b) for b in e)
    rows.append(collections.OrderedDict([
        ('type', t), ('name', tname(t)), ('era', O.ERA_NAME[v['era']]), ('x', v['x']), ('cost_col', cost_col.get(t, '')),
        ('flavors', ' '.join('%s%d' % f for f in flavors(t))),
        ('earth_n', len(e)), ('cis_n', len(c)), ('deep_n', len(d)), ('deep_any_n', len(da)),
        ('earth_wonders', sum(1 for b in e if O.info[b]['cls'] != 'REG')),
        ('orb_wonders', sum(1 for b in orb if O.info[b]['cls'] != 'REG')),
        ('earth_adv', ' '.join('%s%d' % kv for kv in ea.most_common())),
        ('orbital_now', '; '.join(O.name_of(O.info[b]['r']) for b in orb)),
        ('earth_now', '; '.join(O.name_of(O.info[b]['r']) for b in e[:8])),
    ]))
rows.sort(key=lambda r: (int(r['x']), r['type']))
with io.open(os.path.join(R9, 'TECH_DEPTH_R9.tsv'), 'w', encoding='utf-8', newline='') as f:
    f.write(u'\t'.join(rows[0].keys()) + u'\n')
    for r in rows:
        f.write(u'\t'.join(str(x).replace('\t', ' ') for x in r.values()) + u'\n')
print('TECH_DEPTH_R9.tsv', len(rows), 'technologies; without cost_col:', sum(1 for r in rows if not r['cost_col']))

n = 0
with io.open(os.path.join(R9, 'orbital_buildings_now_r9.tsv'), 'w', encoding='utf-8', newline='') as f:
    f.write(u'type\tname\tclass\tsource\tbatch\tera\ttech\ttech_name\tx\tcategories\tcislunar\tdeep_open\tdeep_with_body\tearth\tterrain_gate\tfeature_gate\tneeds_in_city\tadvisor\n')
    for t in O.live:
        i = O.info[t]
        if not (t in O.can['cislunar'] or t in O.can['deep_any']):
            continue
        n += 1
        tech = i['tech']
        f.write(u'\t'.join([
            t, O.name_of(i['r']) or t, i['cls'], i['src'], i['r'].batch or '',
            O.ERA_NAME.get(O.eras[i['era']], '?') if i['era'] >= 0 else '-', tech, tname(tech) if tech in T else '',
            str(O.techs[tech]['x']) if tech in O.techs else '',
            ','.join(sorted(x.replace('MAPCATEGORY_', '') for x in i['cats'])),
            '1' if t in O.can['cislunar'] else '0', '1' if t in O.can['deep_open'] else '0',
            '1' if t in O.can['deep_any'] else '0', '1' if t in O.can['earth'] else '0',
            ','.join(x.replace('TERRAIN_', '') for x in i['or_terr'] + i['and_terr']),
            ','.join(x.replace('FEATURE_', '') for x in i['or_feat']),
            ','.join(x.replace('BUILDING_', '') for x in i['and_b'] + i['or_b']),
            O.T(i['r'], 'Advisor', '').replace('ADVISOR_', '')]) + u'\n')
print('orbital_buildings_now_r9.tsv', n, 'buildings')

with io.open(os.path.join(HERE, 'orb_rows.tsv'), 'w', encoding='utf-8', newline='') as f:
    f.write(u'type\tname\tsrc\tbatch\tera\tcls\ttech\tcats\t' + u'\t'.join(O.cols) + u'\n')
    for t in O.live:
        i = O.info[t]
        f.write(u'\t'.join([t, O.name_of(i['r']) or t, i['src'], i['r'].batch or '',
                            O.ERA_NAME.get(O.eras[i['era']], '?') if i['era'] >= 0 else '-', i['cls'], i['tech'],
                            ','.join(sorted(x.replace('MAPCATEGORY_', '') for x in i['cats']))] +
                           ['1' if t in O.can[c] else '0' for c in O.cols]) + u'\n')
print('orb_rows.tsv', len(O.live))
