# Dump every live civic (core + Horizons module files) with CURRENT tech columns (techs_live.tsv).
# Usage: python live_civics.py out.txt [out.tsv]
import sys, os, re, csv
import xml.etree.ElementTree as ET

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
CORE = os.path.join(MOD, r'Assets\XML\Civilizations\CIV4CivicInfos.xml')
OPTS = os.path.join(MOD, r'Assets\XML\Civilizations\CIV4CivicOptionInfos.xml')
MODS = [os.path.join(MOD, r'Assets\Modules\Horizons', 'Horizons_%s_CIV4CivicInfos.xml' % b) for b in ('TV', 'TI', 'VP', 'VA', 'VB')]
TECHS = os.path.join(HZ, r'content\r11\scout\r11-scout-state\techs_live.tsv')
NAMES = os.path.join(HZ, r'content\r11\names_existing_r11.tsv')

def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root

def load(path):
    return strip_ns(ET.parse(path).getroot())

techs = {}
for row in csv.DictReader(open(TECHS, encoding='utf-8'), delimiter='\t'):
    techs[row['type']] = (int(row['x'] or -9), row['era'], row['dis'], row['name'])
names = {}
for row in csv.DictReader(open(NAMES, encoding='utf-8'), delimiter='\t'):
    if row['kind'] == 'civic':
        names[row['type']] = row['name']

opt_order = [e.findtext('Type') for e in load(OPTS).iter('CivicOptionInfo')]
civics = []
src_of = {}
for path in [CORE] + MODS:
    src = 'core' if path == CORE else os.path.basename(path).split('_')[1]
    for e in load(path).iter('CivicInfo'):
        civics.append((src, e))
for p in MODS:
    pass
# option order: core options, then module options in file order
for path in [os.path.join(MOD, r'Assets\Modules\Horizons', f) for f in os.listdir(os.path.join(MOD, r'Assets\Modules\Horizons')) if f.endswith('CIV4CivicOptionInfos.xml')]:
    for e in load(path).iter('CivicOptionInfo'):
        opt_order.append(e.findtext('Type'))

def vec(e, tag, sub):
    n = e.find(tag)
    if n is None:
        return None
    vals = [int(x.text) for x in n.findall(sub)]
    if not any(vals):
        return None
    return '/'.join(str(v) for v in vals)

SKIP = set('CivicOptionType Type Description Civilopedia Strategy Help Button TechPrereq iAnarchyLength Upkeep YieldModifiers CapitalYieldModifiers TradeYieldModifiers CommerceModifiers CapitalCommerceModifiers Flavors iAIWeight WeLoveTheKing bGraphicalOnly'.split())
REV = re.compile(r'^(iRev|fRev|bCanDoElection|bCommunism|bFreeSpeech)')

rows = []
for src, e in civics:
    t = e.findtext('Type')
    tech = e.findtext('TechPrereq') or 'NONE'
    col, era, dis = ('-', '-', '')
    if tech in techs:
        col, era, dis, _ = techs[tech]
    parts = []
    for tag, lab in (('YieldModifiers', 'Y'), ('CapitalYieldModifiers', 'capY'), ('TradeYieldModifiers', 'trY'), ('CommerceModifiers', 'C'), ('CapitalCommerceModifiers', 'capC')):
        v = vec(e, tag, 'iYield' if 'Yield' in tag else 'iCommerce')
        if v:
            parts.append('%s %s' % (lab, v))
    for ch in e:
        if ch.tag in SKIP or REV.match(ch.tag):
            continue
        if len(ch) == 0:
            txt = (ch.text or '').strip()
            if txt in ('', '0', 'NONE', '0.0'):
                continue
            parts.append('%s %s' % (ch.tag, txt))
        else:
            # list: summarise
            items = []
            for it in ch:
                vals = [(x.text or '').strip() for x in it.iter() if len(x) == 0]
                items.append(':'.join(vals))
            s = ';'.join(items)
            if len(s) > 120:
                s = s[:117] + '...'
            parts.append('%s[%s]' % (ch.tag, s))
    fl = e.find('Flavors')
    fls = ''
    if fl is not None:
        fls = ','.join('%s:%s' % (f.findtext('FlavorType').replace('FLAVOR_', ''), f.findtext('iFlavor')) for f in fl)
    rows.append(dict(src=src, option=e.findtext('CivicOptionType'), type=t, name=names.get(t, '?'), tech=tech, col=col, era=era,
                     dis=dis, upkeep=(e.findtext('Upkeep') or '-').replace('UPKEEP_', ''), anarchy=e.findtext('iAnarchyLength') or '0',
                     aiw=e.findtext('iAIWeight') or '0', fx=' | '.join(parts), flav=fls))

out = open(sys.argv[1], 'w', encoding='utf-8')
by = {}
for r in rows:
    by.setdefault(r['option'], []).append(r)
for o in opt_order:
    lst = by.get(o, [])
    lst.sort(key=lambda r: (-1 if r['col'] == '-' else int(r['col'])))
    out.write('== %s (%d)\n' % (o, len(lst)))
    for r in lst:
        out.write('%4s %-11s %-4s %-30s %-24s %-8s an%s ai%s %s%s\n     %s\n' % (r['col'], r['era'][:11], r['src'], r['type'], r['name'][:24], r['upkeep'], r['anarchy'], r['aiw'],
                  ('DIS ' if r['dis'] == '1' else ''), ('{' + r['flav'] + '}' if r['flav'] else ''), r['fx']))
out.close()
if len(sys.argv) > 2:
    w = csv.DictWriter(open(sys.argv[2], 'w', encoding='utf-8', newline=''), fieldnames=list(rows[0].keys()), delimiter='\t')
    w.writeheader()
    for r in rows:
        w.writerow(r)
print('civics', len(rows), 'options', len(opt_order))
