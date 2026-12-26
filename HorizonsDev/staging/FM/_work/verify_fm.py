# -*- coding: ascii -*-
"""Own check of batch FM (brief, step 5): every FM plan row of content\\r17\\research\\thin_techs_r17.tsv has at least
`need` staged buildings homed on it, every staged PrereqTech is an FM plan technology, the batch stays within
floor(need x 1.15), at least a quarter are wonders, at least a third of the ordinary buildings carry production, and
every item has its three texts and its art rows. Read only.   python -B verify_fm.py   (exit 1 on a failure)"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FM = os.path.dirname(HERE)
R17 = os.path.normpath(os.path.join(FM, '..', '..'))
PLAN = os.path.join(R17, 'research', 'thin_techs_r17.tsv')
XML = os.path.join(FM, 'Modules', 'Horizons', 'Horizons_FM_CIV4BuildingInfos.xml')
TXT = os.path.join(FM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FM_CIV4GameText.xml')
ART = os.path.join(HERE, 'art_FM.tsv')


def main():
    rows = [l.rstrip('\n').split('\t') for l in io.open(PLAN, encoding='utf-8')]
    head = rows[0]
    plan = {}
    for r in rows[1:]:
        d = dict(zip(head, r))
        if d.get('batch') == 'FM':
            plan[d['tech']] = int(d['need'])
    x = io.open(XML, encoding='ascii').read()
    blocks = re.findall(r'<BuildingInfo>(.*?)</BuildingInfo>', x, re.S)
    home, kinds, prod, bad = {}, {'ORD': 0, 'NW': 0, 'WW': 0}, 0, []
    types = []
    for b in blocks:
        t = re.search(r'<Type>(\w+)</Type>', b).group(1)
        types.append(t)
        tech = re.search(r'<PrereqTech>(\w+)</PrereqTech>', b).group(1)
        if tech not in plan:
            bad.append('%s: PrereqTech %s is not an FM plan technology' % (t, tech))
        home[tech] = home.get(tech, 0) + 1
        k = 'WW' if '<iMaxGlobalInstances>' in b else 'NW' if '<iMaxPlayerInstances>' in b else 'ORD'
        kinds[k] += 1
        if k == 'ORD':
            ys = re.findall(r'<(?:YieldChanges|YieldModifiers|BonusYieldModifiers)>(.*?)</(?:YieldChanges|YieldModifiers|BonusYieldModifiers)>', b, re.S)
            if any(len(re.findall(r'<iYield>(-?\d+)</iYield>', y)) > 1 and int(re.findall(r'<iYield>(-?\d+)</iYield>', y)[1]) > 0 for y in ys):
                prod += 1
    for tech, need in sorted(plan.items()):
        if home.get(tech, 0) < need:
            bad.append('%s: %d staged, need %d' % (tech, home.get(tech, 0), need))
    need = sum(plan.values())
    if len(blocks) > int(need * 1.15):
        bad.append('batch %d above floor(%d x 1.15)' % (len(blocks), need))
    if 4 * (kinds['NW'] + kinds['WW']) < len(blocks):
        bad.append('wonders under a quarter')
    if 3 * prod < kinds['ORD']:
        bad.append('production on %d of %d ordinary buildings, under a third' % (prod, kinds['ORD']))
    tx = io.open(TXT, encoding='ascii').read()
    art = io.open(ART, encoding='ascii').read()
    for t in types:
        for suf in ('', '_PEDIA', '_STRATEGY'):
            if '<Tag>TXT_KEY_%s%s</Tag>' % (t, suf) not in tx:
                bad.append('%s: text %s missing' % (t, suf or 'name'))
        aid = 'hz_' + t[len('BUILDING_HZ_'):].lower()
        if not re.search(r'^%s\ticon\t' % aid, art, re.M):
            bad.append('%s: no icon row' % t)
        if re.search(r'<Type>%s</Type>\s*<iMax(?:Global|Player)Instances>' % t, x) and not re.search(r'^%s\tsplash\t' % aid, art, re.M):
            bad.append('%s: no splash row' % t)
        if re.search(r'<Type>%s</Type>\s*<iMax(?:Global|Player)Instances>' % t, x) and not re.search(
                r'<Type>%s</Type>(?:(?!</BuildingInfo>).)*<MovieDefineTag>ART_DEF_MOVIE_%s</MovieDefineTag>'
                % (t, t[len('BUILDING_'):]), x, re.S):
            bad.append('%s: no MovieDefineTag' % t)
    print('FM plan rows %d, need %d, staged %d (ORD %d, NW %d, WW %d), rows met %d, production %d of %d ordinary'
          % (len(plan), need, len(blocks), kinds['ORD'], kinds['NW'], kinds['WW'],
             sum(1 for t, n in plan.items() if home.get(t, 0) >= n), prod, kinds['ORD']))
    for b in bad:
        print('FAIL ' + b)
    print('VERIFY FM: %s' % ('PASS' if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
