# -*- coding: ascii -*-
"""Batch PG's own checks (ROUND11_GUIDE 4.3 / 5, PRIMER 4.2 / 4.3), read-only.

    python verify_pg.py

Reads the STAGED XML (not the generator's table) and checks:
  quotas        20 World Wonders + 4 National Wonders; at least 2 World Wonders in each era Classical..Information,
                and the Information era has the most
  cut-off       every PrereqTech at live column 25 or later (DECISIONS_R11 3); a round-11 tech only if it is in the
                plan (TECH_PLAN_R11.tsv round 11)
  one per tech  no two items of the batch on one technology
  price         iCost = house rule at the technology's cost_col (rule_WW / rule_NW), read through gen_pg's loaders
  class tags    WW: iMaxGlobalInstances 1, iConquestProb 100, bNukeImmune, MovieDefineTag; NW: iMaxPlayerInstances 1,
                bNeverCapture, MovieDefineTag; both: MAPCATEGORY_EARTH
  value         World Wonders reach the core era median (content\\balance\\era_targets.tsv) with the model of
                tools\\wonder_rebalance.py (value per 1,000 hammers)
  texts         name, _PEDIA (90-160 words), _STRATEGY (1-2 sentences, no digits) per item, ASCII, no % < > &
  art           an icon and a splash row per item in art_PG.tsv
  sources       every item has a "### <display name>" block in notes_PG.md section Sources with at least one URL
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
import gen_pg  # noqa: E402  (tables and loaders only; main() is not run)
import wonder_rebalance as wr  # noqa: E402  (read-only: the value model)

BLD = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PG_CIV4BuildingInfos.xml')
TXT = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PG_CIV4GameText.xml')
ART = os.path.join(OUT, 'art_PG.tsv')
NOTES = os.path.join(OUT, 'notes_PG.md')
TARGETS = os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')
ERAS = ['C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE', 'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC',
        'C2C_ERA_INFORMATION']

errors, notes = [], []


def err(m):
    errors.append(m)


def main():
    root = ET.parse(BLD).getroot()
    items = [wr.kids(b) for b in root.iter() if wr.local(b.tag) == 'BuildingInfo']
    texts = {}
    for t in ET.parse(TXT).getroot():
        k = {wr.local(c.tag): (c.text or '') for c in t}
        texts[k.get('Tag')] = k.get('English', '')
    raw = io.open(TXT, encoding='ascii').read()      # raises on non-ASCII bytes
    targets = {r['era']: float(r['core_median']) for r in csv.DictReader(io.open(TARGETS), delimiter='\t')}
    names = {}
    ww_era, techs = {}, {}
    for k in items:
        t = wr.text(k.get('Type'))
        ww = wr.text(k.get('iMaxGlobalInstances')) == '1'
        nw = wr.text(k.get('iMaxPlayerInstances')) == '1'
        if ww == nw:
            err('%s: neither or both of WW / NW' % t)
        tech = wr.text(k.get('PrereqTech'))
        if tech in techs:
            err('%s: shares %s with %s' % (t, tech, techs[tech]))
        techs[tech] = t
        d = gen_pg.TECHS.get(tech)
        if not d or not d['enabled']:
            err('%s: tech %s unknown or disabled' % (t, tech))
            continue
        if d['src'] == 'live' and tech.startswith('TECH_HZ_') and tech in gen_pg.PLAN11:
            err('%s: %s both live and round 11?' % (t, tech))
        if d['x'] <= gen_pg.CUTOFF:
            err('%s: %s at column %d (cut-off %d)' % (t, tech, d['x'], gen_pg.CUTOFF))
        rule = gen_pg.COSTS[d['cost_col']]['WW' if ww else 'NW']
        if wr.num(k, 'iCost') != rule:
            err('%s: iCost %d != rule %d at cost_col %d' % (t, wr.num(k, 'iCost'), rule, d['cost_col']))
        cats = [wr.text(x) for x in k['MapCategoryTypes']] if k.get('MapCategoryTypes') is not None else []
        if cats != ['MAPCATEGORY_EARTH']:
            err('%s: map categories %s' % (t, cats))
        if not wr.text(k.get('MovieDefineTag')):
            err('%s: no MovieDefineTag' % t)
        if ww:
            for tag, v in (('iConquestProb', '100'), ('bNukeImmune', '1')):
                if wr.text(k.get(tag)) != v:
                    err('%s: %s != %s' % (t, tag, v))
            e = d['era']
            ww_era[e] = ww_era.get(e, 0) + 1
            ei = wr.era_index(e)
            v = wr.value(k, ei)[0]
            r = 1000.0 * v / wr.num(k, 'iCost')
            tgt = targets.get(e)
            flag = 'ok' if tgt is not None and r >= tgt else 'LOW'
            notes.append('value %-40s %-12s %6.2f per 1000 (median %5.2f) %s' % (t, e[8:], r, tgt or 0, flag))
            if flag != 'ok':
                err('%s: value %.2f below the %s median %.2f' % (t, r, e, tgt or 0))
        else:
            if wr.text(k.get('bNeverCapture')) != '1':
                err('%s: NW without bNeverCapture' % t)
        # texts
        n = texts.get('TXT_KEY_' + t)
        p = texts.get('TXT_KEY_' + t + '_PEDIA')
        s = texts.get('TXT_KEY_' + t + '_STRATEGY')
        if not (n and p and s):
            err('%s: a text is missing' % t)
            continue
        names[t] = n
        w = len(p.split())
        if not 90 <= w <= 160:
            err('%s: pedia %d words' % (t, w))
        if re.search(r'\d', s) or len(re.findall(r'[.!?](\s|$)', s)) > 2:
            err('%s: strategy has digits or more than 2 sentences' % t)
        for x in (n, p, s):
            if re.search(r'[%<>&]', x):
                err('%s: bad character in text' % t)
    nww = sum(ww_era.values())
    nnw = len(items) - nww
    if (nww, nnw) != (20, 4):
        err('quota: %d WW + %d NW (want 20 + 4)' % (nww, nnw))
    for e in ERAS:
        if ww_era.get(e, 0) < 2:
            err('spread: %s has %d World Wonders' % (e, ww_era.get(e, 0)))
    if ww_era.get('C2C_ERA_INFORMATION', 0) < max(ww_era.values()):
        err('spread: the Information era is not the heaviest')
    # art
    art = [l.split('\t') for l in io.open(ART, encoding='ascii').read().splitlines()[1:] if l.strip()]
    for t in names:
        i = t[len('BUILDING_'):].lower()
        for kind in ('icon', 'splash'):
            if not any(r[0] == i and r[1] == kind for r in art):
                err('%s: no %s row in art_PG.tsv' % (t, kind))
    # sources
    md = io.open(NOTES, encoding='utf-8').read()
    src = md.split('## 4. Sources', 1)[1].split('\n## ', 1)[0] if '## 4. Sources' in md else ''
    for t, n in names.items():
        m = re.search(r'^### %s\s*$(.*?)(?=^### |\Z)' % re.escape(n), src, re.M | re.S)
        if not m or 'http' not in m.group(1):
            err('%s: no source block "### %s" with a URL in notes_PG.md' % (t, n))
    for l in notes:
        print(l)
    print('eras (WW): ' + ', '.join('%s %d' % (e[8:].title(), ww_era.get(e, 0)) for e in ERAS))
    for e in errors:
        print('ERROR ' + e)
    print('verify_pg: %d items, ERRORS %d' % (len(items), len(errors)))
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
