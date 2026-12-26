# -*- coding: ascii -*-
"""Batch PB's own rules (read-only). python verify_pb.py  -> last line  VERIFY PB: ERRORS n  WARNINGS m

 V1 quotas: 20 World Wonders + 4 National Wonders (ROUND11_GUIDE 5)
 V2 spread: at least 2 World Wonders in each era Classical .. Information; religion-themed ones after the Renaissance
 V3 one wonder per technology; every technology live (or round-11 plan) at live column 25 or later
 V4 iCost = rule_WW / rule_NW of the cost table at the technology's cost_col (generator rule, guide 4.2)
 V5 every World Wonder at least the core median value per 1,000 hammers of its era (tools\\wonder_rebalance.py
    value model, content\\balance\\era_targets.tsv)
 V6 texts: name, _PEDIA (90-160 words), _STRATEGY (1-2 sentences, no digits) for every Type; ASCII
 V7 art: an icon and a splash row per Type in art_PB.tsv
 V8 sources: every Type has a block in notes_PB.md section 4 and a line in _work\\factcheck_PB.md
 V9 Earth only, never obsolete, World Wonders iMaxGlobalInstances 1 / National Wonders iMaxPlayerInstances 1
"""
import collections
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
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402
import hz_r11  # noqa: E402
import wonder_rebalance as WR  # noqa: E402

BLD = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PB_CIV4BuildingInfos.xml')
TXT = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PB_CIV4GameText.xml')
ART = os.path.join(OUT, 'art_PB.tsv')
NOTES = os.path.join(OUT, 'notes_PB.md')
FACT = os.path.join(HERE, 'factcheck_PB.md')
ERRS, WARNS = [], []
ERA_ORDER = ['C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE', 'C2C_ERA_INDUSTRIAL',
             'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION']
RELIGIOUS = ('KUTHODAW', 'ISTIQLAL', 'VIPASSANA')


def err(m):
    ERRS.append(m)
    print('  ERROR ' + m)


def warn(m):
    WARNS.append(m)
    print('  WARN  ' + m)


