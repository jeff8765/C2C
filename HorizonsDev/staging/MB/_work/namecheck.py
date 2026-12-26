# READ-ONLY: check candidate display names / Types against names_existing_r8.tsv and other staged batches.
# python namecheck.py "Name One" "Name Two" ...   (exact, case-insensitive; also prints near hits containing the name)
import os, re, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8')][1:]
staged = []
for f in glob.glob(os.path.join(HZ, 'staging', '[A-Z][A-Z]', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'MB' + os.sep in f:
        continue
    s = open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>(\w+)</Tag>\s*<English>([^<]*)</English>', s):
        if not m.group(1).endswith(('_PEDIA', '_HELP', '_STRATEGY', '_QUOTE')):
            staged.append((m.group(1), m.group(2), f.split(os.sep + 'staging' + os.sep)[1][:2]))
for name in sys.argv[1:]:
    n = name.lower()
    exact = [r for r in rows if len(r) > 2 and r[2].lower() == n]
    near = [r for r in rows if len(r) > 2 and n in r[2].lower() and r not in exact]
    st = [s for s in staged if s[1].lower() == n]
    stn = [s for s in staged if n in s[1].lower() and s not in st]
    print('%-28s exact %d %s | near %d %s | staged %s %s' % (name, len(exact), [r[1] for r in exact][:4], len(near), [r[2] for r in near][:5], [s[:3] for s in st], [s[1] for s in stn][:4]))
