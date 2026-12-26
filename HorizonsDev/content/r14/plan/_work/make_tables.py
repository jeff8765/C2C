# -*- coding: utf-8 -*-
"""make_tables.py (r14-plan) - writes the round-14 plan tables from r14_rows.py (tech rows), threads_a/b/c.py (thread
sheets) and the built weave plan wv\\r12x\\TECH_PLAN_R12.tsv (run techweave.py build / layout / check first).
Writes ONLY inside content\\r14:  plan\\techs_r14.tsv, plan\\threads_r14.tsv, plan\\thread_buildings_r14.tsv,
plan\\wonders_taken_by_threads.tsv, BATCHES_R14.tsv, plan\\_work\\sections.md (the per-thread part of CONTENT_PLAN_R14.md)
and, with the argument "plan", CONTENT_PLAN_R14.md = plan_head.md + sections.md + plan_tail.md."""
import collections
import csv
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
R14 = os.path.dirname(PLAN)
sys.path.insert(0, HERE)
import r14_rows
import threads_a
import threads_b      # noqa: F401  (adds its threads to threads_a.THREADS)
import threads_c      # noqa: F401

ERAS = ['CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'GALACTIC']
ERA_NAME = {'GALACTIC': 'Stellar'}
LIVE_END = {'C': 46, 'M': 60, 'R': 77, 'I': 95, 'A1': 119, 'A2': 119, 'A3': 119}     # installed column each new column follows
NTH = {'C': 1, 'M': 1, 'R': 1, 'I': 1, 'A1': 1, 'A2': 2, 'A3': 3}


def era(e):
    return ERA_NAME.get(e, e.capitalize())


def rd(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def wr(p, cols, rows):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, escapechar=None, quotechar=None)
        w.writerow(cols)
        for r in rows:
            w.writerow([re.sub(r'[\t\r\n]+', ' ', u'%s' % r.get(c, '')) for c in cols])
    print('wrote %s (%d rows)' % (os.path.relpath(p, R14), len(rows)))


def thread_word(title):          # = tools\hz_r11.thread_word
    t = re.sub(r'^the\s+', '', title.strip(), flags=re.I)
    return re.sub(r'[^A-Z0-9]+', '_', t.upper()).strip('_')


def btype(name):
    return 'BUILDING_HZ_' + re.sub(r'[^A-Z0-9]+', '_', name.upper().replace("'", '')).strip('_')


built = collections.OrderedDict((r['type'], r) for r in rd(os.path.join(HERE, 'wv', 'r12x', 'TECH_PLAN_R12.tsv')))
live = rd(os.path.join(R14, 'research', '_work_census', 'out', 'techs_live_r14.tsv'))
NAME = dict((r['type'], r['name']) for r in live)
NAME.update((t, r['name']) for t, r in built.items())
rows = r14_rows.rows()
MINE = set(r['type'] for r in rows)
problems = []

# ---------------------------------------------------------------- techs
T = []
for r in rows:
    b = built.get(r['type'])
    if b is None:
        problems.append('not in the built plan: ' + r['type'])
        continue
    slot = r['slot']
    if slot in LIVE_END:
        col_live = '%d+%d' % (LIVE_END[slot], NTH[slot])
        cell = 'new column'
        first = LIVE_END[slot]
    else:
        col_live = slot
        first = int(slot)
        cell = 'takeover' if any(f == 'a' for _n, f in r['to']) else 'free cell'
    if first < 40:
        problems.append('%s before column 40' % r['name'])
    if b.get('leaf'):
        problems.append('%s is a leaf' % r['name'])
    edge = []
    for d in b['required_by'].split():
        t, f = d.split(':', 1)
        f0 = f.split('=')[0]
        nm = NAME.get(t, t)
        if f0 == 'c':
            edge.append('%s gets it as a further AND' % nm)
        elif f0 == 'a':
            edge.append('%s: its arrow from %s now runs through it' % (nm, NAME.get(f.split('=')[1], f.split('=')[1])))
        elif f0 == 'n' and t in MINE:
            edge.append('%s (round 14) requires it' % nm)
        elif f0 == 'n':
            edge.append('%s (installed pack technology) gets it as a further AND' % nm)
        else:
            edge.append('%s (%s)' % (nm, f))
    if not edge:
        problems.append('%s has no dependent' % r['name'])
    T.append({'thread': r['thread'], 'type': r['type'], 'name': r['name'], 'era': r['era'], 'x_new': int(b['x_new']),
              'y': int(b['y']), 'cost': b['cost'], 'cost_col': b['cost_col'], 'col_live': col_live, 'cell': cell,
              'or': b['or'], 'and': b['and'], 'required_by': b['required_by'],
              'or_name': ' / '.join(NAME.get(t, t) for t in b['or'].split()),
              'and_names': '; '.join(NAME.get(t, t) for t in b['and'].split()),
              'weave_edge': '; '.join(edge), 'why': r['why'], 'status': 'planned'})
seen = collections.Counter((t['x_new'], t['y']) for t in T)
problems += ['cell used twice: %s' % (k,) for k, n in seen.items() if n > 1]
problems += ['Type twice: ' + k for k, n in collections.Counter(t['type'] for t in T).items() if n > 1]
T.sort(key=lambda t: (t['x_new'], t['y']))
wr(os.path.join(PLAN, 'techs_r14.tsv'),
   ['thread', 'type', 'name', 'era', 'x_new', 'y', 'cost', 'cost_col', 'col_live', 'cell', 'or', 'and', 'required_by',
    'or_name', 'and_names', 'weave_edge', 'why', 'status'], T)
BY_NAME = dict((t['name'], t) for t in T)
BY_THREAD = collections.OrderedDict()
for t in T:
    BY_THREAD.setdefault(t['thread'], []).append(t)

# ---------------------------------------------------------------- threads, buildings, wonders
cand = dict((re.sub(r'[^a-z0-9]+', '', r['name'].lower()), r) for r in rd(os.path.join(R14, 'research', 'wonder_candidates_r14.tsv')))
TH, B, W = [], [], []
sections = []
SRC = {'cand': 'research\\wonder_candidates_r14.tsv', 'anchor': 'theme anchor (research\\theme_candidates_r14.tsv)', 'new': 'new in this plan'}
for th in threads_a.THREADS:
    c = th['code']
    ts = BY_THREAD.get(c, [])
    title = 'the ' + th['name'][4:] if th['name'].lower().startswith('the ') else th['name']
    word = thread_word(title)
    cap_type = 'BUILDING_HZ_CAPSTONE_' + word
    for x in th['wonders'] + th['buildings']:
        if x[2 if len(x) == 5 else 1] not in BY_NAME or BY_NAME[x[2 if len(x) == 5 else 1]]['thread'] != c:
            problems.append('%s: %s names a tech outside the thread' % (c, x[0]))
    if len(th['wonders']) != 2 or len(th['buildings']) != 10:
        problems.append('%s: %d wonders, %d buildings' % (c, len(th['wonders']), len(th['buildings'])))
    cap_tech = BY_NAME[th['buildings'][6][1]]          # the tech of the 7th ordinary building: six are then on offer
    TH.append({'code': c, 'title': title, 'word': word, 'subject': th['subject'],
               'era_first': era(ts[0]['era']), 'era_last': era(ts[-1]['era']), 'x_first': ts[0]['x_new'], 'x_last': ts[-1]['x_new'],
               'n_techs': len(ts), 'techs': ' > '.join(t['name'] for t in ts),
               'capstone_type': cap_type, 'capstone_name': th['cap'], 'capstone_tech': cap_tech['type'],
               'capstone_what': th['cap_what'],
               'ww1': th['wonders'][0][0], 'ww1_date': th['wonders'][0][1], 'ww1_tech': BY_NAME[th['wonders'][0][2]]['type'],
               'ww2': th['wonders'][1][0], 'ww2_date': th['wonders'][1][1], 'ww2_tech': BY_NAME[th['wonders'][1][2]]['type'],
               'buildings': 10})
    B.append({'thread': c, 'kind': 'NW', 'type': cap_type, 'name': th['cap'], 'tech': cap_tech['type'],
              'tech_name': cap_tech['name'], 'x_new': cap_tech['x_new'], 'cost_col': cap_tech['cost_col'], 'date': '',
              'what': th['cap_what'], 'chain': 'capstone: needs the thread\'s ordinary buildings (form of round 11)', 'source': ''})
    for n, date, tech, what, src in th['wonders']:
        t = BY_NAME[tech]
        key = re.sub(r'[^a-z0-9]+', '', n.lower())
        if src == 'cand' and (key not in cand or cand[key]['status'] != 'free'):
            problems.append('%s: wonder %s is not a free row of wonder_candidates_r14.tsv' % (c, n))
        B.append({'thread': c, 'kind': 'WW', 'type': btype(n), 'name': n, 'tech': t['type'], 'tech_name': tech,
                  'x_new': t['x_new'], 'cost_col': t['cost_col'], 'date': date, 'what': what, 'chain': '-', 'source': SRC[src]})
        W.append({'name': n, 'thread': c, 'tech': t['type'], 'date': date, 'from': SRC[src],
                  'candidates_row': cand[key]['name'] if key in cand else ''})
    for n, tech, what, chain in th['buildings']:
        t = BY_NAME[tech]
        B.append({'thread': c, 'kind': 'REG', 'type': btype(n), 'name': n, 'tech': t['type'], 'tech_name': tech,
                  'x_new': t['x_new'], 'cost_col': t['cost_col'], 'date': '', 'what': what, 'chain': chain, 'source': ''})
    names_here = set(b[0] for b in th['buildings'])
    for n, tech, what, chain in th['buildings']:
        for ref in re.findall(r'(?:->|<-)\s*([^;]+)', chain):
            if ref.strip() not in names_here:
                problems.append('%s: chain of %s names %s, not a building of the thread' % (c, n, ref.strip()))
    # ---- the section
    s = ['### %s  %s' % (c, title), '', th['subject'], '',
         '**Technologies (%d).** ' % len(ts) + ' > '.join(
             '%s (%s, column %d row %d; live %s)' % (t['name'], era(t['era']), t['x_new'], t['y'], t['col_live']) for t in ts), '',
         '| technology | arrow from | further ANDs | who will require it | why |', '|---|---|---|---|---|']
    for t in ts:
        s.append('| %s | %s | %s | %s | %s |' % (t['name'], t['or_name'], t['and_names'] or '-', t['weave_edge'], t['why']))
    s += ['', '**Capstone National Wonder.** %s (`%s`, at %s): %s.' % (th['cap'], cap_type, cap_tech['name'], th['cap_what']), '',
          '**World Wonders.**', '']
    for n, date, tech, what, src in th['wonders']:
        s.append('- %s (%s; %s): %s. [%s]' % (n, date, tech, what, SRC[src]))
    s += ['', '**Ordinary buildings.**', '']
    for i, (n, tech, what, chain) in enumerate(th['buildings']):
        s.append('%d. %s - %s - %s%s' % (i + 1, n, tech, what, '' if chain == '-' else ' - ' + chain.replace('->', 'obsoletes into').replace('<-', 'upgrades from')))
    s.append('')
    sections.append('\n'.join(s))
for c in BY_THREAD:
    if c not in set(t['code'] for t in TH):
        problems.append('thread %s has techs but no sheet' % c)
dup = [k for k, n in collections.Counter(b['type'] for b in B).items() if n > 1]
problems += ['building Type twice: ' + k for k in dup]
wr(os.path.join(PLAN, 'threads_r14.tsv'),
   ['code', 'title', 'word', 'subject', 'era_first', 'era_last', 'x_first', 'x_last', 'n_techs', 'techs', 'capstone_type',
    'capstone_name', 'capstone_tech', 'capstone_what', 'ww1', 'ww1_date', 'ww1_tech', 'ww2', 'ww2_date', 'ww2_tech', 'buildings'], TH)
wr(os.path.join(PLAN, 'thread_buildings_r14.tsv'),
   ['thread', 'kind', 'type', 'name', 'tech', 'tech_name', 'x_new', 'cost_col', 'date', 'what', 'chain', 'source'], B)
wr(os.path.join(PLAN, 'wonders_taken_by_threads.tsv'), ['name', 'thread', 'tech', 'date', 'from', 'candidates_row'], W)

# ---------------------------------------------------------------- batches
BT = []
for t in TH:
    BT.append({'code': t['code'], 'group': 'thread', 'part': 'I', 'title': t['title'], 'status': 'planned',
               'era_span': '%s - %s (columns %d-%d)' % (t['era_first'], t['era_last'], t['x_first'], t['x_last']),
               'planned': 'techs %d; buildings 10; WW 2; NW 1' % t['n_techs'], 'owner': '', 'note': t['subject']})


def part(fn, ph, codes, group, partno, what, colkey):
    tab = rd(os.path.join(PLAN, fn))
    for p, c in zip(ph, codes):
        rs = [r for r in tab if r['batch'].strip().upper() == p]
        xs = [int(r[colkey]) for r in rs if (r.get(colkey) or '').strip().lstrip('-').isdigit()]
        BT.append({'code': c, 'group': group, 'part': partno, 'title': '%s %s' % (what, p), 'status': 'final',
                   'era_span': 'live columns %d-%d' % (min(xs), max(xs)) if xs else '',
                   'planned': '%s %d (rows of plan\\%s, reserves included)' % (what, len(rs), fn), 'owner': '',
                   'note': 'DECISIONS_R14 10: code fixed there; placeholder %s in the table' % p})


part('infill_r14.tsv', ['F1', 'F2', 'F3', 'F4', 'F5', 'F6'], ['ZI', 'ZJ', 'ZK', 'ZL', 'ZM', 'ZN'], 'infill', 'II', 'infill buildings', 'tech_col')
part('wonders_r14.tsv', ['W1', 'W2', 'W3', 'W4', 'W5', 'W6'], ['ZP', 'ZQ', 'ZR', 'ZS', 'ZT', 'ZU'], 'wonders', 'III', 'wonders by date', 'tech_col')
part('civics_r14.tsv', ['V1', 'V2', 'V3'], ['ZV', 'ZW', 'ZX'], 'civics', 'IV', 'civics', 'tech_col')
BT.append({'code': 'GA', 'group': 'art', 'part': 'art', 'title': 'buttons and wonder art of round 14', 'status': 'reserved',
           'era_span': 'all', 'planned': 'buttons for 112 techs + 338 thread buildings; Parts II-III as their tables say', 'owner': '', 'note': ''})
for c in ('ZH', 'ZY', 'ZO'):
    BT.append({'code': c, 'group': 'spare', 'part': 'spare', 'title': 'spare', 'status': 'reserved', 'era_span': '', 'planned': '', 'owner': '', 'note': ''})
problems += ['batch code twice: ' + k for k, n in collections.Counter(b['code'] for b in BT).items() if n > 1]
wr(os.path.join(R14, 'BATCHES_R14.tsv'), ['code', 'group', 'part', 'title', 'status', 'era_span', 'planned', 'owner', 'note'], BT)

# ---------------------------------------------------------------- summary numbers + sections
per = collections.OrderedDict((e, collections.Counter()) for e in ERAS)
for t in T:
    per[t['era']][t['cell']] += 1
lines = ['| era | new techs | in new columns | in free cells | arrow takeovers |', '|---|---|---|---|---|']
for e in ERAS:
    k = per[e]
    lines.append('| %s | %d | %d | %d | %d |' % (era(e), sum(k.values()), k['new column'], k['free cell'], k['takeover']))
lines.append('| all | %d | %d | %d | %d |' % (len(T), sum(1 for t in T if t['cell'] == 'new column'),
                                             sum(1 for t in T if t['cell'] == 'free cell'), sum(1 for t in T if t['cell'] == 'takeover')))
nc = sum(1 for t in T for d in t['required_by'].split() if d.split(':')[1][0] == 'c')
nm_ = sum(1 for t in T for d in t['required_by'].split() if d.split(':')[1][0] == 'n' and d.split(':')[0] not in MINE)
na = sum(1 for t in T for d in t['required_by'].split() if d.split(':')[1][0] == 'a')
only_own = [t['name'] for t in T if all(d.split(':')[0] in MINE for d in t['required_by'].split())]
NL = chr(10)
stats = NL.join(lines) + (NL + NL + 'Weave edges into the existing tree: %d core technologies and %d installed pack technologies get one '
                          'further AND prerequisite; %d existing arrows now run through a new technology. %d of the 112 are required '
                          'only by a later technology of round 14 (their thread carries them into the tree).' + NL) % (nc, nm_, na, len(only_own))
io.open(os.path.join(HERE, 'stats.md'), 'w', encoding='utf-8', newline='\n').write(stats)
io.open(os.path.join(HERE, 'sections.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sections))
print(stats)
print('threads %d, techs %d, thread buildings %d REG + %d WW + %d NW' % (
    len(TH), len(T), sum(1 for b in B if b['kind'] == 'REG'), sum(1 for b in B if b['kind'] == 'WW'), sum(1 for b in B if b['kind'] == 'NW')))
print('per thread: ' + ' '.join('%s %d' % (t['code'], t['n_techs']) for t in TH))
print('PROBLEMS: %d' % len(problems))
for p in problems:
    print('  ' + p)
if len(sys.argv) > 1 and sys.argv[1] == 'plan':
    head = io.open(os.path.join(HERE, 'plan_head.md'), encoding='utf-8').read().replace('{{STATS}}', stats)
    tail = io.open(os.path.join(HERE, 'plan_tail.md'), encoding='utf-8').read()
    io.open(os.path.join(R14, 'CONTENT_PLAN_R14.md'), 'w', encoding='utf-8', newline='\n').write(head + '\n' + '\n'.join(sections) + '\n' + tail)
    print('wrote CONTENT_PLAN_R14.md')
