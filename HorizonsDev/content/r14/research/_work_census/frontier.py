"""Save frontier for round 13, offline: techs of team 0 from a save copy + live tech XML.  Read only.

    python -I frontier.py <save.json from read_save.py> <class-map dump json> <out dir>
"""
import json
import os
import struct
import sys
from collections import defaultdict

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\survey")
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2c_model as cm  # noqa: E402
import c2csave  # noqa: E402

SAVE = sys.argv[1]
SJSON = sys.argv[2]
OUT = sys.argv[3]
R11DUMP = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r11\research\frontier_dump.txt"
R11JSON = os.path.join(os.path.dirname(SJSON), 'save_r11.json')


def class_map(path, want):
    data = open(path, 'rb').read()
    head = data[:c2csave._body_start(data)]
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return []
        ct, cnt = struct.unpack_from('<ii', head, at + 4)
        if ct == want and 0 < cnt < 20000:
            out = []
            p = at + 12
            for _ in range(cnt):
                n = struct.unpack_from('<i', head, p)[0]
                out.append(head[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            return out
        pos = at + 4


# ---- live techs
leaves, _ = cm.module_leaf_dirs('listed')
files = [os.path.join(cm.XML, "Technologies", "CIV4TechInfos.xml")]
files += cm.files_matching(os.path.join(cm.XML, "Technologies"), "_CIV4TechInfos.xml", recursive=False)
for d in leaves:
    files += cm.files_matching(d, "_CIV4TechInfos.xml")
techs, _ = cm.load_infos(files, 'TechInfo')
text, _, _, _, _ = cm.load_gametext()


def tinfo(t):
    e = techs[t]
    return {
        'type': t, 'col': int(e.get('iGridX', '0') or 0), 'row': int(e.get('iGridY', '0') or 0), 'era': e.get('Era', ''),
        'disabled': e.get('bDisable', '0') == '1', 'cost': int(e.get('iCost', '0') or 0),
        'or': [x for x in e.list('OrPreReqs') if x], 'and': [x for x in e.list('AndPreReqs') if x],
        'name': cm.english(type('M', (), {'text': text})(), e.get('Description')) or t,
        'hz': 'Horizons' in (e.defined_in or ''),
    }


T = dict((t, tinfo(t)) for t in techs)
enabled = dict((t, v) for t, v in T.items() if not v['disabled'] and t != 'TECH_DUMMY')

# ---- save
S = json.load(open(SJSON))
cmap = class_map(SAVE, 10)
team0 = S['teams'][0]
has = set(cmap[i] for i, v in enumerate(team0['m_pabHasTech']['v']) if v)
prog = dict((cmap[i], v) for i, v in enumerate(team0['m_paiResearchProgress']['v']) if v)
pl0 = S['players'][0]
researching = [cmap[i] for i, v in enumerate(pl0['m_pabResearchingTech']['v']) if v] if 'm_pabResearchingTech' in pl0 else []
disc = S['game'].get('CvGame::m_paiTechGameTurnDiscovered')
disc_turn = dict((cmap[i], v) for i, v in enumerate(disc['v'])) if disc else {}
turn = S['game']['CvGame::m_iElapsedGameTurns']
missing_in_xml = sorted(t for t in cmap if t not in T)

# ---- research cost multiplier per era from round 11's in-game dump (cost / iCost)
mult = defaultdict(list)
r11cost = {}
for line in open(R11DUMP, encoding='latin-1'):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'tech' and len(f) > 6 and f[5].isdigit() and f[6].isdigit() and int(f[5]) > 0:
        mult[f[4]].append(int(f[6]) / float(f[5]))
        r11cost[f[1]] = int(f[6])
era_mult = dict((k, sorted(v)[len(v) // 2]) for k, v in mult.items())


def rcost(t):
    return T[t]['cost'] * era_mult.get(T[t]['era'], 0)


# ---- r11 save techs (same game, turn 1500)
r11has = set()
if os.path.isfile(R11JSON):
    R = json.load(open(R11JSON))
    r11dumpnames = None
    # the r11 save has 1260 techs; its own class map
    cm11 = class_map(os.path.join(os.path.dirname(SAVE), 'r11_turn1500.CivBeyondSwordSave'), 10)
    r11has = set(cm11[i] for i, v in enumerate(R['teams'][0]['m_pabHasTech']['v']) if v)
    r11prog = dict((cm11[i], v) for i, v in enumerate(R['teams'][0]['m_paiResearchProgress']['v']) if v)
else:
    r11prog = {}

# ---- columns
bycol = defaultdict(list)
for t, v in enabled.items():
    bycol[v['col']].append(t)
maxcol = max(bycol)
known = [t for t in has if t in T]
hi_known = max(T[t]['col'] for t in known)
full = 0
for c in range(0, maxcol + 1):
    if all(t in has for t in bycol.get(c, [])):
        full = c
    else:
        break
lowest_missing = min(T[t]['col'] for t in enabled if t not in has)


def can_research(t):
    v = T[t]
    if t in has or v['disabled']:
        return False
    if any(p not in has for p in v['and']):
        return False
    if v['or'] and not any(p in has for p in v['or']):
        return False
    return True


one_step = sorted((t for t in enabled if can_research(t)), key=lambda t: (T[t]['col'], T[t]['row']))


# ---- two steps: reachable if the one-step techs were known
def reach(known_set, steps):
    ks = set(known_set)
    layers = []
    for _ in range(steps):
        new = [t for t in enabled if t not in ks and all(p in ks for p in T[t]['and']) and (not T[t]['or'] or any(p in ks for p in T[t]['or']))]
        layers.append(new)
        ks |= set(new)
    return layers, ks


# ---- pace: cumulative research cost of team 0 techs by discovery turn (game-wide first-discovery turn)
pace = []
for t in known:
    dt = disc_turn.get(t, -1)
    pace.append((dt, rcost(t), t))
pace.sort()
win = {}
for span in (50, 100, 200, 400):
    lo = turn - span
    sel = [p for p in pace if p[0] > lo]
    win[span] = (len(sel), sum(p[1] for p in sel), max([T[p[2]]['col'] for p in sel] or [0]), min([T[p[2]]['col'] for p in sel] or [0]))

# ---- projection: cheapest-first order of techs by column, how far a beaker budget reaches
def project(budget):
    ks = set(has)
    spent = 0
    got = []
    while True:
        cand = [t for t in enabled if t not in ks and all(p in ks for p in T[t]['and']) and (not T[t]['or'] or any(p in ks for p in T[t]['or']))]
        if not cand:
            break
        cand.sort(key=lambda t: (T[t]['col'], rcost(t)))
        t = cand[0]
        c = rcost(t) - prog.get(t, 0)
        if spent + c > budget:
            break
        spent += c
        ks.add(t)
        got.append(t)
    return got, spent


res = {
    'turn': turn, 'n_has': len(has), 'n_known_in_xml': len(known), 'missing_in_xml': missing_in_xml,
    'hi_known': hi_known, 'full': full, 'lowest_missing': lowest_missing, 'researching': researching,
    'progress': prog, 'era_mult': era_mult, 'pace': win, 'r11has_minus_has': sorted(r11has - has), 'has_minus_r11has': sorted(has - r11has),
    'r11prog': r11prog, 'n_enabled': len(enabled), 'maxcol': maxcol,
}
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'save_techs_r13.tsv'), 'w', encoding='ascii', errors='replace') as f:
    f.write('type\tname\tcol\trow\tera\thz\tdisabled\thas\tone_step\tprogress\tresearch_cost_est\tfirst_discovered_turn\n')
    for t in sorted(T, key=lambda t: (T[t]['col'], T[t]['row'], t)):
        v = T[t]
        f.write('%s\t%s\t%d\t%d\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n' % (t, v['name'], v['col'], v['row'], v['era'].replace('C2C_ERA_', ''), v['hz'], v['disabled'],
                t in has, t in one_step, prog.get(t, 0), rcost(t), disc_turn.get(t, -1)))
lines = []
lines.append('turn %d; team 0 has %d techs (%d found in XML); missing in XML: %s' % (turn, len(has), len(known), missing_in_xml[:5]))
lines.append('enabled techs %d, max col %d; highest known col %d; full through col %d; lowest missing col %d' % (len(enabled), maxcol, hi_known, full, lowest_missing))
lines.append('researching: %s; progress on unknown techs: %s' % (researching, dict((k, (v, round(rcost(k)))) for k, v in prog.items() if k not in has)))
lines.append('era multipliers: %s' % dict((k.replace('C2C_ERA_', ''), round(v, 1)) for k, v in sorted(era_mult.items())))
lines.append('pace (span: n techs, cost sum, max col, min col): %s' % win)
lines.append('r11 turn-1500 save has but now not: %s' % res['r11has_minus_has'])
lines.append('now has but r11 save not: %s' % res['has_minus_r11has'])
lines.append('r11 progress on techs unknown there: %s' % dict((k, v) for k, v in r11prog.items() if k not in r11has))
lines.append('')
lines.append('KNOWN (col row type era name first-discovered-turn):')
for t in sorted(known, key=lambda t: (T[t]['col'], T[t]['row'])):
    v = T[t]
    lines.append('K\t%d\t%d\t%s\t%s\t%s\t%s\t%d' % (v['col'], v['row'], t, v['era'].replace('C2C_ERA_', ''), v['name'], 'HZ' if v['hz'] else '', disc_turn.get(t, -1)))
lines.append('')
lines.append('COLUMNS (col enabled known missing):')
for c in range(max(1, full - 2), min(maxcol, hi_known + 8) + 1):
    ts = bycol.get(c, [])
    miss = [t for t in ts if t not in has]
    lines.append('C\t%d\t%d\t%d\t%s' % (c, len(ts), len(ts) - len(miss), ', '.join('%s%s' % (t, '*' if t in one_step else '') for t in sorted(miss, key=lambda t: T[t]['row']))))
lines.append('')
lines.append('ONE STEP (col type name cost):')
for t in one_step:
    lines.append('S\t%d\t%s\t%s\t%d\t%s' % (T[t]['col'], t, T[t]['name'], rcost(t), 'HZ' if T[t]['hz'] else ''))
layers, ks = reach(has, 30)
lines.append('')
lines.append('REACH layers (steps: n techs, max col):')
for i, l in enumerate(layers):
    if l:
        lines.append('L\t%d\t%d\t%d' % (i + 1, len(l), max(T[t]['col'] for t in l)))
for budget in (170000, 340000, 500000, 700000, 1000000, 1500000):
    got, spent = project(budget)
    lines.append('P\tbudget %d: %d techs, max col %d, full through col %d' % (
        budget, len(got), max([T[t]['col'] for t in got] or [0]),
        max([c for c in range(0, maxcol + 1) if all(t in has or t in got for c2 in range(0, c + 1) for t in bycol.get(c2, []))] or [0])))
memo = {}


def closure(t):
    """Set of unknown techs needed to get t (t included); OR picks the cheapest branch (greedy)."""
    if t in has:
        return frozenset()
    if t in memo:
        return memo[t]
    memo[t] = frozenset([t])  # cycle guard
    s = set([t])
    for p in T[t]['and']:
        if p in T:
            s |= closure(p)
    if T[t]['or'] and not any(p in has for p in T[t]['or']):
        best = min((closure(p) for p in T[t]['or'] if p in T), key=lambda c: sum(rcost(x) for x in c))
        s |= best
    memo[t] = frozenset(s)
    return memo[t]


bee = []
for t in enabled:
    if t in has:
        continue
    c = closure(t)
    bee.append((sum(rcost(x) for x in c), T[t]['col'], t, len(c)))
lines.append('')
for i, tm in enumerate(S['teams']):
    hs = [cmap[j] for j, v in enumerate(tm['m_pabHasTech']['v']) if v]
    if hs:
        lines.append('TEAM\t%d\t%d techs\thighest col %d' % (i, len(hs), max(T[t]['col'] for t in hs if t in T)))
lines.append('')
for budget in (170000, 340000, 500000, 700000, 1000000, 1500000):
    sel = [b for b in bee if b[0] <= budget]
    top = max(sel, key=lambda b: b[1]) if sel else None
    lines.append('B\tbeeline budget %d: furthest col %s (%s, %d techs, cost %d)' % (budget, top[1] if top else '-', top[2] if top else '-', top[3] if top else 0, top[0] if top else 0))
open(os.path.join(OUT, 'frontier.txt'), 'w', encoding='ascii', errors='replace').write('\n'.join(lines) + '\n')
json.dump(res, open(os.path.join(OUT, 'frontier.json'), 'w'), indent=1, default=str)
print('\n'.join(lines[:9]))
