# -*- coding: utf-8 -*-
"""q.py - quick queries on sa_model.pickle (survey_sa.py output).
    python q.py eras                      era -> x range of enabled techs
    python q.py tech <regex>              techs whose Type or English name matches
    python q.py bld <regex>               live buildings whose Type or English name matches
    python q.py chain <BUILDING_X>        forward replacement closure + reverse (what it replaces)
    python q.py text <regex>              text keys whose English matches (names only, first 200)
    python q.py col <x0> <x1>             enabled techs in a gridX range
"""
import os, sys, re, pickle, collections

HERE = os.path.dirname(os.path.abspath(__file__))
D = pickle.load(open(os.path.join(HERE, 'sa_model.pickle'), 'rb'))
T, B = D['techs'], D['buildings']


def show_b(t):
    d = B[t]
    return '%-44s %-38s %-3s cost=%-7s %s(x%s,%s)%s obs=%s(x%s) repl=[%s] rev=[%s] obs_to=%s cats=%s pin=[%s] por=[%s] pop=%s bonus=%s spec=%s auto=%s nc=%s cq=%s file=%s' % (
        t, d['name'][:38], d['cls'], d['cost'], d['tech'], d['tx'], d['era'].replace('C2C_ERA_', ''),
        '' if d['tech_on'] else ' DISABLED', d['obs'], d['ox'], ','.join(d['repl']), ','.join(d['replaced_by_rev']),
        d['obs_to'], ','.join(c.replace('MAPCATEGORY_', '') for c in d['cats']), ','.join(d['pin']), ','.join(d['por']),
        d['pop'], d['bonus'], d['special'], d['auto'], d['never_capture'], d['conquest'], d['file'].split('\\')[-1])


cmd = sys.argv[1]
if cmd == 'eras':
    r = collections.OrderedDict()
    for t, d in T.items():
        if not d['enabled']:
            continue
        lo, hi, n = r.get(d['era'], (999, -1, 0))
        r[d['era']] = (min(lo, d['x']), max(hi, d['x']), n + 1)
    for e, (lo, hi, n) in sorted(r.items(), key=lambda kv: kv[1][0]):
        print('%-24s x%3d .. x%3d  (%d techs)' % (e, lo, hi, n))
elif cmd == 'tech':
    rx = re.compile(sys.argv[2], re.I)
    for t, d in sorted(T.items(), key=lambda kv: kv[1]['x']):
        if rx.search(t) or rx.search(d['name']):
            print('%-40s %-34s %-22s x%3d y%3d %s or=[%s] and=[%s] cost=%s' % (
                t, d['name'][:34], d['era'].replace('C2C_ERA_', ''), d['x'], d['y'], 'on ' if d['enabled'] else 'OFF',
                ','.join(d['orp']), ','.join(d['andp']), d['cost']))
elif cmd == 'bld':
    rx = re.compile(sys.argv[2], re.I)
    for t in sorted(B, key=lambda k: (B[k]['tx'], k)):
        if rx.search(t) or rx.search(B[t]['name']):
            print(show_b(t))
elif cmd == 'b':
    # compact: live (enabled tech) buildings only; optional 3rd arg = map category substring filter
    rx = re.compile(sys.argv[2], re.I)
    catf = sys.argv[3].upper() if len(sys.argv) > 3 else None
    for t in sorted(B, key=lambda k: (B[k]['tx'], k)):
        d = B[t]
        if not d['tech_on'] or not (rx.search(t) or rx.search(d['name'])):
            continue
        if catf and not any(catf in c for c in d['cats']):
            continue
        print('%-40s %-30s %-3s x%-3s->%-4s %-6s repl=%s obs_to=%s cats=%s por=%s pin=%s pop=%s' % (
            t[9:], d['name'][:30], d['cls'], d['tx'], d['ox'] if d['ox'] >= 0 else '-', d['cost'],
            ','.join(x[9:] for x in d['repl']) or '-', d['obs_to'][9:] or '-',
            ','.join(c.replace('MAPCATEGORY_', '')[:5] for c in d['cats']) or '-',
            ','.join(x[9:] for x in d['por'])[:60] or '-', ','.join(x[9:] for x in d['pin'])[:40] or '-', d['pop'] or '-'))
elif cmd == 'chain':
    t0 = sys.argv[2]
    seen, stack = [], [t0]
    while stack:
        t = stack.pop()
        if t in seen or t not in B:
            continue
        seen.append(t)
        stack.extend(B[t]['repl'])
        if B[t]['obs_to']:
            stack.append(B[t]['obs_to'])
    for t in sorted(seen, key=lambda k: B[k]['tx']):
        print(show_b(t))
elif cmd == 'text':
    rx = re.compile(sys.argv[2], re.I)
    n = 0
    for k, v in D['names'].items():
        if rx.search(v) and len(v) < 120:
            print('%-60s %s' % (k, v))
            n += 1
            if n > 200:
                break
elif cmd == 'key':
    for k in sys.argv[2:]:
        print('%-50s = %s' % (k, D['names'].get(k)))
elif cmd == 'col':
    lo, hi = int(sys.argv[2]), int(sys.argv[3])
    for t, d in sorted(T.items(), key=lambda kv: (kv[1]['x'], kv[1]['y'])):
        if lo <= d['x'] <= hi and d['enabled']:
            print('x%3d y%3d %-40s %-30s %s' % (d['x'], d['y'], t, d['name'][:30], d['era'].replace('C2C_ERA_', '')))
