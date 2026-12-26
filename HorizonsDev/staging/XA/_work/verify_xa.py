# -*- coding: ascii -*-
"""Checker for Horizons batch XA (round 8, "the Almanac"): the rules of this batch the general validator cannot know.

    python verify_xa.py        -> prints every problem, then "verify_xa: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_xa.py), so it also catches a stale or hand-edited output. Rules checked:
  quota      30 ordinary buildings + 10 World Wonders, every one of the seven themes present (gen_xa.py's theme tags)
  techs      every PrereqTech / ObsoleteTech is a LIVE enabled technology of tech_tree_r8.tsv, never a round-8 plan
             technology; obsolete well after the prerequisite
  eras       the technology's era lies in the theme's era span of pack_topics_r8.md Part 2, at most one era outside
             (reported as a NOTE, listed in notes_XA.md)
  cost       iCost = the mod's cost table at the frozen cost column (content/r7/cost_columns.tsv) x1 / x6
  shape      Earth only, iHurryCostModifier 100, MovieDefineTag and iConquestProb 100 on wonders only, no NW
  refs       BUILDING_HZ_* references stay inside XA; every other referenced building is live and unlocks no later
             than the referring building (for OR lists: at least one member); no player-wide tag on an ordinary building;
             no continuous bonus gate (Bonus / PrereqBonuses) on a wonder
  texts      ASCII, no % < > & [ ] or double hyphen; pedia 90-160 words; strategy without digits, at most three
             sentences; display names unused in names_existing_r8.tsv and in every other staged batch
  art        an icon row per building, a splash row per wonder
"""
import glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
XA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(XA))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
P = []
NOTES = []


def bad(msg):
    P.append(msg)


def tsv(path):
    lines = io.open(path, encoding='utf-8-sig').read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def words(s):
    return len(s.split())


ERAS = ['Prehistoric', 'Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information',
        'Nanotech', 'Transhuman', 'Stellar']
THEMES = {'G03': ('Prehistoric', 'Prehistoric'), 'G07': ('Ancient', 'Renaissance'), 'G16': ('Medieval', 'Information'),
          'G24': ('Renaissance', 'Industrial'), 'G25': ('Medieval', 'Industrial'), 'G47': ('Industrial', 'Information'),
          'G60': ('Information', 'Nanotech')}

