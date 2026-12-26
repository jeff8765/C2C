# -*- coding: ascii -*-
"""Verifier for batch PA (read-only): reads the STAGED XML, texts, art table and notes (not the generator's table) and
checks the batch's own rules (ROUND11_GUIDE 4.3 / 5, PRIMER 4.2 / 4.3 / 5).

    python verify_pa.py          last line: VERIFY PA: ERRORS n  WARNINGS m
"""
import collections
import csv
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r11  # noqa: E402
import wonder_rebalance as WR  # noqa: E402

BXML = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PA_CIV4BuildingInfos.xml')
TXML = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PA_CIV4GameText.xml')
ART = os.path.join(OUT, 'art_PA.tsv')
NOTES = os.path.join(OUT, 'notes_PA.md')
FACT = os.path.join(HERE, 'factcheck_PA.md')
ERAS_SPREAD = ['C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE', 'C2C_ERA_INDUSTRIAL',
               'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION']
LATE = ['C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION']
ERR, WARN = [], []


def err(m):
    ERR.append(m)
    print('ERROR', m)


def warn(m):
    WARN.append(m)
    print('WARN ', m)


def read_tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def local(t):
    return t.split('}')[-1]


def txt(k, name):
    c = k.get(name)
    return (c.text or '').strip() if c is not None else ''


