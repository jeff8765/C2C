# -*- coding: ascii -*-
"""Batch PC's own rules (read-only).   python verify_pc.py

Checks the GENERATED files against the generator table and the round-11 rules for a wonder batch (guide 5):
quotas (20 WW + 4 NW), era spread (2+ WW in each era Classical-Information), cut-off (live column 25+), one wonder
per technology, prices = rule at cost_col (re-read independently), every text key present, pedia / strategy windows,
no digits in Strategy, World Wonder value per 1,000 hammers >= the era's core median (tools\\wonder_rebalance.py's
model value()), and a source line in notes_PC.md for every item. Last line: VERIFY PC: ERRORS n WARNINGS m.
"""
import csv
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, 'tools'))
import gen_pc  # noqa: E402
import wonder_rebalance as wr  # noqa: E402

ERR, WARN = [], []
ERAS = ['CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION']


def tsv(p):
    with io.open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def local(t):
    return t.split('}')[-1]


def main():
    bfile = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PC_CIV4BuildingInfos.xml')
    tfile = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PC_CIV4GameText.xml')
    root = ET.parse(bfile).getroot()
    ents = [b for b in root.iter() if local(b.tag) == 'BuildingInfo']
    texts = {}
    for t in ET.parse(tfile).getroot():
        k = {local(x.tag): (x.text or '') for x in t}
        texts[k.get('Tag')] = k.get('English', '')
    live = {r['Type']: r for r in tsv(os.path.join(HZ, 'content', 'r11', 'research', 'save_techs.tsv'))}
    targets = {r['era']: float(r['core_median']) for r in tsv(os.path.join(HZ, 'content', 'balance',
                                                                             'era_targets.tsv'))}
    notes = io.open(os.path.join(OUT, 'notes_PC.md'), encoding='utf-8').read()
    src = notes.split('## 5. Sources', 1)[1] if '## 5. Sources' in notes else ''
    table = {('BUILDING_' + b['key']): b for b in gen_pc.B}

    ww = [e for e in ents if 'iMaxGlobalInstances' in wr.kids(e)]
    nw = [e for e in ents if 'iMaxPlayerInstances' in wr.kids(e)]
    if len(ww) != 20 or len(nw) != 4:
        ERR.append('quota: %d WW, %d NW (want 20 + 4)' % (len(ww), len(nw)))
    per_era = dict((e, 0) for e in ERAS)
    seen_tech = set()
    rows = []
    for e in ents:
        k = wr.kids(e)
        t = wr.text(k.get('Type'))
        b = table.get(t)
        if b is None:
            ERR.append('%s not in the generator table' % t)
            continue
        tech = wr.text(k.get('PrereqTech'))
        if tech in seen_tech:
            ERR.append('%s: second wonder on %s' % (t, tech))
        seen_tech.add(tech)
        lt = live.get(tech)
        if lt is None or lt.get('enabled') != '1':
            if tech not in gen_pc.PLAN11:
                ERR.append('%s: %s is neither a live enabled tech nor in the round-11 plan' % (t, tech))
            era = b['era']
        else:
            col = int(lt['iGridX'])
            era = lt['era'].replace('C2C_ERA_', '')
            if col <= 24:
                ERR.append('%s: %s at live column %d (cut-off 24)' % (t, tech, col))
            if era != b['era']:
                ERR.append('%s: table era %s, tech era %s' % (t, b['era'], era))
        # price, re-read independently
        cost = int(wr.text(k.get('iCost')))
        want, cc = gen_pc.cost_of(b)
        if cost != want:
            ERR.append('%s: iCost %d, rule %d at cost_col %s' % (t, cost, want, cc))
        # texts
        for suf in ('', '_PEDIA', '_STRATEGY'):
            key = 'TXT_KEY_' + t + suf
            if not texts.get(key):
                ERR.append('%s: text %s missing' % (t, key))
        ped = texts.get('TXT_KEY_' + t + '_PEDIA', '')
        st = texts.get('TXT_KEY_' + t + '_STRATEGY', '')
        n = len(ped.split())
        if not 90 <= n <= 160:
            WARN.append('%s: pedia %d words (90-160)' % (t, n))
        if re.search(r'\d', st):
            ERR.append('%s: digits in Strategy' % t)
        if len(re.findall(r'[.!?](\s|$)', st)) > 2:
            WARN.append('%s: Strategy has more than two sentences' % t)
        if wr.text(k.get('MovieDefineTag')) == '':
            ERR.append('%s: no MovieDefineTag' % t)
        if 'BUILDING_' + b['key'] not in src and b['key'] not in src:
            ERR.append('%s: no source entry in notes_PC.md section 5' % t)
        # value
        ei = wr.era_index('C2C_ERA_' + era)
        v, parts = wr.value(k, ei)
        r = 1000.0 * v / cost
        is_ww = 'iMaxGlobalInstances' in k
        tgt = targets.get('C2C_ERA_' + era)
        if is_ww:
            per_era[era] = per_era.get(era, 0) + 1
            if tgt is not None and r < tgt:
                ERR.append('%s: value %.2f per 1000 below the %s core median %.2f' % (t, r, era, tgt))
        rows.append((t, era, 'WW' if is_ww else 'NW', cost, v, r, tgt))
    for era in ERAS:
        if per_era.get(era, 0) < 2:
            ERR.append('era %s has %d World Wonders (want 2+)' % (era, per_era.get(era, 0)))
    for t, era, cls, cost, v, r, tgt in rows:
        print('%-42s %-11s %s cost %6d value %6.1f per1000 %5.2f (era median %s)' % (
            t, era, cls, cost, v, r, '%.2f' % tgt if tgt else '-'))
    print('World Wonders per era: ' + ', '.join('%s %d' % (e.title(), per_era[e]) for e in ERAS))
    for w in WARN:
        print('WARN  ' + w)
    for x in ERR:
        print('ERROR ' + x)
    print('VERIFY PC: ERRORS %d WARNINGS %d' % (len(ERR), len(WARN)))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
