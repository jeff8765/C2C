# -*- coding: utf-8 -*-
"""Read-only: design assertions for batch UN that the generic validator cannot know about."""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
UN = os.path.abspath(os.path.join(HERE, '..'))
S = os.path.abspath(os.path.join(UN, '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_TITANIC']
ok = True


def bad(msg):
    global ok
    ok = False
    print('  FAIL', msg)


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()


def norm(el):
    s = etree.tostring(el, encoding='unicode')
    s = re.sub(r' xmlns(:\w+)?="[^"]*"', '', s)
    return re.sub(r'\s+', '', s)


raw = open(os.path.join(UN, 'Modules', 'Horizons', 'Horizons_UN_CIV4UnitInfos.xml'), 'rb').read()
if b'MAPCATEGORY_EARTH' in raw:
    bad('MAPCATEGORY_EARTH appears in the unit file')
if b'\r\n' in raw and b'\n' in raw.replace(b'\r\n', b''):
    bad('mixed line endings')
root = parse(os.path.join(UN, 'Modules', 'Horizons', 'Horizons_UN_CIV4UnitInfos.xml'))
units = collections.OrderedDict()
for e in root.iter():
    if ln(e) == 'UnitInfo':
        d = collections.OrderedDict((ln(c), c) for c in e if ln(c))
        units[d['Type'].text.strip()] = d

# live UNIT_FREIGHT action block
freight = None
for e in parse(os.path.join(MOD, 'Assets', 'XML', 'Units', 'U_Land_CIV4UnitInfos.xml')).iter():
    if ln(e) == 'UnitInfo':
        d = dict((ln(c), c) for c in e if ln(c))
        if d['Type'].text.strip() == 'UNIT_FREIGHT':
            freight = norm(d['Actions'])
assert freight and '<Constant>594</Constant>' in freight

text = {}
for t in parse(os.path.join(UN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UN_CIV4GameText.xml')).iter():
    if ln(t) == 'TEXT':
        k = [c.text for c in t if ln(c) == 'Tag'][0]
        text[k] = [c.text for c in t if ln(c) == 'English'][0]

print('unit                      cats  gate-coverage                       payload')
for t, d in units.items():
    cats = [(c.text or '').strip() for c in d['MapCategoryTypes'] if ln(c)]
    if any(c not in SPACE for c in cats):
        bad('%s has a non-space category %s' % (t, cats))
    if d['PrereqTech'].text.strip() not in R['techs'] or not R['techs'][d['PrereqTech'].text.strip()]['enabled']:
        bad('%s tech not enabled' % t)
    if d['iHurryCostModifier'].text.strip() != '10000':
        bad('%s iHurryCostModifier' % t)
    for key, suf in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Help', '_HELP')):
        if key in d:
            want = 'TXT_KEY_' + t + suf
            if d[key].text.strip() != want or want not in text:
                bad('%s <%s> is %s' % (t, key, d[key].text))
    art = [x.text.strip() for x in d['UnitMeshGroups'].iter() if ln(x) == 'EarlyArtDefineTag']
    if art != ['ART_DEF_' + t]:
        bad('%s art tag %s' % (t, art))
    # gates
    gates = []
    for g in ('PrereqAndBuildings', 'PrereqOrBuildings'):
        if g in d:
            gates += [(g, (c.text or '').strip()) for c in d[g] if ln(c)]
    covered = set()
    for g, b in gates:
        k = R['buildings'].get(b)
        if not k or not k['live']:
            bad('%s gate %s not live' % (t, b))
            continue
        if not set(k['cats']) & set(cats):
            bad('%s gate %s (%s) can never stand in a city this unit can be built in' % (t, b, k['cats']))
        bt = R['techs'].get(k['tech'] or '')
        if bt and bt['x'] > R['techs'][d['PrereqTech'].text.strip()]['x']:
            print('  note %s gate %s unlocks at gridX %d, after the unit (%d)' % (t, b, bt['x'], R['techs'][d['PrereqTech'].text.strip()]['x']))
        covered |= set(k['cats'])
    if 'MAPCATEGORY_SOLAR_SYSTEM' in covered:
        covered.add('MAPCATEGORY_JOVIAN')      # every JOVIAN terrain is SOLAR_SYSTEM too
    miss = [c.replace('MAPCATEGORY_', '') for c in cats if gates and c not in covered]
    # payload
    pay = ''
    if 'Actions' in d:
        mine = norm(d['Actions'])
        m = re.search(r'<Constant>(\d+)</Constant>', mine)
        if mine.replace('<Constant>%s</Constant>' % m.group(1), '<Constant>594</Constant>') != freight:
            bad('%s Actions block differs from UNIT_FREIGHT in more than the constant' % t)
        cost = int(d['iCost'].text)
        pay = 'production %s = %.0f%% of cost %d' % (m.group(1), 100.0 * int(m.group(1)) / cost, cost)
        if int(m.group(1)) * 10 != cost * 7:
            bad('%s payload is not 70 percent' % t)
    if 'iBaseFoodChange' in d:
        cost = int(d['iCost'].text)
        f = int(d['iBaseFoodChange'].text)
        pay = 'food %d = %.0f%% of cost %d' % (f, 100.0 * f / cost, cost)
    if 'iCombat' not in d and ('bNoNonTypeProdMods' not in d or d['iAdvancedStartCost'].text.strip() != '-1' or 'iInstanceCostModifier' not in d):
        bad('%s civilian safeguards missing' % t)
    if 'iCombat' not in d and any(k in d for k in ('iBaseTrade', 'iBaseHurry', 'UnitUpgrades', 'BonusType', 'Buildings')):
        bad('%s has a tag that was meant to be left out' % t)
    print('%-25s %-5d %-35s %s' % (t.replace('UNIT_HZ_', ''), len(cats), ('none uncovered' if not miss else 'UNCOVERED ' + ','.join(miss)) if gates else 'no gate', pay))
    if miss:
        bad('%s categories without a gate building: %s' % (t, miss))

tsv = [l.rstrip('\n').split('\t') for l in open(os.path.join(UN, 'art_UN.tsv'), encoding='ascii')]
ids = [r[0] for r in tsv]
want = [t.lower()[len('unit_'):] for t in units]
if ids != want or any(len(r) != 3 for r in tsv):
    bad('art_UN.tsv rows %s' % ids)
for r in tsv:
    if text.get('TXT_KEY_UNIT_' + r[0].upper()) != r[1]:
        bad('art_UN.tsv name mismatch %s' % r[:2])
araw = open(os.path.join(UN, 'Modules', 'Horizons', 'Horizons_UN_CIV4ArtDefines_Unit.xml'), encoding='ascii').read()
for i in want:
    if araw.count('<Button>Art/Interface/Buttons/Horizons/%s.dds</Button>' % i) != 1:
        bad('button path for %s' % i)
for f in ('notes_UN.md', 'art_UN.tsv'):
    open(os.path.join(UN, f), 'rb').read().decode('ascii')
print('ALL DESIGN ASSERTIONS PASS' if ok else 'SOME ASSERTIONS FAILED')