def main():
    refs = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
    plan, src = hz_r11.load_tech_plan()
    costs = hz_r9.load_cost_levels()
    targets = {}
    for r in hz_r9.read_tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')) or []:
        targets[r['era']] = float(r['core_median'])
    root = ET.parse(BLD).getroot()
    items = [b for b in root.iter() if WR.local(b.tag) == 'BuildingInfo']
    texts = {}
    for t in ET.parse(TXT).getroot():
        k = {WR.local(c.tag): (c.text or '') for c in t}
        texts[k.get('Tag')] = k.get('English', '')
    art = collections.defaultdict(set)
    for line in io.open(ART, encoding='ascii').read().splitlines()[1:]:
        if line.strip():
            c = line.split('\t')
            art[c[0]].add(c[1])
    notes = io.open(NOTES, encoding='utf-8').read()
    fact = io.open(FACT, encoding='utf-8').read() if os.path.exists(FACT) else ''
    by_era = collections.Counter()
    rel_late = 0
    techs = collections.Counter()
    nww = nnw = 0
    print('%-38s %-3s %-12s %6s %7s %7s' % ('Type', 'cls', 'era', 'cost', 'per1000', 'target'))
    for b in items:
        k = WR.kids(b)
        t = WR.text(k.get('Type'))
        ww = WR.text(k.get('iMaxGlobalInstances')) == '1'
        nw = WR.text(k.get('iMaxPlayerInstances')) == '1'
        if ww == nw:
            err('%s: exactly one of iMaxGlobalInstances / iMaxPlayerInstances must be 1' % t)
        nww += ww
        nnw += nw
        cats = [WR.text(x) for x in k.get('MapCategoryTypes')] if k.get('MapCategoryTypes') is not None else []
        if cats != ['MAPCATEGORY_EARTH']:
            err('%s: map categories %s (Earth only)' % (t, cats))
        if k.get('ObsoleteTech') is not None:
            err('%s: a wonder of this batch never obsoletes' % t)
        tech = WR.text(k.get('PrereqTech'))
        techs[tech] += 1
        if src == 'plan' and tech in plan:
            gx, cc, era = plan[tech]['x'], plan[tech]['cost_col'], hz_r11.era_type(plan[tech]['era'])
        elif tech in refs['techs'] and refs['techs'][tech].get('enabled'):
            r = refs['techs'][tech]
            gx, cc, era = r['gx'], r['x'], r['era']
        else:
            err('%s: technology %s is neither live nor in the round-11 plan' % (t, tech))
            continue
        if gx is None or gx <= hz_r11.CUTOFF:
            err('%s: %s at live column %s (cut-off %d)' % (t, tech, gx, hz_r11.CUTOFF))
        cost = WR.num(k, 'iCost')
        want = costs[int(cc)]['WW' if ww else 'NW']
        if cost != want:
            err('%s: iCost %d, rule %d at cost_col %s' % (t, cost, want, cc))
        per = tgt = 0.0
        if ww:
            by_era[era] += 1
            if era in ERA_ORDER[3:] and any(x in t for x in RELIGIOUS):
                rel_late += 1
            v, parts = WR.value(k, WR.era_index(era))
            per = 1000.0 * v / cost
            tgt = targets.get(era, 0.0)
            if per < tgt:
                err('%s: value %.2f per 1,000 hammers below the %s median %.2f' % (t, per, era, tgt))
        print('%-38s %-3s %-12s %6d %7.2f %7.2f' % (t, 'WW' if ww else 'NW', era.replace('C2C_ERA_', ''), cost, per,
                                                    tgt))
        key = 'TXT_KEY_' + t
        for suf in ('', '_PEDIA', '_STRATEGY'):
            if not texts.get(key + suf, '').strip():
                err('%s: text %s missing' % (t, key + suf))
        for s in (texts.get(key, ''), texts.get(key + '_PEDIA', ''), texts.get(key + '_STRATEGY', '')):
            if any(ord(ch) > 127 for ch in s):
                err('%s: non-ASCII text' % t)
        n = len(texts.get(key + '_PEDIA', '').split())
        if not 90 <= n <= 160:
            err('%s: pedia %d words (90-160)' % (t, n))
        st = texts.get(key + '_STRATEGY', '')
        if re.search(r'\d', st):
            err('%s: digits in the strategy text' % t)
        if len(re.findall(r'[.!?](\s|$)', st)) > 2:
            err('%s: strategy longer than two sentences' % t)
        aid = t[len('BUILDING_'):].lower()
        if art.get(aid) != {'icon', 'splash'}:
            err('%s: art rows %s (icon + splash)' % (t, sorted(art.get(aid, ()))))
        short = t[len('BUILDING_HZ_'):]
        if ('### ' + short) not in notes:
            err('%s: no source block "### %s" in notes_PB.md' % (t, short))
        if short not in fact:
            err('%s: not in _work/factcheck_PB.md' % t)
    for tech, n in techs.items():
        if n > 1:
            err('%s carries %d wonders of this batch' % (tech, n))
    if nww != 20 or nnw != 4:
        err('quota: %d World Wonders, %d National Wonders (20 + 4)' % (nww, nnw))
    for e in ERA_ORDER:
        if by_era[e] < 2:
            err('spread: %d World Wonders in %s (at least 2)' % (by_era[e], e))
    if rel_late < 3:
        warn('only %d religion-themed World Wonders after the Renaissance' % rel_late)
    print('World Wonders by era: ' + ', '.join('%s %d' % (e.replace('C2C_ERA_', ''), by_era[e]) for e in ERA_ORDER))
    print('VERIFY PB: ERRORS %d  WARNINGS %d' % (len(ERRS), len(WARNS)))
    return 1 if ERRS else 0


if __name__ == '__main__':
    sys.exit(main())
