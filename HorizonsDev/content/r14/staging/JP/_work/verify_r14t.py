# -*- coding: ascii -*-
"""Own checker of a round-14 thread batch (r14-th3; read-only).   python verify_r14t.py <CODE>
Checks what validate_r14.py does not: every plan row of the thread present (techs, buildings, wonders, capstone) or
its absence listed in ABSENT of the generator; every tech home live or planned, column 40+, not bGlobal, not disabled
(building PrereqTech and TechCommerceChanges techs); word windows (techs 120-200, buildings 90-160, space 60-110),
quotes <= 220 characters, Strategy 1-2 sentences without digits; names without ':'; chain targets inside the batch
at a later or equal column; capstone prerequisites never obsolete; every source line present in notes_<B>.md.
Last line: VERIFY_<B>: ERRORS n  WARNINGS m"""
import io, os, re, sys

sys.dont_write_bytecode = True
code = sys.argv[1].upper()
WORK = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), code, '_work')
sys.path.insert(0, WORK)
G = __import__('gen_' + code.lower())
X = G.X
import hz_r14  # noqa: E402

ERR, WARN = [], []
R = X.C.refs()
plan_t = dict((r['type'], r) for r in hz_r14.read_tsv(os.path.join(X.R14, 'plan', 'techs_r14.tsv')))
plan_b = [r for r in hz_r14.read_tsv(os.path.join(X.R14, 'plan', 'thread_buildings_r14.tsv')) if r['thread'] == code]
absent = getattr(G, 'ABSENT', {})


def col_of(t):
    if t in plan_t:
        return int(plan_t[t]['x_new']), True, False
    r = R['techs'].get(t)
    if r is None:
        return None, False, False
    return r.get('gx'), r.get('enabled', True), bool(r.get('global'))


GLOBAL = set()                     # bGlobal technologies of the installed game (read-only scan of every TechInfos file)
for base, ds, fs in os.walk(os.path.join(X.HZ, '..', 'Assets')):
    for f in fs:
        if f.endswith('TechInfos.xml'):
            s = re.sub(r'<!--.*?-->', '', io.open(os.path.join(base, f), encoding='utf-8', errors='replace').read(), flags=re.S)
            for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', s, re.S):
                if re.search(r'<bGlobal>1</bGlobal>', m.group(1)):
                    GLOBAL.add(re.search(r'<Type>(\w+)</Type>', m.group(1)).group(1))

# plan rows present
keys = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
for r in plan_b:
    if r['type'] not in keys and r['type'] not in absent:
        ERR.append('plan row missing: %s %s' % (r['type'], r['name']))
for r in G.PLAN:
    if r['type'] not in G.TECHS:
        ERR.append('tech text missing: %s' % r['type'])
# homes
for t, e in keys.items():
    techs = [e['tech']]
    for tag, v in e['eff']:
        if tag == 'TechCommerceChanges':
            techs += [x[1][0][1] for x in v[1]]
    for x in techs:
        c, en, gl = col_of(x)
        if c is None:
            ERR.append('%s: unknown tech %s' % (t, x))
        elif c < 40 or not en or x in GLOBAL:
            ERR.append('%s: tech %s column %s enabled %s global %s' % (t, x, c, en, x in GLOBAL))
    if ':' in e['name']:
        ERR.append('%s: colon in name' % t)
    if e.get('into'):
        succ, ot = e['into']
        if succ not in keys:
            ERR.append('%s: successor %s not in batch' % (t, succ))
        elif keys[succ]['tech'] != ot:
            WARN.append('%s: obsolete tech %s is not the successor\'s tech %s' % (t, ot, keys[succ]['tech']))
    if e['kind'] == 'NW' and e.get('capstone'):
        for tag, v in e['gates']:
            if tag == 'PrereqAmountBuildings':
                for pb in v[1]:
                    b = pb[1][0][1]
                    if b in keys and keys[b].get('into'):
                        ERR.append('%s: prerequisite %s obsoletes' % (t, b))
                    if b in keys and col_of(keys[b]['tech'])[0] > col_of(e['tech'])[0]:
                        ERR.append('%s: prerequisite %s comes later' % (t, b))


def words(s):
    return len(s.split())


def sentences(s):
    return len([x for x in re.split(r'(?<=[.!?])\s+', s.strip()) if x])


for t, (adv, fl, effx, qs, pedia, quote, strat, icon) in G.TECHS.items():
    n = words(pedia)
    if not 120 <= n <= 200:
        WARN.append('%s pedia %d words' % (t, n))
    if len(quote) > 220:
        ERR.append('%s quote %d chars' % (t, len(quote)))
    if re.search(r'\d', strat) or sentences(strat) > 2:
        WARN.append('%s strategy digits / sentences' % t)
    if not qs:
        ERR.append('%s no quote source' % t)
for t, e in keys.items():
    n = words(e['pedia'])
    lo, hi = (60, 110) if e['cats'] != X.EARTH and e['kind'] == 'REG' else (90, 160)
    if not lo <= n <= hi:
        WARN.append('%s pedia %d words (%d-%d)' % (t, n, lo, hi))
    if re.search(r'\d', e['strategy']) or sentences(e['strategy']) > 2:
        WARN.append('%s strategy digits / sentences' % t)
# notes
notes = os.path.join(os.path.dirname(WORK), 'notes_%s.md' % code)
if not os.path.isfile(notes):
    ERR.append('notes_%s.md missing' % code)
else:
    txt = io.open(notes, encoding='utf-8').read()
    for t in list(keys) + list(G.TECHS):
        if t not in txt:
            ERR.append('notes: no line for %s' % t)
for m in ERR:
    print('ERROR ', m)
for m in WARN:
    print('WARN  ', m)
print('info: %d bGlobal techs known; pedia words: %s' % (len(GLOBAL), ' '.join(str(words(e['pedia'])) for e in G.SPEC) + ' | techs ' + ' '.join(str(words(v[4])) for v in G.TECHS.values())))
print('VERIFY_%s: ERRORS %d  WARNINGS %d' % (code, len(ERR), len(WARN)))
