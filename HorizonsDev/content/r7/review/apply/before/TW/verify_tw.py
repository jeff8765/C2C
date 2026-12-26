# -*- coding: ascii -*-
"""Checker for Horizons batch TW (round 7, thread "the Word"): the batch rules the general validator cannot know.

    python verify_tw.py

Reads the GENERATED files (not gen_tw.py) and checks:
  1  quotas: 11 ordinary buildings, 5 World Wonders, 1 National Wonder (the capstone), no units
  2  every technology of the thread unlocks at least one ORDINARY building of this batch
  3  costs: Earth buildings = the mod's table at the technology's cost_col (x1 / x2 NW / x6 WW); space buildings end in 55,
     iHurryCostModifier 10000, Sol-wide map categories, Nanotech house range 4,555-5,955
  4  ObsoleteTech is a known technology later than the PrereqTech (by cost column)
  5  references: every BUILDING_* named is live or of this batch (never another round-7 batch); every BUILDING_HZ_* of
     this batch that another names exists; no Type reused
  6  capstone: PrereqTech in the middle or later of the thread; PrereqAmountBuildings names only this batch's ordinary
     buildings, at least one that never obsoletes; it strengthens them (GlobalBuildingExtraCommerces)
  7  World Wonders: iMaxGlobalInstances 1, MovieDefineTag, at least one gate (population or building), culture doubling
  8  texts: ASCII, no percent / angle brackets / ampersand / square brackets / long dash / curly quotes; names unique
     against names_existing_r7.tsv; technology names = the plan; pedia lengths (technology 120-200, building 90-160,
     extrapolated space building 60-110); strategy without digits, at most two sentences; quote format, at most 220
     characters, no brackets, an author after " - "
  9  techs_TW.tsv: one row per technology, at most a third with an effect, bGoodyTech only before Medieval
 10  re-homes: new_tech of this thread; no new building of this batch has the same display name as a re-homed one
 11  art_TW.tsv: one icon per technology and building, a splash per wonder, briefs of two sentences or more
"""
import io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TW = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TW))
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
BATCH = 'TW'
ERR = []


def err(msg):
    ERR.append(msg)


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


def read_tsv(p):
    lines = io.open(p, encoding='ascii').read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, x.split('\t'))) for x in lines[1:] if x.strip()]


# ------------------------------------------------------------------ plan
lines = io.open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
PLAN = dict((d['type'], d) for d in (dict(zip(ph, x.split('\t'))) for x in lines[1:] if x.strip()))
THREAD = [t for t, d in PLAN.items() if d['thread'] == BATCH]
ORDER = sorted(THREAD, key=lambda t: (int(PLAN[t]['cost_col']), float(PLAN[t]['x_new'])))
EARLY = ('PREHISTORIC', 'ANCIENT', 'CLASSICAL')


def col(t):
    if t in PLAN:
        return int(PLAN[t]['cost_col'])
    if t in R['techs']:
        return R['techs'][t]['x']
    return None


# ------------------------------------------------------------------ buildings
bpath = os.path.join(TW, 'Modules', 'Horizons', 'Horizons_TW_CIV4BuildingInfos.xml')
root = etree.parse(bpath, etree.XMLParser(remove_comments=True)).getroot()
B = {}
for bi in root.iter('{*}BuildingInfo'):
    d = {}
    for c in bi:
        if ln(c):
            d[ln(c)] = c
    t = d['Type'].text
    if t in B:
        err('Type %s defined twice' % t)
    B[t] = d


def txt(d, tag):
    e = d.get(tag)
    return e.text.strip() if e is not None and e.text else None


