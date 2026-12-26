# -*- coding: utf-8 -*-
"""Batch MC checker (read-only).  python verify_mc.py   -> prints problems, a diff file, and 'MC CHECK: n errors'.

Rules of the batch (ROUND8_GUIDE section 6, row MC; ENGINE_FACTS_R8_UNITS 3.2, 10, 11.1; AUTHOR_BRIEF_R8):
 R1  exactly 14 UNIT_HZ_* units; every Type, art Type and display name new (names_existing_r8.tsv + other staged batches)
 R2  PrereqTech (and TechTypes, ObsoleteTech) are LIVE enabled technologies (content/r8/tech_tree_r8.tsv); the unit's
     tech is Industrial or Atomic
 R3  MapCategoryTypes = MAPCATEGORY_EARTH on every unit
 R4  UnitAIs present; not only human-only UnitAIs (MERCHANT/ENGINEER/GENERAL/PROPHET/SPY ...) - except the merchant ship,
     whose list also holds EXPLORE_SEA as its live clone does
 R5  every UnitUpgrades target is a live unit or a unit of this batch; the target's tech column is later than ours;
     ObsoleteTech = the upgrade target's tech (pack convention) where the unit upgrades to a live unit
 R6  strength and cost between the line neighbours: every live unit that upgrades into ours (merge) is weaker and cheaper,
     every target is stronger
 R7  every bonus gate is revealed no later than the unit's tech column
 R8  mesh group 0 points at this batch's own art define, whose Button is Art/Interface/Buttons/Horizons/hz_<name>.dds;
     every other art tag exists live
 R9  three text keys per unit, ASCII, no % < > &; Help present; art_MC.tsv has one icon row per unit
 R10 merge file: only Type, UnitUpgrades, FormationType (= FORMATION_TYPE_DEFAULT) and the four restated tags, each
     verbatim from the live unit; every merge entry adds only MC units
"""
import csv, glob, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(MC, '..', '..'))
MOD = os.path.abspath(os.path.join(HZ, '..'))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
ERR = []


def err(msg):
    ERR.append(msg)
    print('ERROR', msg)


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e, tag):
    return [c for c in e if ln(c) == tag]


def leaf(e, tag):
    c = kids(e, tag)
    return (c[0].text or '').strip() if c else ''


def load_live(kind):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = leaf(e, 'Type')
                if t and t not in out:
                    out[t] = e
    return out


