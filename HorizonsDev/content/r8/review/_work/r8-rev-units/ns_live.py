# -*- coding: utf-8 -*-
"""Reviewer check: the live entries of the units NS merges into (all files that define or merge them)."""
import os, re, io, glob, csv

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
NS = os.path.join(HZ, 'staging', 'NS', 'subcombats_NS.tsv')
want = []
for row in csv.reader(io.open(NS, encoding='utf-8'), delimiter='\t'):
    if row and row[0] == 'unit':
        want.append(row[1])
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*CIV4UnitInfos.xml'))
files += glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*_CIV4UnitInfos.xml'), recursive=True)


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


defs = {}
for f in files:
    s = blank(io.open(f, encoding='utf-8', errors='replace').read())
    for m in re.finditer(r'<UnitInfo>(.*?)</UnitInfo>', s, re.S):
        b = m.group(1)
        t = re.search(r'<Type>(.*?)</Type>', b)
        if t and t.group(1) in want:
            defs.setdefault(t.group(1), []).append((os.path.relpath(f, os.path.join(MOD, 'Assets')), b))


def g(b, tag):
    m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b, re.S)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''


def lst(b, tag, item):
    m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b, re.S)
    return re.findall(r'<%s>(.*?)</%s>' % (item, item), m.group(1)) if m else []


for t in want:
    for f, b in defs.get(t, []):
        print('%-34s %-48s C=%s AI=%s c=%s def=%s dom=%s subs=%s cats=%s upk=%s form=%s actions=%d' % (
            t, f, g(b, 'Combat').replace('UNITCOMBAT_', ''), g(b, 'DefaultUnitAI').replace('UNITAI_', ''), g(b, 'iCombat'),
            g(b, 'bOnlyDefensive'), g(b, 'Domain').replace('DOMAIN_', ''),
            ','.join(x.replace('UNITCOMBAT_', '') for x in lst(b, 'SubCombatTypes', 'SubCombatType')),
            ','.join(x.replace('MAPCATEGORY_', '') for x in lst(b, 'MapCategoryTypes', 'MapCategoryType')),
            g(b, 'iBaseUpkeep'), g(b, 'FormationType'), len(re.findall('<Action>', b))))
