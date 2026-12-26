# -*- coding: utf-8 -*-
"""Checker for the rules of batch MB (round 8, units of the Medieval and Renaissance eras).  Read-only.
    python verify_mb.py          -> prints FAIL / WARN lines and a last line 'verify_mb: N errors, M warnings'
Also writes _work/diff_mb.txt: every leaf that differs from the clone source (the UA convention)."""
import os, re, sys, glob, json
from lxml import etree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_mb as G

HERE = os.path.dirname(os.path.abspath(__file__))
MB = G.MB
HZ = G.S
ERR, WARN = [], []


def fail(m): ERR.append(m)
def warn(m): WARN.append(m)


def parse(rel):
    return etree.parse(os.path.join(MB, *rel.split('/')), etree.XMLParser(remove_comments=True)).getroot()


def kids(el, tag):
    return [c for c in el.iter() if G.ln(c) == tag]


def txt(el, tag):
    c = G.child(el, tag)
    return c.text.strip() if c is not None and c.text else None


units = [e for e in parse('Modules/Horizons/Horizons_MB_CIV4UnitInfos.xml').iter() if G.ln(e) == 'UnitInfo']
merges = [e for e in parse('Modules/Horizons/zDepend_Horizons_MB_CIV4UnitInfos.xml').iter() if G.ln(e) == 'UnitInfo']
arts = {txt(e, 'Type'): e for e in parse('Modules/Horizons/Horizons_MB_CIV4ArtDefines_Unit.xml').iter() if G.ln(e) == 'UnitArtInfo'}
gt = parse('XML/GameText/Modules/Horizons/Horizons_MB_CIV4GameText.xml')
TEXT = {}
for e in gt:
    if G.ln(e) == 'TEXT':
        TEXT[txt(e, 'Tag')] = txt(e, 'English')

# technology tree (live, enabled) with columns and eras
TECH = {}
for l in open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    f = l.split('\t')
    TECH[f[0]] = (f[2], int(f[3]), f[8] == 'yes')

# live builds
bsrc = re.sub(r'<!--.*?-->', '', open(os.path.join(G.MOD, 'Assets', 'XML', 'Units', 'CIV4BuildInfos.xml'), encoding='utf-8', errors='replace').read(), flags=re.S)
BUILDS = set(re.findall(r'<Type>(BUILD_\w+)</Type>', bsrc))

ROW = {r['t']: r for r in G.UNITS}
# Types of other staged batches that MB units may upgrade into (link pass): Type -> (PrereqTech, iCost)
STAGED = {}
for f in glob.glob(os.path.join(HZ, 'staging', '[A-Z][A-Z]', 'Modules', 'Horizons', 'Horizons_*_CIV4UnitInfos.xml')):
    if os.sep + 'MB' + os.sep in f:
        continue
    for e in etree.parse(f, etree.XMLParser(remove_comments=True)).getroot().iter():
        if G.ln(e) == 'UnitInfo' and txt(e, 'Type'):
            STAGED[txt(e, 'Type')] = (txt(e, 'PrereqTech'), int(txt(e, 'iCost') or 0))
HUMAN_ONLY = {'UNIT_HZ_GRAIN_BARGE', 'UNIT_HZ_MULE_TRAIN', 'UNIT_HZ_CONESTOGA_WAGON'}   # caravans: UNITAI_MERCHANT only, by design
CIVIL_AI = {'UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_GENERAL', 'UNITAI_PROPHET', 'UNITAI_SPY', 'UNITAI_ARTIST', 'UNITAI_SCIENTIST'}

# ------------------------------------------------------------------------------------------- units
if len(units) != 14:
    fail('expected 14 units, found %d' % len(units))
types = [txt(u, 'Type') for u in units]
if len(set(types)) != len(types):
    fail('duplicate Types')
