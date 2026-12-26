# usage: python bonus.py OUTFILE BONUS [BONUS...]  -> where a bonus comes from and how live buildings use it
import os, io, sys, glob, json, re
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
W = os.path.join(S, "staging", "HT", "work")
d = json.load(io.open(os.path.join(W, "entries.json"), encoding='utf-8'))
E, order = d['E'], d['order']
R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
B, T = R['buildings'], R['techs']


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


BI = {}
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml'))
for base, dirs, fs in os.walk(os.path.join(MOD, 'Assets', 'Modules')):
    for f in fs:
        if f.lower().endswith('civ4bonusinfos.xml'):
            files.append(os.path.join(base, f))
for p in files:
    try:
        root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception as e:
        print('fail', p, e)
        continue
    for el in root.iter():
        if ln(el) != 'BonusInfo':
            continue
        dd = {}
        for c in el:
            n = ln(c)
            if n in ('Type', 'TechReveal', 'TechCityTrade', 'TechObsolete', 'BonusClassType', 'iConstAppearance', 'Description'):
                dd[n] = (c.text or '').strip()
        if 'Type' in dd:
            BI[dd['Type']] = dd

argv = sys.argv[1:]
out = io.open(os.path.join(W, argv[0]), 'w', encoding='utf-8')
for bn in argv[1:]:
    if not bn.startswith('BONUS_'):
        bn = 'BONUS_' + bn
    bi = BI.get(bn, {})
    tr = bi.get('TechReveal')
    tc = bi.get('TechCityTrade')
    out.write('\n# %s  class=%s reveal=%s(x%s) trade=%s(x%s) obsolete=%s mapplaced=%s\n' % (bn, bi.get('BonusClassType'), tr, T.get(tr or '', {}).get('x'), tc, T.get(tc or '', {}).get('x'), bi.get('TechObsolete'), bi.get('iConstAppearance')))
    prov, uses = [], {}
    for t in order:
        b = B.get(t)
        if not b or not b.get('live'):
            continue
        fn, x = E[t][-1]
        if bn + '<' not in x:
            continue
        el = etree.fromstring(x.encode('utf-8'))
        tx = T.get(b.get('tech') or '', {}).get('x', -1)
        for c in el:
            s = etree.tostring(c).decode()
            if bn + '<' not in s:
                continue
            if c.tag == 'ExtraFreeBonuses':
                for efb in c:
                    if efb.findtext('FreeBonus') == bn:
                        prov.append('%s[%s x%s n=%s %s]' % (t.replace('BUILDING_', ''), b.get('cls'), tx, efb.findtext('iNumFreeBonuses'), ','.join(b.get('cats') or []).replace('MAPCATEGORY_', '')))
            else:
                # capture a compact description of the use
                desc = c.tag
                if c.tag in ('BonusYieldModifiers', 'BonusYieldChanges', 'BonusHappinessChanges', 'BonusHealthChanges', 'BonusCommercePercentChanges', 'BonusProductionModifiers', 'VicinityBonusYieldChanges', 'BonusCommerceModifiers'):
                    for sub in c:
                        if (sub.findtext('BonusType') or '') == bn:
                            vals = ' '.join((e.text or '').strip() for e in sub.iter() if len(e) == 0 and e.tag != 'BonusType')
                            desc = '%s(%s)' % (c.tag, vals)
                uses.setdefault(desc.split('(')[0], []).append('%s[x%s]%s' % (t.replace('BUILDING_', ''), tx, desc[len(desc.split('(')[0]):]))
    out.write('  PROVIDED BY (%d): %s\n' % (len(prov), '; '.join(prov[:40])))
    for k, v in sorted(uses.items()):
        out.write('  %s (%d): %s\n' % (k, len(v), '; '.join(v[:14]) + (' ...' if len(v) > 14 else '')))
out.close()
print('ok', len(BI))
