# -*- coding: utf-8 -*-
"""Checker of batch AG (round 6 guide). Independent of tools/gen_ag.py: it does not import it and reads the staged
XML with its own regular expressions, then checks the WRITTEN pages, hints and names against it.

    python staging/AG/_work/verify_ag.py

Checks
  1. files: every concept has a title and a page; titles run "Atlas 1 - ..." to "Atlas n - ..."; every page body is at
     most HARD_LIMIT characters (the longest guide page rounds 3-5 shipped) and a warning above SOFT_LIMIT; every
     [LINK=...] target exists (live Type, staged Type or an Atlas concept); markup is only BOLD/LINK/NEWLINE/PARAGRAPH/
     ICON_BULLET; all text ASCII with no percent sign, no < > & inside the English.
  2. facts: well over 30 numbers and names on the pages recomputed from the staged XML (plot yields of all 46 wonders,
     the mountain / hazard / fresh-water rules, every Wonder of Nature's happiness and great-people points, the map-size
     quota, the discovery gold, the Earth landmark cost and tech, every spirit's number, every worldship's cost / citizens
     / city size / hall happiness, the yard's population gate and cost, the outbound wonders' costs, every capital).
  3. hints: unique, ASCII, 12-16 of them; each one's claim checked against the XML.
  4. names: unique, ASCII, a known great-person unit type, not already a name in the game, not a leader of the round,
     and every one present in the merge file and the text file.
"""
import csv, glob, io, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
AG = os.path.dirname(HERE)
ST = os.path.dirname(AG)
HZ = os.path.dirname(ST)
MOD = os.path.dirname(HZ)
HARD_LIMIT = 12599
SOFT_LIMIT = 8000
FAIL, WARN, N = [], [], [0]


def check(ok, msg):
    N[0] += 1
    if not ok:
        FAIL.append(msg)