# ------------------------------------------------------------------ live technologies
_, TT = tsv(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'))
TECH = dict((r['type'], r) for r in TT)
_, CC = tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'))
COST_COL = dict((r['type'], int(r['cost_col'])) for r in CC)
_, PLAN = tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'))
R8_TECHS = set(r['type'] for r in PLAN if r.get('round') == '8')


def tech_ok(t, what, owner):
    r = TECH.get(t)
    if r is None or r['enabled'] != 'yes':
        bad('%s %s %s is not a live enabled technology' % (owner, what, t))
        return False
    if t in R8_TECHS:
        bad('%s %s %s is a round-8 plan technology (live ones only)' % (owner, what, t))
        return False
    if t not in COST_COL:
        bad('%s %s %s has no frozen cost column' % (owner, what, t))
        return False
    return True


# ------------------------------------------------------------------ the generator's theme tags (from table_XA.md)
THEME_OF = {}
for ln in io.open(os.path.join(HERE, 'table_XA.md'), encoding='ascii').read().splitlines()[2:]:
    cells = [c.strip() for c in ln.strip('|').split('|')]
    THEME_OF[cells[0]] = cells[2]

# ------------------------------------------------------------------ texts
tf = os.path.join(XA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_XA_CIV4GameText.xml')
raw = open(tf, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    bad('GameText holds a non-ASCII byte')
TXT = {}
for t in ET.fromstring(raw).iter(GNS + 'TEXT'):
    TXT[t.find(GNS + 'Tag').text] = t.find(GNS + 'English').text or ''
for k, v in TXT.items():
    for ch in '%<>&[]':
        if ch in v:
            bad('%s holds %r' % (k, ch))
    if '--' in v:
        bad('%s holds a double hyphen (long dash)' % k)

# names used elsewhere: the live game (all kinds, dead rows too) and every other staged batch
_, NAMES = tsv(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'))
TAKEN = set((r.get('name') or '').strip().lower() for r in NAMES)
OTHER = {}
for f in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'XA' + os.sep in f:
        continue
    try:
        root = ET.parse(f).getroot()
    except Exception:
        continue
    for t in root.iter(GNS + 'TEXT'):
        tag = t.find(GNS + 'Tag')
        en = t.find(GNS + 'English')
        if tag is None or en is None or not en.text:
            continue
        if re.search(r'_(PEDIA|STRATEGY|QUOTE|HELP|DESC\w*)$', tag.text or ''):
            continue
        OTHER[en.text.strip().lower()] = f.split(os.sep + 'staging' + os.sep)[1].split(os.sep)[0]

# ------------------------------------------------------------------ buildings
bf = os.path.join(XA, 'Modules', 'Horizons', 'Horizons_XA_CIV4BuildingInfos.xml')
root = ET.parse(bf).getroot()
BLD = {}
for bi in root.iter(NS + 'BuildingInfo'):
    BLD[bi.find(NS + 'Type').text] = bi


def g(bi, tag):
    e = bi.find(NS + tag)
    return e.text if e is not None else None


def kind(bi):
    if g(bi, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if g(bi, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


def col(tech):
    return COST_COL.get(tech, 999)


PLAYER_WIDE = ['GlobalBuildingExtraCommerces', 'GlobalCommerceModifiers', 'iGlobalHealth', 'iGlobalHappiness',
               'BuildingHappinessChanges', 'FreeBuilding', 'SpecialistYieldChanges', 'SpecialistCommerceChanges']
EFFECT_TAGS = ['CommerceChanges', 'CommerceModifiers', 'YieldChanges', 'YieldModifiers', 'iHealth', 'iHappiness',
               'SpecialistCounts', 'HealUnitCombatTypes', 'ExtraFreeBonuses', 'GlobalBuildingExtraCommerces',
               'iTradeRouteModifier', 'PropertyManipulators', 'iAreaHealth', 'iAreaHappiness']
count = {'REG': 0, 'WW': 0, 'NW': 0}
themes = {}
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    name = TXT.get('TXT_KEY_' + t, '')
    th = THEME_OF.get(name)
    if th not in THEMES:
        bad('%s has no theme in table_XA.md' % t)
    else:
        themes.setdefault(th, {'REG': 0, 'WW': 0, 'NW': 0})[k] += 1
    tech = g(bi, 'PrereqTech')
    if not tech_ok(tech, 'PrereqTech', t):
        continue
    want = COST_BASE[COST_COL[tech]] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %d says %d' % (t, g(bi, 'iCost'), COST_COL[tech], want))
    obs = g(bi, 'ObsoleteTech')
    if obs and tech_ok(obs, 'ObsoleteTech', t) and col(obs) < col(tech) + 8:
        bad('%s obsoletes too soon (%s at column %d after %s at %d)' % (t, obs, col(obs), tech, col(tech)))
    if th in THEMES:
        era = TECH[tech]['era']
        lo, hi = (ERAS.index(x) for x in THEMES[th])
        i = ERAS.index(era)
        if i < lo - 1 or i > hi + 1:
            bad('%s (%s) sits in the %s era, far outside its theme span %s-%s' % (t, th, era, THEMES[th][0], THEMES[th][1]))
        elif i < lo or i > hi:
            NOTES.append('%s (%s) sits in the %s era, one era outside the theme span %s-%s' % (
                t, th, era, THEMES[th][0], THEMES[th][1]))
    if g(bi, 'iHurryCostModifier') != '100':
        bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    if [c.text for c in bi.find(NS + 'MapCategoryTypes')] != ['MAPCATEGORY_EARTH']:
        bad('%s must be an Earth building' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if k == 'NW':
        bad('%s: the Almanac has no National Wonders' % t)
    if k == 'WW' and g(bi, 'iConquestProb') != '100':
        bad('%s World Wonder needs iConquestProb 100' % t)
    if not any(bi.find(NS + e) is not None for e in EFFECT_TAGS):
        bad('%s has no effect' % t)
    if k == 'REG':
        for tag in PLAYER_WIDE:
            if bi.find(NS + tag) is not None:
                bad('%s ordinary building carries the player-wide tag %s' % (t, tag))
    if k == 'WW' and (bi.find(NS + 'Bonus') is not None or bi.find(NS + 'PrereqBonuses') is not None):
        bad('%s wonder carries a continuous bonus gate' % t)
    # references to other buildings
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings'):
        lst = bi.find(NS + tag)
        if lst is None:
            continue
        members = [e.text for e in lst.iter(NS + 'BuildingType')]
        cols = []
        for b in members:
            if b.startswith('BUILDING_HZ_'):
                if b not in BLD:
                    bad('%s names %s, which is not a building of batch XA' % (t, b))
                    continue
                cols.append(col(g(BLD[b], 'PrereqTech')))
            else:
                rb = R['buildings'].get(b)
                if not rb or not rb.get('live'):
                    bad('%s names %s, which is not a live building' % (t, b))
                    continue
                cols.append(col(rb.get('tech')) if rb.get('tech') else 0)
        if tag == 'PrereqInCityBuildings' and cols and max(cols) > col(tech):
            bad('%s %s unlocks later than the building itself' % (t, tag))
        if tag == 'PrereqOrBuildings' and cols and min(cols) > col(tech):
            bad('%s %s: no member unlocks by the building\'s own technology' % (t, tag))
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch XA' % (t, e.text))
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    if not 90 <= n <= 160:
        bad('%s pedia has %d words (90-160)' % (t, n))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if len(re.findall(r'[.!?](\s|$)', s)) > 3:
        bad('%s strategy is too long' % t)
    if name.lower() in TAKEN:
        bad('%s display name %r is already used in the game' % (t, name))
    if name.lower() in OTHER:
        bad('%s display name %r is also used by staged batch %s' % (t, name, OTHER[name.lower()]))

for k, want in (('REG', 30), ('WW', 10)):
    if count[k] != want:
        bad('quota: %d %s, the brief asks for %d' % (count[k], k, want))
for th in THEMES:
    if th not in themes:
        bad('theme %s has no building' % th)

# ------------------------------------------------------------------ art
head, arows = tsv(os.path.join(XA, 'art_XA.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_XA.tsv header wrong')
have = set((r['id'], r['kind']) for r in arows)
for t, bi in BLD.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % t)
    if kind(bi) != 'REG' and (i, 'splash') not in have:
        bad('art: no splash for %s' % t)
for r in arows:
    if len(r['brief'].split()) < 15:
        bad('art: brief of %s %s is too thin' % (r['id'], r['kind']))

for n in NOTES:
    print('NOTE: ' + n)
for p in P:
    print('PROBLEM: ' + p)
print('verify_xa: %d buildings (%s), themes %s, %d notes, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items()) if kv[1]),
    ' '.join('%s=%d+%d' % (th, themes[th]['REG'], themes[th]['WW']) for th in sorted(themes)), len(NOTES), len(P)))
sys.exit(1 if P else 0)