for u in units:
    t = txt(u, 'Type')
    if not t.startswith('UNIT_HZ_'):
        fail('%s: Type prefix' % t)
    r = ROW.get(t)
    if r is None:
        fail('%s: not in the generator table' % t); continue
    cats = [c.text for c in kids(u, 'MapCategoryType')]
    if cats != ['MAPCATEGORY_EARTH']:
        fail('%s: MapCategoryTypes %s (must be exactly EARTH)' % (t, cats))
    if G.child(u, 'Domain') is None or G.child(u, 'FormationType') is None:
        fail('%s: Domain / FormationType missing' % t)
    tech = txt(u, 'PrereqTech')
    if tech not in TECH or not TECH[tech][2]:
        fail('%s: PrereqTech %s not a live enabled technology' % (t, tech))
    else:
        era, col, _ = TECH[tech]
        if era not in ('Medieval', 'Renaissance') or era != r['era']:
            fail('%s: tech %s is %s x%d, table says %s' % (t, tech, era, col, r['era']))
    for tt in kids(u, 'TechTypes'):
        for p in tt:
            if p.text and (p.text not in TECH or not TECH[p.text][2]):
                fail('%s: TechTypes %s not live' % (t, p.text))
    obs = txt(u, 'ObsoleteTech')
    if obs and (obs not in TECH or not TECH[obs][2]):
        fail('%s: ObsoleteTech %s not live' % (t, obs))
    if obs and tech in TECH and TECH[obs][1] <= TECH[tech][1]:
        fail('%s: obsolete %s not later than its tech' % (t, obs))
    # texts
    for tag, suffix in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Help', '_HELP')):
        key = txt(u, tag)
        if key != 'TXT_KEY_%s%s' % (t, suffix):
            fail('%s: %s key %s' % (t, tag, key))
        elif key not in TEXT or not TEXT[key]:
            fail('%s: text %s missing' % (t, key))
        else:
            s = TEXT[key]
            if re.search(r'[^\x20-\x7e]|[%<>&]', s):
                fail('%s: forbidden character in %s' % (t, key))
            if suffix == '_PEDIA' and not (90 <= len(s.split()) <= 170):
                warn('%s: pedia %d words' % (t, len(s.split())))
            if re.search(r'--|—', s):
                fail('%s: long dash in %s' % (t, key))
    # art: mesh group 0 early art = own define with own button
    groups = kids(u, 'UnitMeshGroup')
    a0 = txt(groups[0], 'EarlyArtDefineTag') if groups else None
    want = 'ART_DEF_UNIT_HZ_' + t[len('UNIT_HZ_'):]
    if a0 != want or want not in arts:
        fail('%s: group 0 art %s (want %s, defined %s)' % (t, a0, want, want in arts))
    else:
        btn = txt(arts[want], 'Button')
        if btn != 'Art/Interface/Buttons/Horizons/%s.dds' % t[len('UNIT_'):].lower():
            fail('%s: button %s' % (t, btn))
        if not txt(arts[want], 'NIF'):
            fail('%s: art define has no NIF' % t)
    for g in groups[1:]:
        x = txt(g, 'EarlyArtDefineTag')
        if x not in G.ARTS and x not in arts:
            fail('%s: extra mesh art %s unknown' % (t, x))
    # upgrades
    for ut in kids(u, 'UnitType'):
        if ut.getparent() is not None and G.ln(ut.getparent()) == 'UnitUpgrades':
            if ut.text not in G.LIVE and ut.text not in types and ut.text not in STAGED:
                fail('%s: upgrade target %s unknown' % (t, ut.text))
            elif ut.text in STAGED:
                ttech, tc = STAGED[ut.text]
                if ttech not in TECH or tech not in TECH or TECH[ttech][1] <= TECH[tech][1]:
                    fail('%s: staged upgrade target %s (%s) not at a later live column' % (t, ut.text, ttech))
                if tc <= int(txt(u, 'iCost')):
                    fail('%s: staged upgrade target %s not dearer (%d)' % (t, ut.text, tc))
            elif ut.text in G.LIVE:
                ttech = txt(G.LIVE[ut.text], 'PrereqTech')
                if obs and obs != ttech:
                    warn('%s: obsolete %s differs from upgrade target tech %s' % (t, obs, ttech))
                tc = int(txt(G.LIVE[ut.text], 'iCost'))
                if tc <= int(txt(u, 'iCost')):
                    fail('%s: upgrade target %s not dearer (%d)' % (t, ut.text, tc))
    if not kids(u, 'UnitUpgrades'):
        warn('%s: no upgrade (END of its line) - stated in notes' % t)
    # AI
    ais = {c.text for c in kids(u, 'UnitAIType') if c.getparent() is not None and G.ln(c.getparent().getparent()) == 'UnitAIs'}
    if not ais:
        fail('%s: no UnitAIs' % t)
    elif ais <= CIVIL_AI and t not in HUMAN_ONLY:
        fail('%s: only civilian UnitAIs %s but not declared human-only' % (t, sorted(ais)))
    elif not ais <= CIVIL_AI and t in HUMAN_ONLY:
        warn('%s: declared human-only but has %s' % (t, sorted(ais)))
    dai = txt(u, 'DefaultUnitAI')
    if dai not in ais:
        warn('%s: DefaultUnitAI %s not in UnitAIs' % (t, dai))
    # builds
    for b in kids(u, 'BuildType'):
        if b.getparent() is not None and G.ln(b.getparent()) == 'Builds' and b.text not in BUILDS:
            fail('%s: build %s unknown' % (t, b.text))
    # cost against the clone source (more advanced unit, higher cost)
    sc = int(txt(G.LIVE[r['src']], 'iCost'))
    for src in r['from_']:
        fc = int(txt(G.LIVE[src], 'iCost'))
        if fc >= int(txt(u, 'iCost')):
            fail('%s: upgrades from %s which costs more (%d)' % (t, src, fc))

