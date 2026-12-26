# -*- coding: ascii -*-
"""Batch PF's own rules (read-only).   python verify_pf.py

1. counts: 20 World Wonders + 4 National Wonders; at least 2 World Wonders in each era Classical..Information;
   one wonder per technology in the batch
2. every main technology live (or a round-11 plan technology) at live column 25 or later
3. price = house rule at the technology's cost_col (gen_pf.cost_of), class tags (iMaxGlobal / iMaxPlayer, bNeverCapture)
4. World Wonder value per 1,000 hammers >= the core era median (tools/wonder_rebalance.py value(), era_targets.tsv)
5. every Description / Civilopedia / Strategy key has its text; pedia 90-160 words; strategy 1-2 sentences, no digits
6. every building gets an icon and a splash row in art_PF.tsv
7. every wonder has a source line in notes_PF.md (section "Sources", a line starting with its Type)
8. every type named in the XML lists exists in the installed game (names_existing_r11.tsv)
Last line: VERIFY PF: n errors
"""
import csv
import glob
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, 'tools'))
import gen_pf  # noqa: E402
import wonder_rebalance as WR  # noqa: E402  (read-only: value model)

ERR = []


def err(s):
    ERR.append(s)
    print('ERROR ' + s)


def local(t):
    return t.split('}')[-1]


def tech_table():
    out = {}
    for p in [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'),
              os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')]:
        for t in ET.parse(p).getroot().iter():
            if local(t.tag) != 'TechInfo':
                continue
            d = dict((local(c.tag), (c.text or '').strip()) for c in t)
            out[d.get('Type')] = (int(d.get('iGridX') or 0), d.get('Era', ''), d.get('bDisable') == '1')
    for k, r in gen_pf.PLAN_ROWS.items():
        if r.get('round') == '11' and k not in out:
            out[k] = (int(r.get('x_new') or 0), 'C2C_ERA_' + r.get('era', '').upper(), False)
    return out


def main():
    techs = tech_table()
    targets = dict((r['era'], float(r['core_median'])) for r in gen_pf.read_tsv(
        os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))
    names = set()
    with io.open(os.path.join(HZ, 'content', 'r11', 'names_existing_r11.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            names.add(r['type'])
    xml = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PF_CIV4BuildingInfos.xml')
    root = ET.parse(xml).getroot()
    texts = {}
    for t in ET.parse(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons',
                                   'Horizons_PF_CIV4GameText.xml')).getroot():
        d = dict((local(c.tag), c.text or '') for c in t)
        texts[d.get('Tag')] = d.get('English', '')
    art = gen_pf.read_tsv(os.path.join(OUT, 'art_PF.tsv'))
    notes = io.open(os.path.join(OUT, 'notes_PF.md'), encoding='utf-8').read()
    src = notes.split('## 3. Sources', 1)[1] if '## 3. Sources' in notes else ''
    bykey = dict(('BUILDING_' + b['key'], b) for b in gen_pf.B)
    nww = nnw = 0
    per_era = {}
    seen_tech = {}
    for bi in root.iter():
        if local(bi.tag) != 'BuildingInfo':
            continue
        k = dict((local(c.tag), c) for c in bi)
        t = k['Type'].text
        b = bykey.get(t)
        if b is None:
            err('%s not in the generator table' % t)
            continue
        tech = k['PrereqTech'].text
        if tech in seen_tech:
            err('%s and %s share %s' % (t, seen_tech[tech], tech))
        seen_tech[tech] = t
        if tech not in techs:
            err('%s: unknown technology %s' % (t, tech))
            continue
        x, era, dis = techs[tech]
        if dis or x < 25:
            err('%s: %s at column %d (disabled %s)' % (t, tech, x, dis))
        cost, cc = gen_pf.cost_of(dict(b, ptech=tech))
        if int(k['iCost'].text) != cost:
            err('%s: iCost %s != rule %d' % (t, k['iCost'].text, cost))
        if b['nw']:
            nnw += 1
            if 'iMaxPlayerInstances' not in k or 'bNeverCapture' not in k or 'iMaxGlobalInstances' in k:
                err('%s: national wonder tags' % t)
        else:
            nww += 1
            if 'iMaxGlobalInstances' not in k or 'iMaxPlayerInstances' in k:
                err('%s: world wonder tags' % t)
            per_era[era] = per_era.get(era, 0) + 1
            v, parts = WR.value(k, WR.era_index(era))
            per_k = v / float(cost) * 1000.0
            tgt = targets.get(era, 0.0)
            flag = 'ok' if per_k >= tgt else 'LOW'
            print('  %-48s %-22s value %6.1f  per 1000 %5.2f  target %5.2f  %s' % (
                t, era.replace('C2C_ERA_', ''), v, per_k, tgt, flag))
            if per_k < tgt:
                err('%s: value %.2f per 1000 hammers below the %s median %.2f' % (t, per_k, era, tgt))
        for tag in ('Description', 'Civilopedia', 'Strategy'):
            key = k[tag].text
            if not texts.get(key):
                err('%s: text %s missing' % (t, key))
        ped = texts.get(k['Civilopedia'].text, '')
        n = len(ped.split())
        if not 90 <= n <= 160:
            err('%s: pedia %d words' % (t, n))
        st = texts.get(k['Strategy'].text, '')
        if re.search(r'\d', st) or not 1 <= st.count('.') <= 2:
            err('%s: strategy rule' % t)
        aid = b['key'].lower()
        kinds = set(r['kind'] for r in art if r['id'] == aid)
        if kinds != set(['icon', 'splash']):
            err('%s: art rows %s' % (t, sorted(kinds)))
        if not re.search(r'^- %s\b' % re.escape(t), src, re.M):
            err('%s: no source line in notes_PF.md section 3' % t)
        for el in bi.iter():
            v = (el.text or '').strip()
            if re.match(r'^(BUILDING|BONUS|SPECIALIST|UNIT|PROPERTY)_[A-Z0-9_]+$', v) and local(el.tag) != 'Type':
                if v not in names and not v.startswith('PROPERTY_'):
                    err('%s: unknown type %s in %s' % (t, v, local(el.tag)))
    if nww != 20 or nnw != 4:
        err('counts: %d World Wonders, %d National Wonders (want 20 + 4)' % (nww, nnw))
    for e in ('CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION'):
        if per_era.get('C2C_ERA_' + e, 0) < 2:
            err('era %s has %d World Wonders' % (e, per_era.get('C2C_ERA_' + e, 0)))
    print('World Wonders per era: %s' % ', '.join('%s %d' % (e.replace('C2C_ERA_', ''), n)
                                                   for e, n in sorted(per_era.items(), key=lambda x: WR.era_index(x[0]))))
    print('VERIFY PF: %d errors' % len(ERR))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
