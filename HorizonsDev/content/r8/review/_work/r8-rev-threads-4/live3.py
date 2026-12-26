# -*- coding: utf-8 -*-
"""Reviewer r8-rev-threads-3: read-only loader of live building entries + compact dumps.

    python live.py dump TYPE [TYPE ...]          compact one-line dumps (live or staged)
    python live.py near COL CLASS [TAGREGEX]     live buildings of CLASS (REG/NW/WW) within +-3 columns that have a tag matching
    python live.py refs TYPE                     every live/staged XML entry (any kind) whose text names TYPE
    python live.py staged B                      compact dumps of a staged batch's buildings
"""
import os, sys, re, csv, json, pickle
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'live_cache.pkl')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def flat(e):
    """compact text of an element subtree"""
    ch = [c for c in e if ln(c)]
    if not ch:
        return (e.text or '').strip()
    parts = []
    for c in ch:
        v = flat(c)
        parts.append('%s=%s' % (ln(c), v) if [x for x in c if ln(x)] == [] else '%s{%s}' % (ln(c), v))
    return ' '.join(parts)


def unloaded_files():
    s = set()
    p = os.path.join(HZ, 'survey', 'unloaded_module_buildings.tsv')
    for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
        s.add(r['File(disabled module)'].lower())
    return s


def tech_cols():
    cols = {}
    for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8'), delimiter='\t'):
        cols[r['type']] = int(r['cost_col'])
    for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8'), delimiter='\t'):
        try:
            cols[r['type']] = int(r['cost_col'])
        except Exception:
            pass
    return cols


def entries(root_dir, pattern='buildinginfos', skip=()):
    for dp, dn, fn in os.walk(root_dir):
        for f in fn:
            if f.lower().endswith('.xml') and pattern in f.lower():
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, MOD)
                if rel.lower() in skip:
                    continue
                try:
                    t = etree.parse(p, etree.XMLParser(recover=True, remove_comments=True))
                except Exception as ex:
                    print('PARSE FAIL', rel, ex)
                    continue
                for e in t.iter():
                    if ln(e) == 'BuildingInfo':
                        yield rel, e


def record(rel, e):
    d = {'_file': rel}
    for c in e:
        if not ln(c):
            continue
        d[ln(c)] = flat(c)
    return d


def load_live():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    skip = unloaded_files()
    live = {}
    for base in ('Assets\\XML', 'Assets\\Modules'):
        for rel, e in entries(os.path.join(MOD, base), skip=skip):
            r = record(rel, e)
            t = r.get('Type')
            if not t:
                continue
            if t in live:
                live[t].setdefault('_merges', []).append(r)
            else:
                live[t] = r
    pickle.dump(live, open(CACHE, 'wb'))
    return live


def load_staged(b):
    out = {}
    for rel, e in entries(os.path.join(HZ, 'staging', b)):
        r = record(rel, e)
        out[r['Type']] = r
    return out


COLS = tech_cols()


def klass(r):
    if r.get('iMaxGlobalInstances') == '1':
        return 'WW'
    if r.get('iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


SKIP = set('Type Description Civilopedia Strategy Help ArtDefineTag MovieDefineTag fVisibilityPriority Flavors iAsset '
           'Advisor ConstructSound HotKey iOrderPriority bAltDown bShiftDown bCtrlDown iHotKeyPriority _file _merges '
           'iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier Button '
           'iMaxGlobalInstances iMaxPlayerInstances'.split())


def short(r):
    t = r.get('PrereqTech', '')
    col = COLS.get(t, '?')
    s = '%s [%s c%s %s] %s:' % (r['Type'], klass(r), col, t.replace('TECH_', ''), r.get('iCost', '?'))
    bits = []
    for k, v in r.items():
        if k in SKIP or k == 'PrereqTech' or k == 'iCost':
            continue
        if v in ('', '0', None):
            continue
        bits.append('%s=%s' % (k, v))
    return s + ' ' + ' | '.join(bits) + ('  (+%d merge entries)' % len(r['_merges']) if r.get('_merges') else '')


def main():
    a = sys.argv[1:]
    live = load_live()
    if a[0] == 'dump':
        for t in a[1:]:
            r = live.get(t)
            if r is None:
                print('NOT LIVE', t)
                continue
            print(short(r), ' <', r['_file'])
            for m in r.get('_merges', []):
                print('   MERGE', m['_file'], short(m))
    elif a[0] == 'near':
        col, cls = int(a[1]), a[2]
        rx = re.compile(a[3]) if len(a) > 3 else None
        w = int(a[4]) if len(a) > 4 else 3
        rows = []
        for t, r in live.items():
            c = COLS.get(r.get('PrereqTech', ''))
            if c is None or abs(c - col) > w or klass(r) != cls:
                continue
            if r.get('iCost', '0').startswith('-'):
                continue
            s = short(r)
            if rx and not rx.search(s):
                continue
            rows.append((c, s))
        for c, s in sorted(rows):
            print(s)
        print(len(rows), 'rows')
    elif a[0] == 'staged':
        for t, r in load_staged(a[1]).items():
            print(short(r))
            print()


if __name__ == '__main__':
    main()
