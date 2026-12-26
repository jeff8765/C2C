"""Search the r8 tech tree. Usage:
  python tt.py s word1 word2 ...      -> techs whose name/type matches any word (regex, case-insens.)
  python tt.py t NAME_OR_TYPE ...     -> full detail: prereqs and successors
  python tt.py n word ...             -> search names_existing_r8.tsv (all kinds) for a display name
"""
import sys, re, csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.normpath(os.path.join(HERE, '..', '..'))
rows = list(csv.DictReader(open(os.path.join(R8, 'tech_tree_r8.tsv'), encoding='utf-8'), delimiter='\t'))
by = {r['type']: r for r in rows}
byname = {}
for r in rows:
    byname.setdefault(r['name'].lower(), r)
succ = {}
for r in rows:
    for k in ('and_prereqs', 'or_prereqs'):
        for p in [x.strip() for x in re.split('[;, ]+', r[k]) if x.strip()] if r[k] else []:
            succ.setdefault(p, []).append((r['type'], 'AND' if k == 'and_prereqs' else 'OR'))

def nm(t):
    r = by.get(t)
    return '%s[%s %s/%s%s]' % (r['name'], r['era'][:4], r['iGridX'], r['iGridY'], '' if r['enabled'] == 'yes' else ' DISABLED') if r else t

def split(s):
    return [x.strip() for x in re.split('[;, ]+', s) if x.strip()] if s else []

def detail(r):
    print('%s  %s  era=%s x=%s y=%s cost=%s enabled=%s src=%s thread=%s' % (r['type'], r['name'], r['era'], r['iGridX'], r['iGridY'], r['iCost'], r['enabled'], r['source'], r['r7_thread']))
    print('   AND: ' + ', '.join(nm(p) for p in split(r['and_prereqs'])))
    print('   OR : ' + ', '.join(nm(p) for p in split(r['or_prereqs'])))
    print('   ->  ' + ', '.join('%s(%s)' % (nm(t), k) for t, k in succ.get(r['type'], [])))

cmd = sys.argv[1]
args = sys.argv[2:]
if cmd == 's':
    pat = re.compile('|'.join(args), re.I)
    for r in rows:
        if pat.search(r['name']) or pat.search(r['type']):
            print('%-34s %-30s %-12s x=%3s y=%2s %s %s' % (r['type'], r['name'], r['era'], r['iGridX'], r['iGridY'], '' if r['enabled'] == 'yes' else 'DISABLED', r['r7_thread']))
elif cmd == 't':
    for a in args:
        r = by.get(a) or by.get('TECH_' + a.upper()) or byname.get(a.lower())
        if not r:
            print('?? ' + a)
            continue
        detail(r)
elif cmd == 'n':
    pat = re.compile('|'.join(args), re.I)
    for line in open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8'):
        f = line.rstrip('\n').split('\t')
        if len(f) > 2 and (pat.search(f[2]) or pat.search(f[1])):
            print('\t'.join(f[:3] + f[5:7]) + ('\t' + f[7] if len(f) > 7 else ''))
elif cmd == 'col':
    x = args[0]
    for r in sorted(rows, key=lambda r: int(r['iGridY'] or 0)):
        if r['iGridX'] == x and r['enabled'] == 'yes':
            print('%2s %-32s %s' % (r['iGridY'], r['name'], r['type']))
elif cmd in ('p', 'u'):
    import glob
    MOD = os.path.normpath(os.path.join(R8, '..', '..', '..'))
    if cmd == 'p':
        files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True)
        texts = {}
        want = set()
        for a in args:
            r = by.get(a) or by.get('TECH_' + a.upper()) or byname.get(a.lower())
            if r: want.add(r['type'])
        keys = {'TXT_KEY_' + t + '_PEDIA': t for t in want}
        keys.update({'TXT_KEY_' + t + '_QUOTE': t for t in want})
        for f in files:
            s = open(f, encoding='utf-8', errors='replace').read()
            for k in keys:
                i = s.find('<Tag>' + k + '</Tag>')
                if i >= 0:
                    j = s.find('<English>', i); e = s.find('</English>', j)
                    print('== %s: %s\n' % (k, s[j + 9:e][:int(os.environ.get('PL', '900'))]))
    else:
        for a in args:
            r = by.get(a) or by.get('TECH_' + a.upper()) or byname.get(a.lower())
            t = r['type']
            out = []
            for line in open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8'):
                f = line.rstrip('\n').split('\t')
                if len(f) > 7 and f[7] == t:
                    out.append('%s:%s%s' % (f[0], f[2], '(' + f[8] + ')' if len(f) > 8 and f[8] else '') + ('{DEAD}' if len(f) > 9 and f[9] else ''))
            print('%s [%s]: %s' % (r['name'], t, '; '.join(out)))
