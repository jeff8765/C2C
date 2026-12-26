# -*- coding: ascii -*-
"""Live civics of the installed game (core + every module civic file), with LIVE tech columns of
content\\r14\\plan\\_work_b\\out\\techs_b.tsv. Shared by gen_zv/zw/zx.py and ladder_r14.py (read only).

    python live_r14.py [CATEGORY ...]      prints the categories (all if none) to stdout, with full effect lines
"""
import os, re, sys, csv, glob
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R14 = os.path.join(HZ, 'content', 'r14')
CORE = os.path.join(MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')
TECHS = os.path.join(R14, 'plan', '_work_b', 'out', 'techs_b.tsv')
NAMES = os.path.join(R14, 'tools', 'names_existing_r14.tsv')


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def techs():
    out = {}
    with open(TECHS, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            out[r['type']] = dict(col=int(r['col']), era=r['era'], name=r['name'], glob=r['global'] == '1', dis=r['dis'] == '1')
    return out


def names():
    out = {}
    with open(NAMES, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['kind'] == 'civic':
                out[r['type']] = r['name']
    return out


def files():
    fs = [CORE]
    for p in sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*CIV4CivicInfos.xml'), recursive=True)):
        fs.append(p)
    return fs


LISTS = {'YieldModifiers': 'iYield', 'CapitalYieldModifiers': 'iYield', 'TradeYieldModifiers': 'iYield',
         'CommerceModifiers': 'iCommerce', 'CapitalCommerceModifiers': 'iCommerce', 'SpecialistExtraCommerces': 'iCommerce'}


def parse(e):
    d = {}
    for c in e:
        if c.tag in LISTS:
            v = [int(x.text or 0) for x in c.findall(LISTS[c.tag])]
            d[c.tag] = tuple((v + [0, 0, 0, 0])[:3 if 'Yield' in c.tag else 4])
        elif len(c) == 0:
            t = (c.text or '').strip()
            try:
                d[c.tag] = int(t) if c.tag[:1] in 'ib' else t
            except ValueError:
                d[c.tag] = t
        else:
            items = []
            for it in c:
                vals = [(x.text or '').strip() for x in it.iter() if len(x) == 0]
                if c.tag == 'PropertyManipulators':
                    vals = [it.findtext('.//PropertyType'), it.findtext('.//iAmountPerTurn')]
                items.append(tuple(vals))
            d[c.tag] = items
    return d


def civics():
    """-> list of dicts (first definition wins for new Types; merge entries noted)"""
    T, N = techs(), names()
    out, byt = [], {}
    for p in files():
        src = 'core' if p == CORE else os.path.relpath(p, os.path.join(MOD, 'Assets', 'Modules'))
        for e in strip_ns(ET.parse(p).getroot()).iter('CivicInfo'):
            d = parse(e)
            t = d.get('Type')
            if t in byt:
                byt[t].setdefault('_merged', []).append(src)
                continue
            if not d.get('CivicOptionType'):
                continue
            d['_src'] = src
            tech = d.get('TechPrereq') or 'NONE'
            ti = T.get(tech)
            d['_col'] = ti['col'] if ti else (0 if tech == 'NONE' else None)
            d['_era'] = ti['era'] if ti else ('-' if tech == 'NONE' else '?')
            d['_dis'] = bool(ti and ti['dis'])
            d['_name'] = N.get(t, '?')
            byt[t] = d
            out.append(d)
    return out


SKIP = set('CivicOptionType Type Description Civilopedia Strategy Help Button TechPrereq iAnarchyLength Upkeep Flavors '
           'iAIWeight WeLoveTheKing bGraphicalOnly'.split())
REV = re.compile(r'^(iRev|fRev|bCanDoElection|bCommunism|bFreeSpeech)')


def lines(d):
    parts = []
    for k, v in d.items():
        if k.startswith('_') or k in SKIP or REV.match(k):
            continue
        if isinstance(v, tuple):
            if any(v):
                parts.append('%s %s' % (k, '/'.join(str(x) for x in v)))
        elif isinstance(v, list):
            s = ';'.join(':'.join(x for x in it if x is not None) for it in v)
            parts.append('%s[%s]' % (k, s))
        elif v not in ('', 0, 'NONE'):
            parts.append('%s %s' % (k, v))
    return ' | '.join(parts)


def by_category(cs=None):
    cs = cs or civics()
    by = {}
    for d in cs:
        by.setdefault(d['CivicOptionType'], []).append(d)
    for k in by:
        by[k].sort(key=lambda d: (d['_col'] if d['_col'] is not None else 999))
    return by


def main():
    want = [a.upper() for a in sys.argv[1:]]
    by = by_category()
    for opt in sorted(by):
        if want and not any(w in opt for w in want):
            continue
        print('== %s (%d)' % (opt, len(by[opt])))
        for d in by[opt]:
            print('%4s %-5s %-34s %-28s up %-8s an %s ai %s %s%s' % (
                d['_col'], d['_era'][:5], d['Type'], d['_name'][:28], (d.get('Upkeep') or '-').replace('UPKEEP_', ''),
                d.get('iAnarchyLength', 0), d.get('iAIWeight', 0), d['_src'], ' DIS' if d['_dis'] else ''))
            print('        ' + lines(d))


if __name__ == '__main__':
    main()
