# -*- coding: utf-8 -*-
"""Checker of batch MA (read-only). Rules of the batch, on the generated files and the generator's table:
 1 fourteen units, Types UNIT_HZ_*, unique, not an existing Type
 2 technology live (enabled in tech_tree_r8.tsv), era Prehistoric..Classical, column <= 42
 3 MapCategoryTypes = EARTH on every unit
 4 upgrade target exists live, sits at a later column; every merge source exists live and sits at an earlier column
 5 cost and strength lie between the line neighbours (merge sources below, upgrade target above)
 6 UnitAIs: at least one role the AI can train (not only MERCHANT / ENGINEER / GENERAL / PROPHET / SPY ...)
 7 display names collide with no existing display name (names_existing_r8.tsv, all kinds) and no other staged batch
 8 texts ASCII, no percent / angle brackets / ampersand / double dash; pedia 80-160 words; help present
 9 art: mesh group 0 early art = the unit's own define, which exists with the Horizons button path
10 merge entries: Type live, FormationType restated, every tag a merge loses restated when the live unit has it
11 gating bonuses are revealed no later than the unit's technology; ObsoleteTech not before the upgrade target's tech
12 art_MA.tsv: header and one icon row per unit
"""
import csv, os, re, sys, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ma as G

MA = G.MA
S = G.S
C8 = os.path.join(S, 'content', 'r8')
errs, notes = [], []


def err(m):
    errs.append(m)


def ln(e):
    return G.ln(e)


def kids(e, tag):
    c = G.child(e, tag)
    return [x for x in c if ln(x)] if c is not None else []


def txt(e, tag):
    c = G.child(e, tag)
    return (c.text or '').strip() if c is not None else None