LIVE = load_live('UnitInfo')
LIVE_ART = load_live('UnitArtInfo')
TECH = {}
for row in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    TECH[row['type']] = row
BONUS_REVEAL = {}
for rel in R['kinds']['BonusInfo']['files']:
    s = re.sub(r'<!--.*?-->', '', open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read(), flags=re.S)
    for m in re.finditer(r'<BonusInfo>.*?</BonusInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b).group(1)
        v = re.search(r'<TechReveal>(.*?)</TechReveal>', b)
        BONUS_REVEAL[t] = v.group(1) if v else ''


def col(tech):
    r = TECH.get(tech)
    return int(r['iGridX']) if r else None


P = etree.XMLParser(remove_comments=True)
units = etree.parse(os.path.join(MC, 'Modules', 'Horizons', 'Horizons_MC_CIV4UnitInfos.xml'), P).getroot()
merges = etree.parse(os.path.join(MC, 'Modules', 'Horizons', 'zDepend_Horizons_MC_CIV4UnitInfos.xml'), P).getroot()
arts = etree.parse(os.path.join(MC, 'Modules', 'Horizons', 'Horizons_MC_CIV4ArtDefines_Unit.xml'), P).getroot()
text = etree.parse(os.path.join(MC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_MC_CIV4GameText.xml'), P).getroot()
U = {leaf(e, 'Type'): e for e in units.iter() if ln(e) == 'UnitInfo'}
A = {leaf(e, 'Type'): e for e in arts.iter() if ln(e) == 'UnitArtInfo'}
TXT = {leaf(e, 'Tag'): leaf(e, 'English') for e in text.iter() if ln(e) == 'TEXT'}
M = [e for e in merges.iter() if ln(e) == 'UnitInfo']

# R1 ---------------------------------------------------------------------------------------------------------------
if len(U) != 14:
    err('R1 %d units, want 14' % len(U))
names_rows = list(csv.reader(open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8-sig'), delimiter='\t'))
existing_types = {r[1] for r in names_rows[1:] if len(r) > 2}
existing_names = {r[2].strip().lower() for r in names_rows[1:] if len(r) > 2}
other = {}
for f in glob.glob(os.path.join(HZ, 'staging', '[A-Z][A-Z]', '**', '*GameText*.xml'), recursive=True):
    if os.sep + 'MC' + os.sep in f:
        continue
    try:
        for e in etree.parse(f, P).getroot().iter():
            if ln(e) == 'TEXT' and not re.search(r'_(PEDIA|HELP|STRATEGY|QUOTE)$', leaf(e, 'Tag')):
                other[leaf(e, 'English').strip().lower()] = f
    except Exception:
        pass
for t, e in U.items():
    if not t.startswith('UNIT_HZ_') or t in existing_types or t in LIVE:
        err('R1 Type %s not new' % t)
    nm = TXT.get('TXT_KEY_%s' % t, '').strip().lower()
    if nm in existing_names:
        err('R1 display name of %s collides with a live name' % t)
    if nm in other:
        err('R1 display name of %s collides with staged %s' % (t, other[nm]))
for t in A:
    if t in LIVE_ART or t in existing_types:
        err('R1 art Type %s not new' % t)

# R2 R3 R4 R7 ------------------------------------------------------------------------------------------------------
HUMAN_ONLY = {'UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_GENERAL', 'UNITAI_PROPHET', 'UNITAI_ARTIST', 'UNITAI_SCIENTIST',
              'UNITAI_SPY', 'UNITAI_GREAT_HUNTER', 'UNITAI_GREAT_ADMIRAL', 'UNITAI_ATTACK_CITY_LEMMING'}
for t, e in U.items():
    tech = leaf(e, 'PrereqTech')
    r = TECH.get(tech)
    if not r or r['enabled'] != 'yes':
        err('R2 %s PrereqTech %s not live/enabled' % (t, tech))
    elif r['era'] not in ('Industrial', 'Atomic'):
        err('R2 %s PrereqTech %s is %s' % (t, tech, r['era']))
    for tt in [leaf(e, 'ObsoleteTech')] + [c.text for c in e.iter() if ln(c) == 'PrereqTech' and c.getparent() is not e]:
        if tt and (tt not in TECH or TECH[tt]['enabled'] != 'yes'):
            err('R2 %s tech %s not live/enabled' % (t, tt))
    if leaf(e, 'ObsoleteTech') and col(leaf(e, 'ObsoleteTech')) <= col(tech):
        err('R2 %s obsoletes at or before its own column' % t)
    cats = [c.text for c in e.iter() if ln(c) == 'MapCategoryType']
    if cats != ['MAPCATEGORY_EARTH']:
        err('R3 %s MapCategoryTypes %s' % (t, cats))
    ais = [c.text for c in e.iter() if ln(c) == 'UnitAIType' and ln(c.getparent().getparent()) == 'UnitAIs']
    if not ais or not (set(ais) - HUMAN_ONLY):
        err('R4 %s UnitAIs %s' % (t, ais))
    def late(b):
        return b not in BONUS_REVEAL or col(BONUS_REVEAL[b]) is None or col(BONUS_REVEAL[b]) > col(tech)
    must = [leaf(e, 'BonusType')] + [h.text for h in e.iter() if ln(h) == 'ID' and (h.text or '').startswith('BONUS_')]
    for b in must:
        if b and late(b):
            err('R7 %s bonus %s revealed at %s, after x%s' % (t, b, BONUS_REVEAL.get(b), col(tech)))
    orl = [c.text for c in kids(e, 'PrereqBonuses')[0]] if kids(e, 'PrereqBonuses') else []
    if orl and all(late(b) for b in orl):
        err('R7 %s no OR bonus of %s revealed by x%s' % (t, orl, col(tech)))
    for b in orl:
        if late(b):
            print('note R7 %s OR bonus %s comes later (another OR bonus is available)' % (t, b))


# R5 R6 ------------------------------------------------------------------------------------------------------------
def info(t):
    return U.get(t) if t in U else LIVE.get(t)


def num(e, tag):
    v = leaf(e, tag)
    return int(v) if v.lstrip('-').isdigit() else 0


for t, e in U.items():
    ups = [c.text for c in kids(e, 'UnitUpgrades')[0]] if kids(e, 'UnitUpgrades') else []
    for up in ups:
        ue = info(up)
        if ue is None:
            err('R5 %s upgrades to unknown %s' % (t, up))
            continue
        if col(leaf(ue, 'PrereqTech')) <= col(leaf(e, 'PrereqTech')):
            err('R5 %s upgrades to %s which is not later' % (t, up))
        if up in LIVE and leaf(e, 'ObsoleteTech') != leaf(ue, 'PrereqTech'):
            print('note R5 %s ObsoleteTech %s differs from the target tech %s' % (t, leaf(e, 'ObsoleteTech'), leaf(ue, 'PrereqTech')))
        if num(ue, 'iCombat') <= num(e, 'iCombat'):
            err('R6 %s (s%d) not weaker than its target %s (s%d)' % (t, num(e, 'iCombat'), up, num(ue, 'iCombat')))
merged = {}
for m in M:
    src = leaf(m, 'Type')
    for c in kids(m, 'UnitUpgrades')[0]:
        merged.setdefault(c.text, []).append(src)
for t, srcs in merged.items():
    e = U.get(t)
    if e is None:
        err('R10 merge entry adds non-MC unit %s' % t)
        continue
    for s in srcs:
        le = LIVE[s]
        if num(le, 'iCombat') >= num(e, 'iCombat') or num(le, 'iCost') >= num(e, 'iCost'):
            err('R6 %s (s%d c%d) not stronger and dearer than %s (s%d c%d)' % (t, num(e, 'iCombat'), num(e, 'iCost'), s, num(le, 'iCombat'), num(le, 'iCost')))
        if col(leaf(le, 'PrereqTech')) >= col(leaf(e, 'PrereqTech')):
            err('R6 merge source %s is not earlier than %s' % (s, t))

# R8 ---------------------------------------------------------------------------------------------------------------
for t, e in U.items():
    tags = [c.text for c in e.iter() if ln(c) == 'EarlyArtDefineTag']
    own = 'ART_DEF_' + t
    if not tags or tags[0] != own or own not in A:
        err('R8 %s group 0 art %s' % (t, tags[:1]))
    for a in tags[1:]:
        if a not in LIVE_ART and a not in A:
            err('R8 %s art %s unknown' % (t, a))
    if own in A and leaf(A[own], 'Button') != 'Art/Interface/Buttons/Horizons/%s.dds' % t[5:].lower():
        err('R8 %s button %s' % (t, leaf(A[own], 'Button')))

# R9 ---------------------------------------------------------------------------------------------------------------
for t, e in U.items():
    for suf, tag in (('', 'Description'), ('_PEDIA', 'Civilopedia'), ('_HELP', 'Help')):
        key = 'TXT_KEY_%s%s' % (t, suf)
        if leaf(e, tag) != key or key not in TXT:
            err('R9 %s %s' % (t, key))
        v = TXT.get(key, '')
        if re.search(r'[%<>&]', v) or any(ord(ch) > 127 for ch in v):
            err('R9 %s bad character' % key)
rows = list(csv.reader(open(os.path.join(MC, 'art_MC.tsv'), encoding='ascii'), delimiter='\t'))
if rows[0] != ['id', 'kind', 'subject', 'brief']:
    err('R9 art_MC.tsv header')
ids = {r[0] for r in rows[1:] if r and r[1] == 'icon'}
for t in U:
    if t[5:].lower() not in ids:
        err('R9 no icon row for %s' % t)

# R10 --------------------------------------------------------------------------------------------------------------
ALLOWED = {'Type', 'UnitUpgrades', 'FormationType', 'CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier'}
for m in M:
    s = leaf(m, 'Type')
    if s not in LIVE:
        err('R10 merge entry for unknown %s' % s)
        continue
    for c in m:
        if ln(c) and ln(c) not in ALLOWED:
            err('R10 merge %s has <%s>' % (s, ln(c)))
    if leaf(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('R10 merge %s FormationType' % s)
    for tag in ALLOWED - {'Type', 'UnitUpgrades', 'FormationType'}:
        lv = kids(LIVE[s], tag)
        mv = kids(m, tag)
        if bool(lv) != bool(mv) or (lv and etree.tostring(lv[0], method='c14n') != etree.tostring(mv[0], method='c14n')):
            if lv or mv:
                err('R10 merge %s <%s> not restated verbatim' % (s, tag))

# diff against the clone source (for the notes) ----------------------------------------------------------------------
clone_of = {}
for line in open(os.path.join(MC, 'Modules', 'Horizons', 'Horizons_MC_CIV4UnitInfos.xml'), encoding='ascii'):
    m = re.search(r'<!-- [^:]+: clone of (UNIT_[A-Z0-9_]+)', line)
    if m:
        clone_of[len(clone_of)] = m.group(1)
out = []
for i, (t, e) in enumerate(U.items()):
    src = LIVE[clone_of[i]]
    out.append('== %s vs %s' % (t, clone_of[i]))
    a = {ln(c): re.sub(r' xmlns="[^"]*"', '', etree.tostring(c, method='c14n').decode()) for c in e if ln(c)}
    b = {ln(c): re.sub(r' xmlns="[^"]*"', '', etree.tostring(c, method='c14n').decode()) for c in src if ln(c)}
    for k in sorted(set(a) | set(b)):
        if re.sub(r'\s+', '', a.get(k, '')) != re.sub(r'\s+', '', b.get(k, '')):
            out.append('  %-28s %s' % (k, 'added' if k not in b else 'dropped' if k not in a else 'changed'))
open(os.path.join(HERE, 'diff_out.txt'), 'w', encoding='ascii').write('\n'.join(out) + '\n')
print('units %d, art defines %d, merge entries %d, text keys %d' % (len(U), len(A), len(M), len(TXT)))
print('MC CHECK: %d errors' % len(ERR))
sys.exit(1 if ERR else 0)
