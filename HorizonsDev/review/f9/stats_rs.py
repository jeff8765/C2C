# -*- coding: utf-8 -*-
"""Reviewer step 1: compare every numeric effect of the new buildings with live buildings of the same era and class."""
import os, re, sys, csv, collections, glob, json
from lxml import etree

S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
OUT = os.path.join(S, 'review', 'f9')
IDENT = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$')
NUM = re.compile(r'^-?\d+(\.\d+)?$')
POSITIONAL = {'iCommerce', 'iYield', 'iCommercePercent'}
SKIP = {'iCost', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier',
        'iMaxGlobalInstances', 'iMaxPlayerInstances', 'iMaxTeamInstances', 'iConquestProb', 'fVisibilityPriority',
        'iAsset', 'iAIWeight', 'iFlavor', 'iHurryCostModifier', 'iMinAreaSize', 'iPrereqPopulation', 'iPrereqNumOfBuilding',
        'bPrereqTerrain', 'CommerceChangeDoubleTimes', 'iNumTeamShare'}
ERA_ORDER = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
             'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
             'C2C_ERA_GALACTIC', 'C2C_ERA_COSMIC', 'C2C_ERA_TRANSCENDENT', 'C2C_ERA_FUTURE']


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def kids(el):
    return [c for c in el if ln(c)]


def parse(path):
    p = etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)
    return etree.parse(path, p).getroot()


def techs():
    m = {}
    for f in [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')] + glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*TechInfos*.xml'), recursive=True):
        try:
            r = parse(f)
        except Exception:
            continue
        for t in r.iter():
            if ln(t) == 'TechInfo':
                d = {ln(c): (c.text or '').strip() for c in kids(t)}
                if d.get('Type'):
                    m[d['Type']] = (d.get('Era'), int(d.get('iGridX') or 0))
    return m


def leaves(info):
    """yield (key, value) for each numeric leaf; key aggregates over identifiers except property types."""
    out = []

    def walk(el, path):
        ks = kids(el)
        if not ks:
            return
        counts = collections.Counter(ln(c) for c in ks)
        idx = collections.Counter()
        # property type or bonus/unit identifier for keying
        prop = None
        for c in ks:
            if ln(c) in ('PropertyType',):
                prop = (c.text or '').strip()
        for c in ks:
            n = ln(c)
            sub = kids(c)
            if sub:
                walk(c, path + [n])
                continue
            v = (c.text or '').strip()
            if not NUM.match(v):
                continue
            if n in SKIP and len(path) == 0:
                continue
            if n in SKIP:
                continue
            k = n
            if counts[n] > 1 or n in POSITIONAL:
                k = '%s[%d]' % (n, idx[n])
                idx[n] += 1
            key = '/'.join(path + [k])
            if prop:
                key += '{%s}' % prop
            fv = float(v)
            if fv != 0:
                out.append((key, fv))
    walk(info, [])
    return out


def main():
    T = techs()
    rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
    live = {r['Type']: r for r in rows if r['Buildable'] == '1'}
    files = sorted(set(r['SourceFile'] for r in live.values()))
    dist = collections.defaultdict(list)          # (era, cls, key) -> values
    dist_all = collections.defaultdict(list)      # (cls, key) -> [(era,val,type)]
    seen = set()
    for f in files:
        r = parse(os.path.join(MOD, f))
        for info in r.iter():
            if ln(info) != 'BuildingInfo':
                continue
            ty = None
            for c in kids(info):
                if ln(c) == 'Type':
                    ty = (c.text or '').strip()
            if ty not in live or ty in seen:
                continue
            seen.add(ty)
            row = live[ty]
            era = row['EffEra'] or row['TechEra']
            if era and not era.startswith('C2C_ERA_'):
                era = 'C2C_ERA_' + era
            cls = row['Class']
            for k, v in leaves(info):
                dist[(era, cls, k)].append(v)
                dist_all[(cls, k)].append((era, v, ty))
    # new
    report = []
    flags = []
    for bf in sorted(glob.glob(os.path.join(S, 'staging', '*', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml'))):
        batch = bf.split(os.sep)[-4]
        r = parse(bf)
        for info in r.iter():
            if ln(info) != 'BuildingInfo':
                continue
            d = {ln(c): (c.text or '').strip() for c in kids(info)}
            ty = d.get('Type')
            cls = 'WW' if d.get('iMaxGlobalInstances') == '1' else ('NW' if d.get('iMaxPlayerInstances') == '1' else 'REG')
            era, gx = T.get(d.get('PrereqTech'), (None, 0))
            report.append('== %s %s %s %s x%d' % (batch, ty, cls, era, gx))
            for k, v in leaves(info):
                vals = sorted(abs(x) for x in dist.get((era, cls, k), []))
                n = len(vals)
                if n:
                    p90 = vals[int(0.9 * (n - 1))]
                    med = vals[n // 2]
                    mx = vals[-1]
                    s = 'n=%d med=%g p90=%g max=%g' % (n, med, p90, mx)
                else:
                    allv = dist_all.get((cls, k), [])
                    near = sorted(allv, key=lambda t: abs(ERA_ORDER.index(t[0]) - ERA_ORDER.index(era)) if t[0] in ERA_ORDER and era in ERA_ORDER else 99)[:6]
                    s = 'NO same-era/class precedent; class-wide n=%d; nearest: %s' % (len(allv), ', '.join('%s:%g(%s)' % (e[8:11], x, t[9:30]) for e, x, t in near))
                flag = ''
                if not n:
                    flag = 'NOPREC'
                elif abs(v) > 2 * p90 and abs(v) > 1:
                    flag = 'HIGH'
                line = '  %-6s %-70s %8g   %s' % (flag, k, v, s)
                report.append(line)
                if flag:
                    flags.append('%s %s %s %s | %s' % (batch, ty, cls, era, line.strip()))
    open(os.path.join(OUT, 'stats_full.txt'), 'w').write('\n'.join(report))
    open(os.path.join(OUT, 'stats_flags.txt'), 'w').write('\n'.join(flags))
    # rare tag usage across new entries
    tagcount = collections.Counter()
    tagusers = collections.defaultdict(list)
    for bf in sorted(glob.glob(os.path.join(S, 'staging', '*', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml'))):
        batch = bf.split(os.sep)[-4]
        for info in parse(bf).iter():
            if ln(info) != 'BuildingInfo':
                continue
            ty = [c.text for c in kids(info) if ln(c) == 'Type'][0]
            for c in kids(info):
                tagcount[ln(c)] += 1
                tagusers[ln(c)].append(batch + ':' + ty[12:])
    with open(os.path.join(OUT, 'rare_tags.txt'), 'w') as fh:
        for t, c in sorted(tagcount.items(), key=lambda x: x[1]):
            if c < 10:
                fh.write('%-36s %3d  %s\n' % (t, c, ' '.join(tagusers[t])))
    print(len(flags), 'flags')


main()