TECH = {r['type']: r for r in csv.DictReader(open(os.path.join(C8, 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t')}


def col(t):
    return int(TECH[t]['iGridX'])


NAMES = list(csv.DictReader(open(os.path.join(C8, 'names_existing_r8.tsv'), encoding='utf-8'), delimiter='\t'))
EXIST_TYPES = {r['type'] for r in NAMES}
EXIST_NAMES = {}
for r in NAMES:
    EXIST_NAMES.setdefault((r['name'] or '').strip().lower(), []).append(r['type'])
BONUS_TECH = {r['type']: r['tech'] for r in NAMES if r['kind'] == 'bonus'}

root = etree.parse(os.path.join(MA, 'Modules', 'Horizons', 'Horizons_MA_CIV4UnitInfos.xml')).getroot()
units = {txt(e, 'Type'): e for e in root.iter() if ln(e) == 'UnitInfo'}
mroot = etree.parse(os.path.join(MA, 'Modules', 'Horizons', 'zDepend_Horizons_MA_CIV4UnitInfos.xml')).getroot()
merges = {txt(e, 'Type'): e for e in mroot.iter() if ln(e) == 'UnitInfo'}
aroot = etree.parse(os.path.join(MA, 'Modules', 'Horizons', 'Horizons_MA_CIV4ArtDefines_Unit.xml')).getroot()
arts = {txt(e, 'Type'): e for e in aroot.iter() if ln(e) == 'UnitArtInfo'}
troot = etree.parse(os.path.join(MA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MA_CIV4GameText.xml')).getroot()
texts = {}
for e in troot.iter():
    if ln(e) == 'TEXT':
        texts[txt(e, 'Tag')] = txt(e, 'English')

LIVE = G.UNITS_LIVE
HUMAN_ONLY = {'UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_GENERAL', 'UNITAI_PROPHET', 'UNITAI_ARTIST', 'UNITAI_SCIENTIST',
              'UNITAI_SPY', 'UNITAI_GREAT_HUNTER', 'UNITAI_GREAT_ADMIRAL', 'UNITAI_ATTACK_CITY_LEMMING'}


def live_num(t, tag, default=0):
    v = txt(LIVE[t], tag)
    return int(v) if v not in (None, '') else default


# 1
if len(G.UNITS) != 14 or len(units) != 14:
    err('expected 14 units, table %d, file %d' % (len(G.UNITS), len(units)))
for row in G.UNITS:
    t = row['type']
    if not t.startswith('UNIT_HZ_'):
        err('%s: Type prefix' % t)
    if t in EXIST_TYPES or t in LIVE:
        err('%s: Type exists already' % t)
    u = units.get(t)
    if u is None:
        err('%s: not in the unit file' % t)
        continue
    # 2
    tech = txt(u, 'PrereqTech')
    if tech != row['tech'] or tech not in TECH or TECH[tech]['enabled'] != 'yes':
        err('%s: technology %s not live / not the table value' % (t, tech))
        continue
    if TECH[tech]['era'] not in G.ERAS_OK or TECH[tech]['era'] != row['era'] or col(tech) > 42:
        err('%s: era %s / column %d outside the batch' % (t, TECH[tech]['era'], col(tech)))
    x = col(tech)
    # 3
    cats = [c.text for c in kids(u, 'MapCategoryTypes')]
    if cats != ['MAPCATEGORY_EARTH']:
        err('%s: MapCategoryTypes %s' % (t, cats))
    # 4 / 5
    ups = [c.text for c in kids(u, 'UnitUpgrades')]
    staged = row.get('upgrade_staged', [])
    if ups != [row['upgrade']] + [s for s, b in staged]:
        err('%s: upgrades %s, table %s + %s' % (t, ups, row['upgrade'], staged))
    for st, batch in staged:   # targets of other round-8 batches: read their staged unit file, column must be later
        found = None
        for f in glob.glob(os.path.join(S, 'staging', batch, 'Modules', '**', '*CIV4UnitInfos.xml'), recursive=True):
            for e in etree.parse(f).getroot().iter():
                if ln(e) == 'UnitInfo' and txt(e, 'Type') == st:
                    found = e
        if found is None:
            err('%s: staged upgrade target %s not found in staging\\%s' % (t, st, batch))
            continue
        stech = txt(found, 'PrereqTech')
        sx = col(stech) if stech in TECH else None
        if sx is None:
            notes.append('%s: staged target %s on %s (not in tech_tree_r8.tsv; new technology of the plan?)' % (t, st, stech))
        elif sx <= x:
            err('%s: staged upgrade target %s at x%d not after x%d' % (t, st, sx, x))
        else:
            notes.append('%-26s   -> staged %s (%s) %s x%d' % ('', st, batch, stech, sx))
    tgt = row['upgrade']
    if tgt not in LIVE:
        err('%s: upgrade target %s not live' % (t, tgt))
    else:
        tx = col(txt(LIVE[tgt], 'PrereqTech'))
        if tx <= x:
            err('%s: upgrade target %s at x%d not after x%d' % (t, tgt, tx, x))
        if not (row['cost'] <= live_num(tgt, 'iCost')):
            err('%s: cost %d above upgrade target %s %d' % (t, row['cost'], tgt, live_num(tgt, 'iCost')))
        if not (row['combat'] <= live_num(tgt, 'iCombat')):
            err('%s: strength %d above upgrade target %s %d' % (t, row['combat'], tgt, live_num(tgt, 'iCombat')))
        obs = txt(u, 'ObsoleteTech')
        if obs and col(obs) < tx:
            err('%s: obsolete at %s x%d before its upgrade target x%d' % (t, obs, col(obs), tx))
        notes.append('%-26s x%-3d %-24s cost %4d str %2d  ->  %-26s x%-3d cost %4d str %2d' % (
            t, x, tech, row['cost'], row['combat'], tgt, tx, live_num(tgt, 'iCost'), live_num(tgt, 'iCombat')))
    for src in row['merge_from']:
        if src not in LIVE:
            err('%s: merge source %s not live' % (t, src))
            continue
        sx = col(txt(LIVE[src], 'PrereqTech'))
        if sx >= x:
            err('%s: merge source %s at x%d not before x%d' % (t, src, sx, x))
        if live_num(src, 'iCost') > row['cost'] or live_num(src, 'iCombat') > row['combat']:
            err('%s: weaker or cheaper than its predecessor %s' % (t, src))
        notes.append('%-26s   from %-24s x%-3d cost %4d str %2d' % ('', src, sx, live_num(src, 'iCost'), live_num(src, 'iCombat')))
    if int(txt(u, 'iCost')) != row['cost'] or int(txt(u, 'iCombat') or 0) != row['combat']:
        err('%s: file cost/strength differ from the table' % t)
    # 6
    ais = [txt(c, 'UnitAIType') for c in kids(u, 'UnitAIs')]
    if not [a for a in ais if a not in HUMAN_ONLY]:
        err('%s: only human-only UnitAIs %s' % (t, ais))
    # 7
    nm = row['name'].strip().lower()
    if nm in EXIST_NAMES:
        err('%s: display name "%s" exists: %s' % (t, row['name'], EXIST_NAMES[nm][:3]))
    # 8
    for key, mn, mx in (('TXT_KEY_%s' % t, 1, 4), ('TXT_KEY_%s_PEDIA' % t, 80, 160), ('TXT_KEY_%s_HELP' % t, 8, 60)):
        v = texts.get(key)
        if v is None:
            err('%s: missing text %s' % (t, key))
            continue
        if re.search(r'[^\x20-\x7e]|[%<>&]|--', v):
            err('%s: forbidden character in %s' % (t, key))
        n = len(v.split())
        if not (mn <= n <= mx):
            err('%s: %s has %d words' % (t, key, n))
    for tag, want in (('Description', 'TXT_KEY_%s' % t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Help', 'TXT_KEY_%s_HELP' % t)):
        if txt(u, tag) != want:
            err('%s: %s = %s' % (t, tag, txt(u, tag)))
    # 9
    groups = [g for g in kids(u, 'UnitMeshGroups') if ln(g) == 'UnitMeshGroup']
    a = txt(groups[0], 'EarlyArtDefineTag') if groups else None
    if a != 'ART_DEF_' + t or a not in arts:
        err('%s: art define %s' % (t, a))
    elif txt(arts[a], 'Button') != G.button(t):
        err('%s: button %s' % (t, txt(arts[a], 'Button')))
    # 11
    for btag in [txt(u, 'BonusType')] + [c.text for c in kids(u, 'PrereqBonuses')]:
        if not btag:
            continue
        bt = BONUS_TECH.get(btag)
        if bt and bt in TECH and col(bt) > x:
            err('%s: bonus %s appears at %s x%d after the unit' % (t, btag, bt, col(bt)))

# 7b other staged batches (display names of units, buildings ... any TXT_KEY without _PEDIA/_HELP/_STRATEGY/_QUOTE)
mine = {r['name'].strip().lower(): r['type'] for r in G.UNITS}
for f in glob.glob(os.path.join(S, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'MA' + os.sep in f:
        continue
    try:
        r2 = etree.parse(f).getroot()
    except Exception as ex:
        notes.append('could not read %s: %s' % (f, ex))
        continue
    for e in r2.iter():
        if ln(e) == 'TEXT':
            tag, en = txt(e, 'Tag') or '', (txt(e, 'English') or '').strip().lower()
            if re.search(r'_(PEDIA|HELP|STRATEGY|QUOTE)$', tag):
                continue
            if en in mine:
                err('%s: display name also used by %s in %s' % (mine[en], tag, os.path.relpath(f, S)))

# 10
LOST = G.LOST_ON_MERGE
want_merges = {}
for row in G.UNITS:
    for src in row['merge_from']:
        want_merges.setdefault(src, set()).add(row['type'])
if set(merges) != set(want_merges):
    err('merge entries %s, table %s' % (sorted(merges), sorted(want_merges)))
for src, m in merges.items():
    if src not in LIVE:
        err('merge %s: not a live unit' % src)
        continue
    if txt(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('merge %s: FormationType not restated' % src)
    if set(c.text for c in kids(m, 'UnitUpgrades')) != want_merges.get(src, set()):
        err('merge %s: upgrade list' % src)
    allowed = {'Type', 'UnitUpgrades', 'FormationType'} | set(LOST)
    extra = [ln(c) for c in m if ln(c) and ln(c) not in allowed]
    if extra:
        err('merge %s: extra tags %s' % (src, extra))
    for tag in LOST:
        has = any(G.child(e, tag) is not None for e in G.full_entry_with_merges(src))
        if has and G.child(m, tag) is None:
            err('merge %s: live unit has %s, not restated' % (src, tag))

# 12
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(MA, 'art_MA.tsv'), encoding='ascii')]
if rows[0] != ['id', 'kind', 'subject', 'brief']:
    err('art_MA.tsv header %s' % rows[0])
ids = {r[0] for r in rows[1:] if r and r[0]}
for row in G.UNITS:
    want = 'hz_' + row['type'][len('UNIT_HZ_'):].lower()
    if want not in ids:
        err('art_MA.tsv: no icon row %s' % want)
    if not G.button(row['type']).endswith(want + '.dds'):
        err('%s: button name and art id differ' % row['type'])
for r in rows[1:]:
    if r and r[0] and (len(r) != 4 or r[1] != 'icon' or len(r[3].split()) < 20):
        err('art_MA.tsv: bad row %s' % r[:2])

if '-v' in sys.argv:
    print('\n'.join(notes))
for e in errs:
    print('ERROR', e)
print('verify_ma: %d units, %d merge entries, %d art defines, %d text keys -> %d errors' % (
    len(units), len(merges), len(arts), len(texts), len(errs)))
sys.exit(1 if errs else 0)
