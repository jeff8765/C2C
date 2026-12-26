# Round 8 bench owner: which technologies the AIs considered and chose in a run (BBAI.log), split into round 8,
# round 7 (other TECH_HZ_*) and live, by the English names of the installed texts.
import csv, glob, os, re, sys, collections
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.dirname(os.path.dirname(B))
names = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    t = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>TXT_KEY_(TECH_[A-Z0-9_]+)</Tag>\s*<English>([^<]+)</English>', t):
        names.setdefault(m.group(2).strip(), m.group(1))
r8 = set(r['type'] for r in csv.DictReader(open(os.path.join(B, 'out', 'r8p1_ref', 'r8_types.tsv')), delimiter='\t') if r['kind'] == 'TechInfo')
def kind(n):
    ty = names.get(n, '?')
    return 'r8' if ty in r8 else ('r7/older HZ' if ty.startswith('TECH_HZ_') else ('live' if ty != '?' else '?'))
log = open(os.path.join(B, 'out', sys.argv[1], 'logs', 'BBAI.log'), encoding='latin-1').read()
chosen = collections.Counter(re.findall(r'Non-beeline tech choice is (.+?) with value/cost', log))
seen = collections.Counter(re.findall(r'Beelining (?:worth examining|rejects examination of) tech (.+?) \(val', log))
print('choices (non-beeline) by kind:', dict(collections.Counter(kind(n) for n in chosen.elements())))
for n, c in chosen.most_common(25):
    print('   %4d  %-30s %s %s' % (c, n, kind(n), names.get(n, '')))
print('examined for beelines by kind (distinct):', dict(collections.Counter(kind(n) for n in seen)))
print('round-8 ones examined:', sorted(n for n in seen if kind(n) == 'r8')[:40])
