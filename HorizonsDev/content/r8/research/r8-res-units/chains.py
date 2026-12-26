# -*- coding: utf-8 -*-
"""READ-ONLY: upgrade chains, per-role gaps and the late roster from units_r8.tsv. Writes chains_r8.txt."""
import os, csv, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(open(os.path.join(HERE, 'units_r8.tsv'), encoding='utf-8'), delimiter='\t'))
U = dict((r['Type'].replace('UNIT_', ''), r) for r in R)
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'GALACTIC', 'COSMIC', 'TRANSCENDENT', 'FUTURE']
SHORT = dict(zip(ERAS, ['Pre', 'Anc', 'Cla', 'Med', 'Ren', 'Ind', 'Ato', 'Inf', 'Nan', 'Tra', 'Ste', 'Cos', 'Tsc', 'Fut']))
out = []
p = out.append


def live(r):
    return r['status'] in ('live', 'notech')


def lab(t):
    r = U.get(t)
    if not r:
        return t + '(?)'
    tag = '' if live(r) else ('[DEAD]' if r['status'].startswith('DEAD') else '[nobuild]')
    return '%s %s x%s s%s%s' % (r['name'] or t, SHORT.get(r['era'], '?'), r['x'], r['str'], tag)


# era column ranges (from the units' x, rough) - recompute from tech table is better; use unit data
gen = [r for r in R if r['kind'] in ('general', 'pack') and live(r)]
erx = collections.defaultdict(list)
for r in gen:
    if r['era']:
        erx[r['era']].append(int(r['x']))
p('era column ranges seen on live general units (min-max x):')
for e in ERAS:
    if erx[e]:
        p('  %s %d-%d' % (e, min(erx[e]), max(erx[e])))

# --- per Combat class: units sorted by x, gaps
p('')
p('=== per combat class (general + pack, live): units by tech column; GAP = >= 12 columns to the next unit; END = last unit')
roles = collections.defaultdict(list)
for r in gen:
    roles[(r['Domain'], r['Combat'])].append(r)
gaps = []
for (dom, cb), rs in sorted(roles.items(), key=lambda kv: (kv[0][0], -len(kv[1]))):
    rs.sort(key=lambda r: int(r['x']))
    p('')
    p('[%s / %s] %d units' % (dom, cb, len(rs)))
    for i, r in enumerate(rs):
        nxt = rs[i + 1] if i + 1 < len(rs) else None
        g = ''
        if nxt and int(nxt['x']) - int(r['x']) >= 12:
            g = '   <-- GAP %d cols to %s' % (int(nxt['x']) - int(r['x']), nxt['name'])
            gaps.append((int(nxt['x']) - int(r['x']), dom, cb, r, nxt))
        p('  x%-4s %-4s %-38s %-14s s%-4s c%-6s -> %s%s' % (r['x'], SHORT.get(r['era'], '?'), (r['name'] or r['Type'])[:38], r['AI'][:14], r['str'], r['cost'], r['upg'][:60], g))
    last = rs[-1]
    if last['era'] not in ('NANOTECH', 'TRANSHUMAN', 'GALACTIC'):
        gaps.append((999, dom, cb, last, None))

p('')
p('=== ranked gaps (columns) ===')
for g, dom, cb, a, b in sorted(gaps, key=lambda z: -z[0]):
    if b is None:
        p('  ENDS %s/%s at %s (%s x%s)' % (dom, cb, a['name'], a['era'], a['x']))
    else:
        p('  %3d  %s/%s: %s (%s x%s) -> %s (%s x%s)' % (g, dom, cb, a['name'], SHORT.get(a["era"],"-"), a['x'], b['name'], SHORT.get(b["era"],"-"), b['x']))

# --- upgrade chains (general+pack): roots = units nobody upgrades to
p('')
p('=== upgrade chains (general + pack), roots = not an upgrade target; edges >= 12 columns flagged ===')
into = collections.defaultdict(set)
for r in R:
    for u in r['upg'].split(','):
        if u:
            into[u].add(r['Type'].replace('UNIT_', ''))
seen_chain = set()


def walk(t, path, outl):
    r = U.get(t)
    nx = [u for u in (r['upg'].split(',') if r else []) if u]
    # follow only general/pack successors
    nx = [u for u in nx if u in U and U[u]['kind'] in ('general', 'pack')]
    if not nx or len(path) > 25:
        outl.append(path + [t])
        return
    # pick the successor with the smallest x as main line, others noted
    nx.sort(key=lambda u: int(U[u]['x'] or 0))
    walk(nx[0], path + [t], outl)


chains = []
for r in gen:
    t = r['Type'].replace('UNIT_', '')
    if any(U.get(s, {}).get('kind') in ('general', 'pack') for s in into.get(t, ())):
        continue
    ol = []
    walk(t, [], ol)
    chains.extend(ol)
chains.sort(key=lambda c: (U[c[0]]['Domain'], U[c[0]]['Combat'], int(U[c[0]]['x'] or 0)))
for c in chains:
    if len(c) < 2:
        continue
    parts = []
    for i, t in enumerate(c):
        s = lab(t)
        if i:
            d = int(U[t]['x'] or 0) - int(U[c[i - 1]]['x'] or 0)
            parts.append((' =[%d]=> ' % d if d >= 12 else ' -> ') + s)
        else:
            parts.append(s)
    p('%s/%s: %s' % (U[c[0]]['Domain'], U[c[0]]['Combat'], ''.join(parts)))

# --- late roster
p('')
p('=== live units of the Nanotech / Transhuman / Stellar eras (general + pack + others), with map categories ===')
for e in ('NANOTECH', 'TRANSHUMAN', 'GALACTIC'):
    p('-- ' + e)
    for r in sorted([r for r in R if r['era'] == e and live(r)], key=lambda r: int(r['x'])):
        p('  x%-4s %-6s %-36s %-18s %-10s %-14s s%-4s cats=%s upg=%s obs=%s' % (r['x'], r['kind'], (r['name'] or r['Type'])[:36], r['Combat'][:18], r['Domain'], r['AI'][:14], r['str'], r['cats'], r['upg'], r['obs']))
p('')
p('=== DEAD units and units that upgrade INTO a dead unit ===')
for r in R:
    if r['status'].startswith('DEAD'):
        p('  DEAD %s (%s) %s %s %s' % (r['Type'], r['name'], r['Combat'], r['era'], r['status']))
for r in R:
    if live(r):
        ds = [u for u in r['upg'].split(',') if u and u in U and U[u]['status'].startswith('DEAD')]
        if ds:
            p('  %s (%s x%s) upgrades only/also into dead %s; live targets: %s' % (r['name'], r['era'], r['x'], ds, [u for u in r['upg'].split(',') if u and u not in ds]))
open(os.path.join(HERE, 'chains_r8.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(out), 'lines')
