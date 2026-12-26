"""Check scout\candidates_r11-scout-science.tsv against the live tree and the names registry.
Per row: type and name unused (all kinds in names_existing_r9 + r8 plan + live tech names + other r11 scout tables),
from/also/to exist and are enabled, earliest column = max(from, also) + 1 > CUTOFF, and every to column > that.
Usage: python cands_check.py [CUTOFF]   (default 30)
"""
import sys, os, re, csv, glob
sys.argv_saved = list(sys.argv)
here = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['tt11.py', 'noop']
src = open(os.path.join(here, 'tt11.py'), encoding='utf-8').read()
exec(src[:src.index("cmd = sys.argv[1]")])
CUT = int(sys.argv_saved[1]) if len(sys.argv_saved) > 1 else 30
SCOUT = os.path.dirname(here)
mine = os.path.join(SCOUT, 'candidates_r11-scout-science.tsv')

names = {}
types = set(techs)
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r9', 'names_existing_r9.tsv'), encoding='utf-8'), delimiter='\t'):
    names.setdefault((r['name'] or '').strip().lower(), '%s:%s' % (r['kind'], r['type']))
    types.add(r['type'])
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8'), delimiter='\t'):
    names.setdefault(r['name'].strip().lower(), 'r8plan:' + r['type']); types.add(r['type'])
for t, d in techs.items():
    if 'name' in d: names.setdefault(d['name'].lower(), 'tech:' + t)
others = {}
for f in glob.glob(os.path.join(SCOUT, 'candidates_*.tsv')):
    if os.path.abspath(f) == os.path.abspath(mine): continue
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        others[r['name'].strip().lower()] = os.path.basename(f) + ':' + r['type']
        others[r['type']] = os.path.basename(f) + ':' + r['type']

def refs(s):
    out = []
    for part in [p.strip() for p in s.split(';') if p.strip()]:
        m = re.search(r'\((TECH_[A-Z0-9_]+)\)', part)
        out.append((part, m.group(1) if m else None))
    return out

bad = 0; n = 0; nwarn = 0
rows = list(csv.DictReader(open(mine, encoding='utf-8'), delimiter='\t'))
hdr = open(mine, encoding='utf-8').readline().rstrip('\n').split('\t')
if hdr != ['domain', 'type', 'name', 'era', 'from', 'also', 'to', 'note', 'dup_check', 'unlocks', 'rank']:
    print('HEADER WRONG', hdr); bad += 1
seen = set()
for r in rows:
    n += 1; err = []
    if r['type'] in types: err.append('type exists')
    warn = []
    if r['type'] in others: warn.append('type also in ' + others[r['type']])
    if not re.match(r'^TECH_HZ_[A-Z0-9_]+$', r['type']): err.append('type form')
    k = r['name'].strip().lower()
    if k in names: err.append('name clash ' + names[k])
    if k in others: warn.append('name also in ' + others[k])
    if k in seen: err.append('dup name in my table')
    seen.add(k)
    if any(ord(c) > 127 for c in ''.join(r.values())): err.append('non-ASCII')
    if '%' in ''.join(r.values()): err.append('percent sign')
    fr = refs(r['from']); al = refs(r['also']); to = refs(r['to'])
    if len(fr) != 1: err.append('from must be one')
    if len(al) > 2: err.append('also > 2')
    if not 1 <= len(to) <= 3: err.append('to count')
    lo = 0
    for part, t in fr + al:
        d = techs.get(t)
        if not d or not d.get('enabled'): err.append('bad ref ' + part); continue
        if d['name'].lower() not in part.lower(): err.append('name/type mismatch ' + part)
        lo = max(lo, d['x'])
    col = lo + 1
    if col <= CUT: col = CUT + 1
    hi = 999
    for part, t in to:
        d = techs.get(t)
        if not d or not d.get('enabled'): err.append('bad to ' + part); continue
        if d['name'].lower() not in part.lower(): err.append('name/type mismatch ' + part)
        if d['x'] <= col: err.append('to %s col %d <= new col %d' % (t, d['x'], col))
        hi = min(hi, d['x'])
    if r['era'] not in ('ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'STELLAR'):
        err.append('era')
    if r['rank'] not in ('A', 'B', 'C'): err.append('rank')
    u = [x for x in r['unlocks'].split(';') if x.strip()]
    if not 4 <= len(u) <= 6: err.append('unlocks count %d' % len(u))
    status = 'OK ' if not err else 'BAD'
    if not err and warn: status = 'WRN'; err = warn
    if status == 'BAD': bad += 1
    if status == 'WRN': nwarn += 1
    print('%s %-7s %-34s %-12s col %3d..%3s  %s' % (status, r['domain'], r['type'], r['era'][:12], col, hi, '; '.join(err)))
print('rows %d, bad %d, cross-scout warnings %d, cutoff %d' % (n, bad, nwarn, CUT))