def read(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


def strip_comments(s):
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


def blocks(path, tag):
    s = strip_comments(read(path))
    return re.findall(r'<%s>(.*?)</%s>' % (tag, tag), s, re.S)


def one(block, tag, default=None):
    m = re.search(r'<%s>\s*([^<]*?)\s*</%s>' % (tag, tag), block)
    return m.group(1) if m else default


def staged(batch, kind):
    return glob.glob(os.path.join(ST, batch, 'Modules', 'Horizons', 'Horizons_%s_CIV4%s.xml' % (batch, kind)))


def texts(paths):
    t = {}
    for p in paths:
        for tag, en in re.findall(r'<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', strip_comments(read(p)), re.S):
            t[tag.strip()] = en.strip()
    return t


LIVE_TXT = texts(glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True))
STAGED_TXT = texts(glob.glob(os.path.join(ST, 'A[A-Z]', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')))
TXT = dict(LIVE_TXT)
TXT.update(STAGED_TXT)

# ------------------------------------------------------------------------------------------------ 1. files
CON = os.path.join(AG, 'Modules', 'Horizons', 'Horizons_AG_CIV4NewConceptInfos.xml')
GT = os.path.join(AG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AG_CIV4GameText.xml')
HINTF = os.path.join(AG, 'Modules', 'Horizons', 'Horizons_AG_CIV4Hints.xml')
UNITF = os.path.join(AG, 'Modules', 'Horizons', 'zDepend_Horizons_AG_CIV4UnitInfos.xml')
for p in (CON, GT, HINTF, UNITF):
    check(os.path.exists(p), 'missing file %s' % p)
    raw = io.open(p, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        FAIL.append('%s is not ASCII' % os.path.basename(p))
AGT = texts([GT])
for k, v in AGT.items():
    check('%' not in v, '%s: percent sign' % k)
    check(not re.search(r'[<>]', v) and '&' not in v.replace('&amp;', ''), '%s: < > or & in the text' % k)
concepts = re.findall(r'<Type>(CONCEPT_HZ_\w+)</Type>', read(CON))
check(len(concepts) >= 7, 'fewer than 7 Atlas pages')
PAGE = {}
titles = []
for c in concepts:
    k = 'TXT_KEY_' + c
    check(k in AGT and k + '_PEDIA' in AGT, '%s: title or page text missing' % c)
    titles.append(AGT.get(k, ''))
    PAGE[c] = AGT.get(k + '_PEDIA', '')
for i, t in enumerate(titles, 1):
    check(t.startswith('Atlas %d - ' % i), 'title %d is %r' % (i, t))
STAGED_TYPES = set()
for p in glob.glob(os.path.join(ST, '*', 'Modules', 'Horizons', '*.xml')):
    STAGED_TYPES.update(re.findall(r'<Type>(\w+)</Type>', strip_comments(read(p))))
LIVE_TYPES = set(json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))['types'])
for c, body in PAGE.items():
    check(len(body) <= HARD_LIMIT, '%s: %d characters (limit %d)' % (c, len(body), HARD_LIMIT))
    if len(body) > SOFT_LIMIT:
        WARN.append('%s: %d characters (above %d)' % (c, len(body), SOFT_LIMIT))
    for tgt in re.findall(r'\[LINK=([^\]]+)\]', body):
        check(tgt in LIVE_TYPES or tgt in STAGED_TYPES or tgt in concepts, '%s: link to unknown %s' % (c, tgt))
    for mk in re.findall(r'\[([A-Z_\\]+)[:=\]]', body):
        check(mk.lstrip('\\') in ('BOLD', 'LINK', 'NEWLINE', 'PARAGRAPH', 'ICON_BULLET'), '%s: markup %s' % (c, mk))
    check(body.count('[BOLD]') == body.count('[\\BOLD]') and body.count('[LINK=') == body.count('[\\LINK]'), '%s: unbalanced markup' % c)
ALL = '\n'.join(PAGE.values())
PLAIN = re.sub(r'\[LINK=[^\]]*\]|\[\\LINK\]|\[BOLD\]|\[\\BOLD\]', '', ALL)


def rows_of(prefix):
    """bullet rows (plain text) that start with the BOLD linked name of a Type (the entry rows, not mentions)"""
    out = {}
    for body in PAGE.values():
        for r in body.split('[ICON_BULLET]'):
            m = re.match(r'\[BOLD\]\[LINK=(%s\w*)\]' % prefix, r)
            if m and m.group(1) not in out:
                out[m.group(1)] = re.sub(r'\[LINK=[^\]]*\]|\[\\LINK\]|\[BOLD\]|\[\\BOLD\]', '', r.split('[NEWLINE]')[0])
    return out


# ------------------------------------------------------------------------------------------------ 2. facts
FACTS = [0]


def fact(ok, msg):
    FACTS[0] += 1
    check(ok, msg)


def sgn(v):
    return ('+' if v >= 0 else '-') + '{:,}'.format(abs(v))


feat = {}
for b in ('AN', 'AS'):
    for blk in blocks(staged(b, 'FeatureInfos')[0], 'FeatureInfo'):
        feat[one(blk, 'Type')] = (b, blk)
frows = rows_of('FEATURE_PLATY_HZ_NW_')
fact(len(frows) == len(feat) == 46, 'pages list %d of %d natural wonders' % (len(frows), len(feat)))
for t, (b, blk) in feat.items():
    y = [int(x) for x in re.findall(r'<iYield(?:Change)?>(-?\d+)</iYield(?:Change)?>', re.search(r'<YieldChanges>(.*?)</YieldChanges>', blk, re.S).group(1))]
    words = ', '.join('%s %s' % (sgn(v), w) for v, w in zip(y, ('food', 'production', 'commerce')) if v)
    row = frows.get(t, '')
    fact(('plot ' + words) in row, '%s: plot yield %r not on its row' % (t, words))
    fact(('counts as a mountain' in row) == ('<bCountsAsPeak>1</bCountsAsPeak>' in blk), '%s: mountain rule' % t)
    fact(('hazard' in row) == bool(re.search(r'<iTurnDamage>[1-9]', blk)), '%s: hazard rule' % t)
    fact(('fresh water for the land' in row) == ('<bAddsFreshWater>1</bAddsFreshWater>' in blk), '%s: fresh water rule' % t)
    d = one(blk, 'iDefense')
    fact((('+%s percent defence for units' % d) in row) if d else ('defence for units' not in row), '%s: defence' % t)
# every Wonder of Nature: happiness and great-people points on its wonder's row
won = {}
for blk in blocks(staged('AB', 'BuildingInfos')[0], 'BuildingInfo'):
    fs = re.findall(r'<FeatureType>(FEATURE_PLATY_HZ_NW_\w+)</FeatureType>', blk)
    if len(fs) == 1 and len(re.findall(r'<FeatureType>', blk)) == 1:
        won[fs[0]] = blk
GPW = {'UNIT_SCIENTIST': 'Great Scientist', 'UNIT_ARTIST': 'Great Artist', 'UNIT_PROPHET': 'Great Prophet',
       'UNIT_GREAT_ENGINEER': 'Great Engineer', 'UNIT_MERCHANT': 'Great Merchant'}
for t, blk in won.items():
    row = frows.get(t, '')
    h = one(blk, 'iHappiness')
    if h:
        fact(('%s happiness' % sgn(int(h))) in row, '%s: landmark happiness %s' % (t, h))
    g = one(blk, 'iGreatPeopleRateChange')
    if g:
        fact(('%s %s point' % (g, GPW[one(blk, 'GreatPeopleUnitType')])) in row, '%s: landmark great-people points' % t)
    if t in feat and feat[t][0] == 'AS':
        fact(('{:,} hammers'.format(int(one(blk, 'iCost')))) in row, '%s: landmark cost' % t)
        fact(TXT['TXT_KEY_' + one(blk, 'PrereqTech')] in row, '%s: landmark technology' % t)
earth_won = [won[t] for t in feat if feat[t][0] == 'AN']
costs = set(one(b, 'iCost') for b in earth_won)
techs = set(one(b, 'PrereqTech') for b in earth_won)
fact(len(costs) == 1 and ('costs only %s hammers' % costs.pop()) in PLAIN, 'Earth landmark cost')
fact(len(techs) == 1 and ('which needs %s' % TXT['TXT_KEY_' + techs.pop()]) in PLAIN, 'Earth landmark technology')
# quota and discovery gold
atlas = read(os.path.join(ST, 'AY', 'Python', 'Contrib', 'HzAtlas.py'))
quota = dict((k, int(v)) for k, v in re.findall(r'"WORLDSIZE_(\w+)":\s*(\d+)', atlas))
for k, v in quota.items():
    fact(('%s %d' % (k.title(), v)) in PLAIN, 'quota %s %d not on the Earth page' % (k, v))
alls = re.search(r'EARTH_ALL_SIZES\s*=\s*\(([^)]*)\)', atlas).group(1)
fact(all(s.replace('WORLDSIZE_', '').title() in PLAIN for s in re.findall(r'"(\w+)"', alls)) and ': all 28' in PLAIN, 'quota: all sizes')
gold = re.search(r'iFirstGold\s*=\s*(\d+)', read(os.path.join(MOD, 'Assets', 'Python', 'Platyping', 'NaturalWonders.py'))).group(1)
fact(('rewarded with %s gold' % gold) in PLAIN, 'discovery gold %s' % gold)
# spirits: each spirit's single number appears right after its name
aa = dict((one(b, 'Type'), b) for b in blocks(staged('AA', 'BuildingInfos')[0], 'BuildingInfo'))
for t, blk in aa.items():
    name = STAGED_TXT[one(blk, 'Description')]
    nums = [int(x) for x in re.findall(r'<(?:i\w+|iCommerce|iYield)>(-?\d+)</', re.sub(r'<(iCost|iAsset)>-?\d+</\1>', '', blk)) if int(x) not in (0,)]
    nums = [x for x in nums if x != 1 or 'iGlobal' in blk] or nums
    m = re.search(re.escape(name) + r' ([^;.]*)', PLAIN)
    fact(m is not None and any(str(abs(v)) in m.group(1) for v in nums), 'spirit %s: number not on the page' % name)
    ob = one(blk, 'ObsoleteTech')
    era_line = [l for l in PLAIN.split('\n') if name in l]
    fact(bool(era_line) and ((('ends with ' + TXT['TXT_KEY_' + ob]) in era_line[0]) if ob else ('never ends' in era_line[0])), 'spirit %s: end' % name)
# worldships
ships = blocks(staged('AX', 'UnitInfos')[0], 'UnitInfo')
srows = rows_of('UNIT_HZ_WORLDSHIP_')
fact(len(srows) == len(ships) == 6, 'worldship rows %d' % len(srows))
for blk in ships:
    t = one(blk, 'Type')
    take = int(re.search(r'changePopulation\(-(\d+)\)', blk).group(1))
    stay = int(re.search(r'getPopulation\(\) - \d+ >= (\d+)', blk).group(1))
    hall = re.search(r"'(BUILDING_HZ_DEPARTURE_\w+)'", blk).group(1)
    hb = [b for b in blocks(staged('AX', 'BuildingInfos')[0], 'BuildingInfo') if one(b, 'Type') == hall][0]
    row = srows.get(t, '')
    fact('{:,} hammers'.format(int(one(blk, 'iCost'))) in row, '%s: cost' % t)
    fact(('takes %d citizens' % take) in row and ('at least %d' % (take + stay)) in row, '%s: citizens / city size' % t)
    fact(('%s happiness,' % sgn(int(one(hb, 'iHappiness')))) in row, '%s: hall happiness' % t)
    fact(one(blk, 'iMaxGlobalInstances') == '1', '%s: not a world unit' % t)
yard = [b for b in blocks(staged('AX', 'BuildingInfos')[0], 'BuildingInfo') if one(b, 'iMaxPlayerInstances') == '1'][0]
gate = re.search(r'<AttributeType>ATTRIBUTE_POPULATION</AttributeType>\s*<Constant>(\d+)</Constant>', yard).group(1)
fact(('more than %s citizens' % gate) in PLAIN, 'yard gate %s' % gate)
fact(('{:,} hammers'.format(int(one(yard, 'iCost')))) in PLAIN, 'yard cost')
# outbound wonders
for blk in blocks(staged('AO', 'BuildingInfos')[0], 'BuildingInfo'):
    t = one(blk, 'Type')
    r = rows_of(t).get(t, '')
    fact('{:,} hammers'.format(int(one(blk, 'iCost'))) in r and TXT['TXT_KEY_' + one(blk, 'PrereqTech')] in r, '%s: cost / tech' % t)
    for tag in ('YieldPerPopChanges', 'CommercePerPopChanges'):
        m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), blk, re.S)
        if m:
            for v in re.findall(r'>(-?\d+)<', m.group(1)):
                if int(v):
                    s = ('%.2f' % (abs(int(v)) / 100.0)).rstrip('0').rstrip('.')
                    fact(('%s %s' % ('+' + s if int(v) > 0 else '-' + s, '')) in r and 'per citizen of the city' in r, '%s: per-citizen %s' % (t, v))
# the Great Survey: every choice named on the page, the do-nothing one last in the popup; reserves list the vegetation of HzAtlas
sv_evs = re.findall(r'<Event>(EVENT_HZ_GREAT_SURVEY_\d+)</Event>', read(staged('AY', 'EventTriggerInfos')[0]))
for e in sv_evs:
    fact(STAGED_TXT['TXT_KEY_' + e].split(':')[0].rstrip('.') in PLAIN, 'survey choice %s named' % e)
fact(('offers %s choices' % ('two', 'three', 'four')[len(sv_evs) - 2]) in PLAIN, 'survey: number of choices')
veg = re.findall(r'"(FEATURE_\w+)"', (re.search(r'RESERVE_VEGETATION = \((.*?)\)', atlas, re.S) or re.search('()', '')).group(1))
if veg:
    m = re.search(r'plain vegetation \(([^)]*)\)', PLAIN)
    fact(m is not None and len(re.split(r', | or ', m.group(1))) == len(veg), 'survey: %d reserve vegetation types' % len(veg))
rsv = re.search(r'\ndef _reservable\(.*?(?=\ndef )', atlas, re.S)
if rsv:
    rs = re.search(r'^RESERVE_SPACE\s*=\s*(True|False)', atlas, re.M)
    fact(rs is not None and (('Space wonders never take reserves' in PLAIN) == (rs.group(1) == 'False')), 'survey: space reserves (RESERVE_SPACE)')
    fact(('Map - Personalized on, no wooded plot' in PLAIN) == ('GAMEOPTION_MAP_PERSONALIZED' in atlas), 'survey: personalised map rule')
help3 = STAGED_TXT.get('TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP', '')
fact(('may take a reserve: a plot in your land or another nation' in PLAIN) == ('another nation' in help3), 'survey: reserves in foreign land')
stories_obs = any('<ObsoleteTech>' in b for bt in ('AV', 'AW') for b in blocks(staged(bt, 'EventTriggerInfos')[0], 'EventTriggerInfo'))
fact(('No story expires' in PLAIN) != stories_obs, 'stories expire: %s' % stories_obs)
# "Near a capital": the clean-up spares a feature with food or production; the page names exactly the new ones it does not
bare = [STAGED_TXT[one(b, 'Description')] for t, (bb, b) in feat.items() if bb == 'AN' and
        all(int(x) <= 0 for x in re.findall(r'<iYield(?:Change)?>(-?\d+)<', re.search(r'<YieldChanges>(.*?)</YieldChanges>', b, re.S).group(1))[:2])]
fact((not bare and 'All 28 new wonders of the Earth give food or production' in PLAIN) or (bare and all(x in PLAIN for x in bare)), 'capital clean-up: %s' % bare)
# liners named on the Worldships page with their newcomers
outx = read(glob.glob(os.path.join(ST, 'OU', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml'))[0])
for name, pop in re.findall(r'<English>([^<]+)</English>\s*</TEXT>\s*<TEXT>\s*<Tag>TXT_KEY_UNIT_HZ_\w+_HELP</Tag>\s*<English>[^<]*?the city gains (\d+) population', outx):
    fact(('%s (%s citizens)' % (name, pop)) in PLAIN, 'liner %s %s' % (name, pop))
# capitals
for b in ('AP', 'AQ'):
    for blk in blocks(staged(b, 'CivilizationInfos')[0], 'CivilizationInfo'):
        cap = re.search(r'<City>(\w+)</City>', blk).group(1)
        fact(('capital %s,' % STAGED_TXT[cap]) in PLAIN, '%s: capital' % one(blk, 'Type'))
# overview counts
fact('16 new civilizations with 17 leaders' in PLAIN or re.search(r'(\d+) new civilizations with (\d+) leaders', PLAIN) is not None, 'overview: peoples')
nciv = len(blocks(staged('AP', 'CivilizationInfos')[0], 'CivilizationInfo')) + len(blocks(staged('AQ', 'CivilizationInfos')[0], 'CivilizationInfo'))
nlead = len(blocks(staged('AP', 'LeaderHeadInfos')[0], 'LeaderHeadInfo')) + len(blocks(staged('AQ', 'LeaderHeadInfos')[0], 'LeaderHeadInfo'))
fact(('%d new civilizations with %d leaders' % (nciv, nlead)) in PLAIN, 'overview: %d civilizations, %d leaders' % (nciv, nlead))
ntrig = sum(len(blocks(p, 'EventTriggerInfo')) for b in ('AV', 'AW') for p in staged(b, 'EventTriggerInfos'))
fact(('(%d in all)' % ntrig) in PLAIN, 'overview: %d stories' % ntrig)

# ------------------------------------------------------------------------------------------------ 3. hints
hints = json.load(io.open(os.path.join(HERE, 'hints_AG.json'), encoding='utf-8'))
check(12 <= len(hints) <= 16, '%d hints' % len(hints))
check(len(set(hints)) == len(hints), 'duplicate hints')
for i, h in enumerate(hints, 1):
    check(all(ord(ch) < 128 for ch in h) and '%' not in h, 'hint %d: ASCII / percent' % i)
    check(TXT.get('TXT_KEY_HZ_ATLAS_HINT_%d' % i) == h or AGT.get('TXT_KEY_HZ_ATLAS_HINT_%d' % i) == h.replace('&', 'and'), 'hint %d not written' % i)
HINT = '\n'.join(hints)
peaks = sorted(STAGED_TXT[one(b, 'Description')] for t, (bb, b) in feat.items() if '<bCountsAsPeak>1' in b)
haz = sorted(STAGED_TXT[one(b, 'Description')] for t, (bb, b) in feat.items() if re.search(r'<iTurnDamage>[1-9]', b))
fresh = sorted(STAGED_TXT[one(feat[t][1], 'Description')] for t, b in won.items() if '<bProvidesFreshWater>1' in b)
health = [STAGED_TXT[one(b, 'Description')] for t, (bb, b) in feat.items() if one(b, 'iHealthPercent')]
fact(all(p in HINT for p in peaks) and len(peaks) == 4, 'hint: the mountain wonders are %s' % peaks)
fact(all(re.sub(r' \(.*', '', p) in HINT for p in haz) and len(haz) == 2, 'hint: the hazards are %s' % haz)
fact(all(re.sub(r' \(.*', '', p).replace('Perito Moreno Glacier', 'Perito Moreno Glacier') in HINT for p in fresh) and len(fresh) == 3, 'hint: fresh water %s' % fresh)
fact(health == ['Giant Sequoias'] and '+1 health' in HINT, 'hint: health %s' % health)
fact(('only %s hammers' % one(earth_won[0], 'iCost')) in HINT and TXT['TXT_KEY_' + one(earth_won[0], 'PrereqTech')] in HINT, 'hint: landmark cost / tech')
stories = [b for bt in ('AV', 'AW') for b in blocks(staged(bt, 'EventTriggerInfos')[0], 'EventTriggerInfo')]
fact(all(re.findall(r'<Building>(\w+)</Building>', b) == ['BUILDING_HZ_WONDER_OF_NATURE_' + re.findall(r'FEATURE_PLATY_HZ_NW_(\w+)', b)[0]]
         for b in stories) and "only a city that has built it hears the wonder's story" in HINT, 'hint: stories need the Wonder of Nature')
pace = re.search(r'STORY_PACE = \((.*?)\n\)', atlas, re.S)
if pace:
    pp = dict((p, (int(a), int(b))) for p, a, b in re.findall(r'\("(\w+)", (\d+), (\d+)\)', pace.group(1)))
    fact(('within %d turns of that' % pp['EVENTTRIGGER_HZ_AV_'][0]) in PLAIN, 'pacing: story window')
    fact(('hears them %d turns apart' % pp['EVENTTRIGGER_HZ_AO_'][1]) in PLAIN, 'pacing: report gap')
    gap = int(re.search(r'AX_SPACING\s*=\s*(\d+)', atlas).group(1))
    order = re.findall(r'"(EVENTTRIGGER_HZ_AX_\w+)"', re.search(r'AX_LETTERS = \((.*?)\)', atlas, re.S).group(1))
    fact(('the first %d turns after its first ship departs, each of the others %d turns after the one before' % (gap, gap)) in PLAIN, 'pacing: letters')
    titles = re.search(r'growing distance: (.*?)\. They are not drawn', PLAIN)
    fact(titles is not None and len(titles.group(1).split('; ')) == len(order) == 8, 'pacing: letters listed in AX_LETTERS order (%d)' % len(order))
    n_av = len(stories)
    per = pp['EVENTTRIGGER_HZ_AV_']
    most = max([sum(1 for r in range(n_av) if (r * per[1]) % per[0] == s) for s in range(per[0])])
    fact(('never more than %d stories on one turn' % most) in PLAIN, 'pacing: stories per turn %d' % most)
fact(('Duel map only %d of the 28' % quota['DUEL']) in HINT, 'hint: Duel quota')
fact(all('<bNeverCapture>1</bNeverCapture>' in b for b in aa.values()), 'hint: spirits are never captured')
late = [b for b in aa.values() if one(b, 'ObsoleteTech') is None]
fact(len(late) == 6, 'hint: %d spirits never end (Transhuman + Stellar = 6)' % len(late))
need = re.findall(r'<Building>(\w+)</Building>', read(staged('AO', 'EventTriggerInfos')[0]))
fact(all(b in need for b in ('BUILDING_VOYAGER_PROGRAM', 'BUILDING_KEPLER_SPACE_TELESCOPE', 'BUILDING_BREAKTHROUGH_STARSHOT')), 'hint: old wonders with reports')
ac = [b for b in ships if one(b, 'Type') == 'UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI'][0]
fact('-20)' in ac and '>= 100' in ac and 'city of 120' in HINT, 'hint: Alpha Centauri numbers')
fact(('more than %s citizens' % gate) in HINT, 'hint: yard gate')
halls = [b for b in blocks(staged('AX', 'BuildingInfos')[0], 'BuildingInfo') if 'DEPARTURE' in one(b, 'Type')]
fact(len(halls) == 6 and all('<bNeverCapture>1</bNeverCapture>' in b for b in halls), 'hint: halls never captured')

# ------------------------------------------------------------------------------------------------ 4. names


def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', s)


rows = list(csv.DictReader(io.open(os.path.join(HERE, 'gp_names_AG.tsv'), encoding='utf-8'), delimiter='\t'))
check(35 <= len(rows) <= 50, '%d names' % len(rows))
existing = set()
for r in csv.DictReader(io.open(os.path.join(HZ, 'content', 'r6', 'names_existing_r6.tsv'), encoding='utf-8'), delimiter='\t'):
    existing.add(norm(r['name']))
for p in glob.glob(os.path.join(ST, '*', '_work', 'gp_names_*.tsv')) + glob.glob(os.path.join(ST, '*', 'gp_names_*.tsv')):
    if os.path.basename(p) != 'gp_names_AG.tsv':
        for r in csv.DictReader(io.open(p, encoding='utf-8'), delimiter='\t'):
            existing.add(norm(r['name']))
leaders = set(norm(STAGED_TXT[k]) for k in STAGED_TXT if re.match(r'TXT_KEY_LEADER_HZ_[A-Z_]+$', k) and not k.endswith('_PEDIA'))
check(len(leaders) == nlead, 'leader names found %d of %d' % (len(leaders), nlead))
merge = read(UNITF)
seen = set()
for r in rows:
    nm = r['name']
    check(all(ord(c) < 128 for c in nm + r.get('why', '') + r.get('source', '')), '%s: not ASCII' % nm)
    check(norm(nm) not in seen, '%s: twice' % nm)
    seen.add(norm(nm))
    check(norm(nm) not in existing, '%s: already a name in the game' % nm)
    check(norm(nm) not in leaders and not any(norm(nm) in l or l in norm(nm) for l in leaders if len(l) > 5), '%s: a leader of the round' % nm)
    check(r['unit_type'] in ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_GREAT_ENGINEER', 'UNIT_DOCTOR', 'UNIT_ARTIST', 'UNIT_PROPHET',
                             'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY'), '%s: unit type' % nm)
    check(bool(r.get('source', '').strip()) and bool(r.get('years', '').strip()), '%s: source / years missing' % nm)
    key = 'TXT_KEY_GREAT_PERSON_HZ_' + re.sub(r'[^A-Z0-9]+', '_', nm.upper()).strip('_')
    check(('<UniqueName>%s</UniqueName>' % key) in merge and AGT.get(key) == nm, '%s: not in the merge file / text' % nm)
check(merge.count('<UniqueName>') == len(rows), 'merge file holds %d names, table %d' % (merge.count('<UniqueName>'), len(rows)))
check(merge.count('<FormationType>FORMATION_TYPE_DEFAULT</FormationType>') == merge.count('<UnitInfo>'), 'FormationType not restated')

# ------------------------------------------------------------------------------------------------ report
for w in WARN:
    print('warning:', w)
for f in FAIL:
    print('FAIL:', f)
print('verify_ag: %d checks (%d facts recomputed from the staged XML), %d pages (%s chars), %d hints, %d names - %s' % (
    N[0], FACTS[0], len(PAGE), '/'.join(str(len(b)) for b in PAGE.values()), len(hints), len(rows),
    '%d FAILED' % len(FAIL) if FAIL else 'all passed'))
sys.exit(1 if FAIL else 0)