def main():
    refs = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
    costcol = dict((r['type'], int(float(r['cost_col'])))
                   for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')) if r.get('cost_col'))
    rules = {}
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
        if r.get('rule_WW') and r.get('rule_NW'):
            rules[int(r['cost_col'])] = {'WW': int(r['rule_WW']), 'NW': int(r['rule_NW'])}
    targets = dict((r['era'], float(r['core_median']))
                   for r in read_tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))
    plan, src = hz_r11.load_tech_plan()

    root = ET.parse(BXML).getroot()
    items = [b for b in root.iter() if local(b.tag) == 'BuildingInfo']
    texts = {}
    for t in ET.parse(TXML).getroot():
        k = dict((local(c.tag), (c.text or '')) for c in t)
        texts[k.get('Tag')] = k.get('English', '')
    art = collections.defaultdict(set)
    for r in read_tsv(ART):
        art[r['id']].add(r['kind'])
    notes = io.open(NOTES, encoding='utf-8').read()
    fact = io.open(FACT, encoding='utf-8').read() if os.path.exists(FACT) else ''
    if not fact:
        err('no _work/factcheck_PA.md')

    n = collections.Counter()
    per_era = collections.Counter()
    techs_used = collections.Counter()
    religious_late = 0
    for b in items:
        k = WR.kids(b)
        t = txt(k, 'Type')
        ww = txt(k, 'iMaxGlobalInstances') == '1'
        nw = txt(k, 'iMaxPlayerInstances') == '1'
        cls = 'WW' if ww else ('NW' if nw else '?')
        n[cls] += 1
        if cls == '?':
            err('%s: neither a World nor a National Wonder' % t)
            continue
        tech = txt(k, 'PrereqTech')
        if tech in plan and plan[tech].get('cost_col'):
            x, era, cc = plan[tech]['x'], hz_r11.era_type(plan[tech]['era']), plan[tech]['cost_col']
            live_x = None
        elif tech in refs['techs']:
            info = refs['techs'][tech]
            x, era, cc, live_x = info['gx'], info['era'], costcol.get(tech), info['gx']
            if not info.get('enabled'):
                err('%s: technology %s is disabled' % (t, tech))
        else:
            err('%s: unknown technology %s' % (t, tech))
            continue
        if live_x is not None and live_x < 25:
            err('%s: %s at live column %s (cut-off 24)' % (t, tech, live_x))
        cost = int(txt(k, 'iCost') or 0)
        want = rules[cc]['WW' if ww else 'NW']
        if cost != want:
            err('%s: iCost %d, house rule %s at cost_col %s = %d' % (t, cost, cls, cc, want))
        if ww:
            per_era[era] += 1
            techs_used[tech] += 1
            v = WR.value(k, WR.era_index(era))[0]
            per = 1000.0 * v / cost
            if per < targets[era] - 1e-9:
                err('%s: value %.2f per 1,000 hammers below the %s median %.2f' % (t, per, era, targets[era]))
            for tag in ('iConquestProb', 'bNukeImmune', 'MovieDefineTag', 'fVisibilityPriority', 'iAsset'):
                if not txt(k, tag):
                    err('%s: World Wonder without %s' % (t, tag))
            fl = [(txt(WR.kids(f), 'FlavorType'), int(txt(WR.kids(f), 'iFlavor'))) for f in k['Flavors']]
            top = max(fl, key=lambda f: f[1])[0] if fl else ''
            if top == 'FLAVOR_RELIGION' and era in LATE:
                religious_late += 1
            if era not in ERAS_SPREAD:
                err('%s: World Wonder in %s (the batch spans Classical to Information)' % (t, era))
        else:
            if txt(k, 'bNeverCapture') != '1':
                err('%s: National Wonder without bNeverCapture' % t)
            if not txt(k, 'MovieDefineTag'):
                err('%s: National Wonder without MovieDefineTag' % t)
        cats = [x.text for x in k['MapCategoryTypes']] if 'MapCategoryTypes' in k else []
        if cats != ['MAPCATEGORY_EARTH']:
            err('%s: MapCategoryTypes %s' % (t, cats))
        if txt(k, 'iHurryCostModifier') != '100':
            err('%s: iHurryCostModifier is not 100' % t)
        # texts
        base = 'TXT_KEY_' + t
        for key in (base, base + '_PEDIA', base + '_STRATEGY'):
            if key not in texts:
                err('%s: text %s missing' % (t, key))
        ped = texts.get(base + '_PEDIA', '')
        st = texts.get(base + '_STRATEGY', '')
        w = len(ped.split())
        if not 90 <= w <= 160:
            err('%s: pedia %d words (90-160)' % (t, w))
        ns = len([s for s in re.split(r'(?<=[.!?])\s+', st.strip()) if s])
        if ns > 2 or re.search(r'\d', st):
            err('%s: strategy must be 1-2 sentences without digits' % t)
        for s in (ped, st, texts.get(base, '')):
            if any(ord(ch) > 127 for ch in s) or '%' in s:
                err('%s: non-ASCII or percent sign in a text' % t)
        # art
        aid = t.replace('BUILDING_', '').lower()
        if art.get(aid) != {'icon', 'splash'}:
            err('%s: art_PA.tsv needs one icon and one splash row for %s' % (t, aid))
        # sources
        if not re.search(r'^\s*[-*] *`?%s`?' % re.escape(t), notes, re.M):
            err('%s: no source line in notes_PA.md (a list item starting with the Type)' % t)
        if fact and t not in fact:
            err('%s: not covered in factcheck_PA.md' % t)

    if n['WW'] != 20 or n['NW'] != 4:
        err('quota: %d World and %d National Wonders (20 + 4)' % (n['WW'], n['NW']))
    for e in ERAS_SPREAD:
        if per_era[e] < 2:
            err('spread: %d World Wonders in %s (at least 2)' % (per_era[e], e))
    for tch, c in techs_used.items():
        if c > 1:
            err('%s carries %d World Wonders of this batch (one per technology)' % (tch, c))
    if religious_late < 2:
        err('only %d religion-themed World Wonders after the Renaissance' % religious_late)
    print('PA: %d WW, %d NW; per era %s; religion-themed after the Renaissance: %d; plan source %s'
          % (n['WW'], n['NW'], ', '.join('%s %d' % (e.replace('C2C_ERA_', '').title(), per_era[e])
                                          for e in ERAS_SPREAD), religious_late, src))
    print('VERIFY PA: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
