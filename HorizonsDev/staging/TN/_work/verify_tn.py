# -*- coding: ascii -*-
"""Checker for batch TN (the Tally): the rules of this batch that tools/hz_validate.py does not know.

    python verify_tn.py

Reads the GENERATED files (not gen_tn.py), the plan (content/r7/TECH_PLAN_R7.tsv), the frozen cost columns
(content/r7/cost_columns.tsv), tools/hz_refs.json and the live bonus XML. Exit 1 on any FAIL.
"""
import collections, glob, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TN = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TN))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
BX = os.path.join(TN, 'Modules', 'Horizons', 'Horizons_TN_CIV4BuildingInfos.xml')
TX = os.path.join(TN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TN_CIV4GameText.xml')
QUOTA = {'REG': 9, 'WW': 4, 'NW': 1}
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

fails, notes = [], []


def fail(msg):
    fails.append(msg)


def tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else ''


# ---------------------------------------------------------------- plan, positions
_, plan = tsv(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'))
mine = collections.OrderedDict((r['type'], r) for r in plan if r['thread'] == 'TN')
POS = {}
for r in tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'))[1]:
    POS[r['type']] = (int(r['cost_col']), float(r['pos']))


def pos(tech):
    if tech in POS:
        return POS[tech][1]
    return float(R['techs'][tech]['x'])


# live bonuses: TechCityTrade
BONUS_TRADE = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True):
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
    except Exception:
        continue
    for e in root.iter():
        if ln(e) == 'BonusInfo':
            d = dict((ln(c), (c.text or '').strip()) for c in e)
            if d.get('Type'):
                BONUS_TRADE[d['Type']] = d.get('TechCityTrade', '')

# ---------------------------------------------------------------- buildings
root = etree.parse(BX, etree.XMLParser(remove_comments=True)).getroot()
B = collections.OrderedDict()
for e in root.iter():
    if ln(e) == 'BuildingInfo':
        tags = dict((ln(c), c) for c in e)
        B[tags['Type'].text] = tags


def kind(tags):
    if 'iMaxGlobalInstances' in tags:
        return 'WW'
    if 'iMaxPlayerInstances' in tags:
        return 'NW'
    return 'REG'


def kids(tags, name, child):
    if name not in tags:
        return []
    return [c.text.strip() for c in tags[name].iter() if ln(c) == child]


count = collections.Counter(kind(t) for t in B.values())
for k, n in QUOTA.items():
    if count[k] != n:
        fail('quota: %d %s, the thread row asks for %d' % (count[k], k, n))
unlock = collections.Counter()
for t, tg in B.items():
    k = kind(tg)
    tech = tg['PrereqTech'].text
    if tech not in mine:
        fail('%s: PrereqTech %s is not a TN technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    if 'TechTypes' in tg:
        fail('%s: a second AND technology changes the cost column; not planned' % t)
    want = COST_BASE[POS[tech][0]] * MULT[k]
    if int(tg['iCost'].text) != want:
        fail('%s: iCost %s, cost table at cost column %d gives %d' % (t, tg['iCost'].text, POS[tech][0], want))
    if 'ObsoleteTech' in tg:
        ob = tg['ObsoleteTech'].text
        if pos(ob) <= pos(tech):
            fail('%s: ObsoleteTech %s (pos %s) not later than %s (pos %s)' % (t, ob, pos(ob), tech, pos(tech)))
    if tg['iHurryCostModifier'].text != '100' or tg['MapCategoryTypes'][0].text != 'MAPCATEGORY_EARTH':
        fail('%s: Earth house rules (iHurryCostModifier 100, MAPCATEGORY_EARTH)' % t)
    # referenced buildings: own batch, or live and not later than the technology (OR lists: at least one)
    for lst in ('PrereqInCityBuildings', 'PrereqOrBuildings'):
        refs = kids(tg, lst, 'BuildingType')
        ok = []
        for b in refs:
            if b.startswith('BUILDING_HZ_'):
                if b not in B:
                    fail('%s: %s names %s, which is not a building of this batch' % (t, lst, b))
                    continue
                ok.append(pos(B[b]['PrereqTech'].text) <= pos(tech))
            elif b in R['buildings']:
                bt = R['buildings'][b]['tech']
                ok.append(pos(bt) <= pos(tech))
            else:
                fail('%s: %s names unknown building %s' % (t, lst, b))
        if refs and (not all(ok) if lst == 'PrereqInCityBuildings' else not any(ok)):
            fail('%s: %s %s arrive(s) later than %s' % (t, lst, refs, tech))
    for lst, child in (('PrereqAmountBuildings', 'BuildingType'), ('GlobalBuildingExtraCommerces', 'BuildingType')):
        for b in kids(tg, lst, child):
            if b.startswith('BUILDING_HZ_') and b not in B:
                fail('%s: %s names %s, not of this batch' % (t, lst, b))
            elif not b.startswith('BUILDING_HZ_') and b not in R['buildings']:
                fail('%s: %s names unknown building %s' % (t, lst, b))
    # bonuses: tradeable no later than the technology (OR list: at least one)
    bon = kids(tg, 'PrereqBonuses', 'Bonus')
    if bon and not any(BONUS_TRADE.get(b) and pos(BONUS_TRADE[b]) <= pos(tech) for b in bon):
        fail('%s: none of PrereqBonuses %s works by %s' % (t, bon, tech))
    if 'Bonus' in tg:
        b = tg['Bonus'].text
        if not BONUS_TRADE.get(b) or pos(BONUS_TRADE[b]) > pos(tech):
            fail('%s: Bonus %s does not work by %s' % (t, b, tech))
    for b in kids(tg, 'ExtraFreeBonuses', 'FreeBonus'):
        if b not in BONUS_TRADE:
            fail('%s: free bonus %s unknown' % (t, b))
        else:
            notes.append('%s gives %s, which works from %s (pos %s)' % (t, b, BONUS_TRADE[b], pos(BONUS_TRADE[b])))
    if k != 'REG' and 'MovieDefineTag' not in tg:
        fail('%s: wonder without MovieDefineTag' % t)
for tech in mine:
    if not unlock[tech]:
        fail('%s unlocks no ordinary building' % tech)

# capstone
caps = [t for t, tg in B.items() if kind(tg) == 'NW']
order = list(mine)
for c in caps:
    tg = B[c]
    i = order.index(tg['PrereqTech'].text)
    if i < len(order) // 2:
        fail('%s: capstone PrereqTech in the first half of the thread' % c)
    amt = kids(tg, 'PrereqAmountBuildings', 'BuildingType')
    if not 2 <= len(amt) <= 3:
        fail('%s: capstone needs two or three thread buildings, has %d' % (c, len(amt)))
    if not any(a in B and 'ObsoleteTech' not in B[a] for a in amt):
        fail('%s: no PrereqAmountBuildings entry that never obsoletes' % c)
    boosted = kids(tg, 'GlobalBuildingExtraCommerces', 'BuildingType')
    if not set(amt) <= set(boosted):
        fail('%s: does not strengthen every building it requires' % c)

# ---------------------------------------------------------------- texts
raw = open(TX, 'rb').read()
if any(b > 126 for b in raw) or any(b > 126 for b in open(BX, 'rb').read()):
    fail('non-ASCII byte in the XML')
troot = etree.parse(TX).getroot()
TXT = {}
for e in troot.iter():
    if ln(e) == 'TEXT':
        d = dict((ln(c), c.text or '') for c in e)
        TXT[d['Tag']] = d['English']
for t, r in mine.items():
    b = 'TXT_KEY_' + t
    if TXT.get(b) != r['name']:
        fail('%s: name text %r, plan says %r' % (t, TXT.get(b), r['name']))
    q = TXT.get(b + '_QUOTE', '')
    if not re.match(r'^"[^"]+" - [A-Z][A-Za-z .\-]+$', q):
        fail('%s: quote not in the form "Quotation." - Author' % t)
    s = TXT.get(b + '_STRATEGY', '')
    if re.search(r'\d', s):
        fail('%s: strategy has a digit' % t)
for t in B:
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s) or len(re.findall(r'[.!?](\s|$)', s)) > 2:
        fail('%s: strategy has a digit or more than two sentences' % t)
for k, v in TXT.items():
    if re.search(r'[%<>\[\]]|--', v):
        fail('%s: forbidden character' % k)

# ---------------------------------------------------------------- tables
_, techs = tsv(os.path.join(TN, 'techs_TN.tsv'))
eff = [r for r in techs if r.get('effects')]
if len(eff) * 3 > len(mine):
    fail('%d technologies carry an effect; at most a third' % len(eff))
_, gp = tsv(os.path.join(TN, 'gp_names_TN.tsv'))
if not 8 <= len(gp) <= 12:
    fail('%d great-people names' % len(gp))
for r in gp:
    if not re.search(r'\b1[0-9]{3}\)|\b20[0-2][0-9]\)|-\s*after \d{4}\)|\d{4}\)', r['note']) or not re.search(r'\(', r['note']):
        fail('gp %s: note gives no death year' % r['name'])
_, rh = tsv(os.path.join(TN, 'rehome_TN.tsv'))
for r in rh:
    if r['new_tech'] not in mine or 'SAFE-' not in r['why']:
        fail('rehome %s: new tech not TN or verdict not SAFE' % r['type'])
_, art = tsv(os.path.join(TN, 'art_TN.tsv'))
ids = collections.Counter((r['id'], r['kind']) for r in art)
for t in mine:
    if ids[('hz_tech_' + t[8:].lower(), 'icon')] != 1:
        fail('art: icon for %s' % t)
for t, tg in B.items():
    i = 'hz_' + t[12:].lower()
    if ids[(i, 'icon')] != 1 or (kind(tg) != 'REG' and ids[(i, 'splash')] != 1):
        fail('art rows for %s' % t)

print('TN check: %d buildings (%s), %d technologies, %d texts, %d gp names, %d re-homes, %d art rows'
      % (len(B), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(mine), len(TXT), len(gp), len(rh), len(art)))
for n in notes:
    print('note: ' + n)
for f in fails:
    print('FAIL: ' + f)
print('verify_tn: %s (%d failures)' % ('OK' if not fails else 'FAILED', len(fails)))
sys.exit(1 if fails else 0)
