"""Read-only: print Type, tech, cats and the English pedia of live buildings whose display name matches the arguments."""
import io, json, re, glob, sys
MOD = 'C:/Users/jeffr/Downloads/Caveman2Cosmos'
R = json.load(io.open(MOD + '/HorizonsDev/content/r16/tools/hz_refs_r16.json', encoding='utf-8'))
qs = [a.lower() for a in sys.argv[1:]]
hits = [(b, r) for b, r in R['buildings'].items() if any(q in (r.get('name') or '').lower() for q in qs)]
keys = set('TXT_KEY_' + b + '_PEDIA' for b, r in hits)
texts = {}
for f in glob.glob(MOD + '/Assets/XML/GameText/**/*.xml', recursive=True):
    s = io.open(f, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'<Tag>(TXT_KEY_BUILDING_[A-Z0-9_]+_PEDIA)</Tag>\s*<English>(.*?)</English>', s, re.S):
        if m.group(1) in keys:
            texts[m.group(1)] = m.group(2)
for b, r in hits:
    print('%s | %s | %s | %s | %s' % (b, r.get('name'), r.get('cls'), r.get('tech'), ','.join(r.get('cats', []))))
    print('   ' + texts.get('TXT_KEY_' + b + '_PEDIA', '-')[:900])
