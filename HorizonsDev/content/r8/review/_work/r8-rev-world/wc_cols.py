# For every WC culture: wonder tech (col, era), unit tech, obsolete tech, upgrade targets' techs; Help's era word.
import csv
import glob
import os
import sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
sys.path.insert(0, os.path.join(HZ, 'staging', 'WC', '_work'))
from wc_table import CULTURES  # noqa

COL = {r['type']: int(r['cost_col']) for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t')}
TREE = {r['type']: r for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t')}


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return (c.text or '').strip()
    return None


files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*UnitInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*UnitInfos.xml'), recursive=True)
LIVE = {}
for f in files:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception:
        continue
    for u in root.iter():
        if ln(u) == 'UnitInfo':
            t = kid(u, 'Type')
            if t and t not in LIVE:
                LIVE[t] = u
P = os.path.join(HZ, 'staging', 'WC', 'Modules', 'Horizons', 'Horizons_WC_CIV4UnitInfos.xml')
ST = {}
for u in etree.parse(P, etree.XMLParser(remove_comments=True)).getroot().iter():
    if ln(u) == 'UnitInfo':
        ST[kid(u, 'Type')] = u


def tinfo(t):
    if not t:
        return '-'
    r = TREE.get(t, {})
    return '%s(c%s,%s,x%s)' % (t.replace('TECH_', ''), COL.get(t, '?'), (r.get('era') or '?')[:4], r.get('iGridX', '?'))


for c in CULTURES:
    u = ST[c['unit']['type']]
    ups = []
    for x in u.iter():
        if ln(x) == 'UnitUpgrades':
            for y in x:
                if ln(y):
                    tt = (y.text or '').strip()
                    lu = LIVE.get(tt)
                    ups.append('%s@%s' % (tt.replace('UNIT_', ''), tinfo(kid(lu, 'PrereqTech')) if lu is not None else '??'))
    print('%-12s W %-34s U %-34s O %-34s' % (c['key'], tinfo(c['tech']), tinfo(kid(u, 'PrereqTech')), tinfo(kid(u, 'ObsoleteTech'))))
    print('             up: %s | help: %s' % (', '.join(ups), c['unit']['help'][:50]))
    ow = COL.get(kid(u, 'ObsoleteTech'))
    if ow is not None and ow <= COL.get(c['tech'], 0) + 3:
        print('   !!! obsolete tech at or near the wonder tech')