def kind(d):
    if txt(d, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if txt(d, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


def cats(d):
    return [c.text for c in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else []


def refs(d):
    out = set()
    for e in d.values():
        for x in e.iter():
            if isinstance(x.tag, str) and x.text and x.text.strip().startswith('BUILDING_'):
                out.add(x.text.strip())
    return out


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in THREAD)
other_r7 = set()
for b in os.listdir(os.path.join(HZ, 'staging')):
    if b != BATCH and re.match(r'^T[A-Z]$', b):
        mod = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons')
        if os.path.isdir(mod):
            for f in os.listdir(mod):
                if f.endswith('_CIV4BuildingInfos.xml'):
                    for m in re.finditer(r'<Type>(BUILDING_[A-Z0-9_]+)</Type>', io.open(os.path.join(mod, f), encoding='utf-8', errors='replace').read()):
                        other_r7.add(m.group(1))
live = set(R['buildings'])
for t, d in B.items():
    k = kind(d)
    count[k] += 1
    pt = txt(d, 'PrereqTech')
    if pt not in THREAD:
        err('%s: PrereqTech %s is not a technology of thread TW' % (t, pt))
    elif k == 'REG':
        unlock[pt] += 1
    cost = int(txt(d, 'iCost'))
    space = 'MAPCATEGORY_EARTH' not in cats(d)
    if space:
        if cost % 100 != 55 or not 4555 <= cost <= 5955:
            err('%s: space cost %d is not a Nanotech house cost ending in 55' % (t, cost))
        if txt(d, 'iHurryCostModifier') != '10000':
            err('%s: space building without iHurryCostModifier 10000' % t)
        if set(cats(d)) & set(['MAPCATEGORY_EARTH']):
            err('%s: mixes Earth and space categories' % t)
    else:
        want = COST_BASE[col(pt)] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
        if cost != want:
            err('%s: iCost %d, the table at cost column %d asks %d' % (t, cost, col(pt), want))
        if txt(d, 'iHurryCostModifier') != '100':
            err('%s: Earth building without iHurryCostModifier 100' % t)
    ob = txt(d, 'ObsoleteTech')
    if ob:
        if col(ob) is None:
            err('%s: ObsoleteTech %s unknown' % (t, ob))
        elif col(ob) <= col(pt):
            err('%s: ObsoleteTech %s (column %d) not later than %s (column %d)' % (t, ob, col(ob), pt, col(pt)))
        elif ob in R['techs'] and not R['techs'][ob]['enabled']:
            err('%s: ObsoleteTech %s is disabled' % (t, ob))
    for r in refs(d) - set([t]):
        if r.startswith('BUILDING_') and r not in B and r not in live:
            err('%s: names %s, neither live nor of this batch' % (t, r))
        if r in other_r7:
            err('%s: names %s of another round-7 batch' % (t, r))
    if k == 'WW':
        if 'MovieDefineTag' not in d:
            err('%s: World Wonder without MovieDefineTag' % t)
        if not ('iPrereqPopulation' in d or 'PrereqInCityBuildings' in d or 'PrereqOrBuildings' in d):
            err('%s: World Wonder without a gate' % t)
        if 'CommerceChangeDoubleTimes' not in d and not space:
            err('%s: Earth World Wonder without culture doubling' % t)
    if t in live:
        err('%s: Type already live' % t)

if (count['REG'], count['WW'], count['NW']) != (11, 5, 1):
    err('quotas: %d ordinary / %d WW / %d NW (brief: 11 / 5 / 1)' % (count['REG'], count['WW'], count['NW']))
for t, n in unlock.items():
    if not n:
        err('technology %s unlocks no ordinary building of this batch' % t)
if os.path.exists(os.path.join(TW, 'Modules', 'Horizons', 'Horizons_TW_CIV4UnitInfos.xml')):
    err('a unit file exists; the quota is 0 units')

# capstone
nws = [t for t, d in B.items() if kind(d) == 'NW']
for t in nws:
    d = B[t]
    pt = txt(d, 'PrereqTech')
    if ORDER.index(pt) < len(ORDER) // 2 - 1:
        err('capstone %s: PrereqTech %s is early in the thread' % (t, pt))
    amt = [(x.find('{*}BuildingType').text, int(x.find('{*}iNumBuildingNeeded').text))
           for x in d['PrereqAmountBuildings']] if 'PrereqAmountBuildings' in d else []
    if not 2 <= len(amt) <= 3:
        err('capstone %s: requires %d kinds of building (two or three asked)' % (t, len(amt)))
    never = [b for b, n in amt if b in B and not txt(B[b], 'ObsoleteTech')]
    if not never:
        err('capstone %s: no required building that never obsoletes' % t)
    for b, n in amt:
        if b not in B or kind(B[b]) != 'REG':
            err('capstone %s: requires %s, not an ordinary building of this batch' % (t, b))
    strengthened = set(x.find('{*}BuildingType').text for x in d['GlobalBuildingExtraCommerces']) \
        if 'GlobalBuildingExtraCommerces' in d else set()
    for b, n in amt:
        if b not in strengthened:
            err('capstone %s: does not strengthen %s' % (t, b))

# ------------------------------------------------------------------ texts
tpath = os.path.join(TW, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TW_CIV4GameText.xml')
raw = io.open(tpath, encoding='ascii').read()       # raises on any non-ASCII byte
troot = etree.parse(tpath).getroot()
TXT = {}
for e in troot.iter('{*}TEXT'):
    k = e.find('{*}Tag').text
    if k in TXT:
        err('text %s twice' % k)
    TXT[k] = e.find('{*}English').text or ''


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


BAD = re.compile('[%<>&\[\]' + ''.join(chr(c) for c in (0x2013, 0x2014, 0x2018, 0x2019, 0x201c, 0x201d)) + ']')
for k, v in TXT.items():
    if BAD.search(v):
        err('%s: forbidden character' % k)
names = {}
for line in io.open(os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = line.split('\t')
    if len(p) >= 3:
        names.setdefault(re.sub(r'[^a-z0-9]', '', p[2].lower()), p[1])

for t in THREAD:
    base = 'TXT_KEY_' + t
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if base + suf not in TXT:
            err('%s missing' % (base + suf))
    if TXT.get(base) != PLAN[t]['name']:
        err('%s: name %r is not the plan\'s %r' % (t, TXT.get(base), PLAN[t]['name']))
    n = words(TXT.get(base + '_PEDIA', ''))
    if not 120 <= n <= 200:
        err('%s: pedia %d words' % (t, n))
    q = TXT.get(base + '_QUOTE', '')
    if len(q) > 220 or not q.startswith('"') or '" - ' not in q or '(' in q or ')' in q or not q.split('" - ', 1)[1].strip():
        err('%s: quote not in the form "Quotation." - Author (max 220, no brackets): %s' % (t, q))
    s = TXT.get(base + '_STRATEGY', '')
    if len(re.findall(r'[.!?](\s|$)', s)) > 2 or words(s) > 60:
        err('%s: strategy longer than two sentences' % t)

for t, d in B.items():
    base = 'TXT_KEY_' + t
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if base + suf not in TXT:
            err('%s missing' % (base + suf))
    nm = TXT.get(base, '')
    hit = names.get(re.sub(r'[^a-z0-9]', '', nm.lower()))
    if hit:
        err('%s: display name %r already used by %s' % (t, nm, hit))
    space = 'MAPCATEGORY_EARTH' not in cats(d)
    lo, hi = (60, 110) if space else (90, 160)
    n = words(TXT.get(base + '_PEDIA', ''))
    if not lo <= n <= hi:
        err('%s: pedia %d words (%d-%d)' % (t, n, lo, hi))
    s = TXT.get(base + '_STRATEGY', '')
    if re.search(r'\d', s):
        err('%s: strategy holds a digit' % t)
    if len(re.findall(r'[.!?](\s|$)', s)) > 2:
        err('%s: strategy longer than two sentences' % t)

# ------------------------------------------------------------------ techs_TW.tsv
h, rows = read_tsv(os.path.join(TW, 'techs_TW.tsv'))
if h != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    err('techs_TW.tsv header %r' % h)
seen = [r['type'] for r in rows]
if sorted(seen) != sorted(THREAD):
    err('techs_TW.tsv rows %r do not match the thread %r' % (seen, THREAD))
neff = sum(1 for r in rows if r.get('effects'))
if neff * 3 > len(THREAD):
    err('%d technologies with an effect (at most a third)' % neff)
for r in rows:
    if 'bGoodyTech' in r.get('effects', '') and PLAN[r['type']]['era'] not in EARLY:
        err('%s: bGoodyTech after Classical' % r['type'])
    fl = [x for x in r['flavors'].split(';') if x]
    if not 2 <= len(fl) <= 4:
        err('%s: %d flavours' % (r['type'], len(fl)))
    for f in fl:
        n, v = f.split(':')
        if n == 'FLAVOR_MILITARY' and int(v) > 3:
            err('%s: FLAVOR_MILITARY above 3' % r['type'])
    if not r.get('quote_source'):
        err('%s: no quote_source' % r['type'])

# ------------------------------------------------------------------ re-homes
h, rows = read_tsv(os.path.join(TW, 'rehome_TW.tsv'))
mine_names = set(TXT.get('TXT_KEY_' + t, '').lower() for t in B)
for r in rows:
    if r['new_tech'] not in THREAD:
        err('re-home %s: new_tech %s not of this thread' % (r['type'], r['new_tech']))
    if not re.search(r'SAFE-(EARLIER|SAME|LATER)', r['why']):
        err('re-home %s: no SAFE verdict of rehome_check.py' % r['type'])
    if r['type'] in B:
        err('re-home %s is a building of this batch' % r['type'])

# ------------------------------------------------------------------ art
h, rows = read_tsv(os.path.join(TW, 'art_TW.tsv'))
have = set((r['id'], r['kind']) for r in rows)
need = set(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') for t in THREAD)
for t, d in B.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    need.add((i, 'icon'))
    if kind(d) != 'REG':
        need.add((i, 'splash'))
for x in sorted(need - have):
    err('art: missing %s %s' % x)
for x in sorted(have - need):
    err('art: row %s %s asks for nothing of this batch' % x)
for r in rows:
    if len(re.findall(r'[.!?](\s|$)', r['brief'])) < 2:
        err('art %s %s: brief shorter than two sentences' % (r['id'], r['kind']))

# ------------------------------------------------------------------ report
print('TW: %d technologies, %d ordinary, %d WW, %d NW; %d text keys' % (len(THREAD), count['REG'], count['WW'], count['NW'], len(TXT)))
for t in ORDER:
    print('  %-34s cc %-3s unlocks %s' % (t, PLAN[t]['cost_col'],
                                         ', '.join(TXT['TXT_KEY_' + b] for b, d in B.items() if txt(d, 'PrereqTech') == t)))
if ERR:
    for e in ERR:
        print('ERROR ' + e)
print('verify_tw: %d error(s)' % len(ERR))
sys.exit(1 if ERR else 0)