# ------------------------------------------------------------------------------------------- merge entries
seen = set()
for m in merges:
    t = txt(m, 'Type')
    if t in seen:
        fail('merge %s twice' % t)
    seen.add(t)
    if t not in G.LIVE:
        fail('merge target %s is not a live unit' % t); continue
    tags = [G.ln(c) for c in m]
    allowed = {'Type', 'UnitUpgrades', 'FormationType'} | set(G.LOST_ON_MERGE)
    if set(tags) - allowed:
        fail('merge %s carries extra tags %s' % (t, set(tags) - allowed))
    if txt(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        fail('merge %s: FormationType must be restated as FORMATION_TYPE_DEFAULT' % t)
    for lost in G.LOST_ON_MERGE:
        if G.child(G.LIVE[t], lost) is not None and G.child(m, lost) is None:
            fail('merge %s: live entry has %s, not restated' % (t, lost))
    for ut in kids(m, 'UnitType'):
        if ut.text not in types and ut.text not in G.LIVE and ut.text != 'UNIT_HZ_LONGSHIP':
            fail('merge %s: target %s unknown' % (t, ut.text))
        live_up = [c.text for c in kids(G.LIVE[t], 'UnitType') if G.ln(c.getparent()) == 'UnitUpgrades']
        if ut.text in live_up:
            warn('merge %s: %s already an upgrade' % (t, ut.text))
if not os.path.exists(os.path.join(G.MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_UA_CIV4UnitInfos.xml')) or \
        '<Type>UNIT_HZ_LONGSHIP</Type>' not in open(os.path.join(G.MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_UA_CIV4UnitInfos.xml'), encoding='utf-8').read():
    fail('UNIT_HZ_LONGSHIP not found in the installed UA file')
want_merges = {s for r in G.UNITS for s in r['from_']} | {s for s, _, _ in G.EXTRA_MERGES}
if seen != want_merges:
    fail('merge set %s != table %s' % (sorted(seen), sorted(want_merges)))

# ------------------------------------------------------------------------------------------- names
rows = [l.split('\t') for l in open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]]
existing = {r[2].lower() for r in rows if len(r) > 2}
existing_types = {r[1] for r in rows if len(r) > 1}
other = {}
for f in glob.glob(os.path.join(HZ, 'staging', '[A-Z][A-Z]', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'MB' + os.sep in f:
        continue
    s = open(f, encoding='utf-8', errors='replace').read()
    for mm in re.finditer(r'<Tag>(\w+)</Tag>\s*<English>([^<]*)</English>', s):
        if not mm.group(1).endswith(('_PEDIA', '_HELP', '_STRATEGY', '_QUOTE')):
            other[mm.group(2).strip().lower()] = mm.group(1)
for r in G.UNITS:
    if r['name'].lower() in existing:
        fail('%s: display name %s exists in the game' % (r['t'], r['name']))
    if r['name'].lower() in other:
        fail('%s: display name %s used by staged %s' % (r['t'], r['name'], other[r['name'].lower()]))
    for ty in (r['t'], 'ART_DEF_UNIT_HZ_' + r['t'][8:]):
        if ty in existing_types or ty in G.LIVE or ty in G.ARTS:
            fail('%s: Type %s exists' % (r['t'], ty))

# ------------------------------------------------------------------------------------------- art requests
art_rows = [l.split('\t') for l in open(os.path.join(MB, 'art_MB.tsv'), encoding='ascii').read().splitlines()]
if art_rows[0] != ['id', 'kind', 'subject', 'brief']:
    fail('art_MB.tsv header %s' % art_rows[0])
ids = {a[0] for a in art_rows[1:] if a[1] == 'icon'}
for t in types:
    if t[len('UNIT_'):].lower() not in ids:
        fail('%s: no icon row in art_MB.tsv' % t)
for a in art_rows[1:]:
    if len(a[3].split('.')) < 3:
        warn('art row %s: brief shorter than two sentences' % a[0])

# ------------------------------------------------------------------------------------------- diff report
def leaves(el, path=''):
    out = {}
    ks = [c for c in el if G.ln(c)]
    if not ks:
        out[path] = (el.text or '').strip()
        return out
    cnt = {}
    for c in ks:
        n = G.ln(c)
        cnt[n] = cnt.get(n, 0) + 1
        out.update(leaves(c, '%s/%s[%d]' % (path, n, cnt[n])))
    return out


lines = []
for u in units:
    t = txt(u, 'Type')
    src = ROW[t]['src']
    a, b = leaves(G.strip_ns(__import__('copy').deepcopy(G.LIVE[src]))), leaves(u)
    lines.append('== %s  (clone of %s)' % (t, src))
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k) and not k.startswith(('/Type', '/Description', '/Civilopedia', '/Help')):
            lines.append('   %-70s %s -> %s' % (k, a.get(k, '-'), b.get(k, '-')))
open(os.path.join(HERE, 'diff_mb.txt'), 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

for m in ERR:
    print('FAIL', m)
for m in WARN:
    print('WARN', m)
print('verify_mb: %d errors, %d warnings (%d units, %d merge entries, %d art defines, %d text keys)' % (
    len(ERR), len(WARN), len(units), len(merges), len(arts), len(TEXT)))
