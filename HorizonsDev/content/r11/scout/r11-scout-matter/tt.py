"""Live tech tree search for scout r11-scout-matter (reads the LIVE XML, read-only).
  python tt.py s re1 re2 ...     -> techs whose name/type matches (regex, case-insens.)
  python tt.py t NAME_OR_TYPE .. -> detail: prereqs, successors, unlocks
  python tt.py n re ...          -> search names registry (all kinds) by display name / type
  python tt.py col X             -> techs in column X
  python tt.py p NAME_OR_TYPE .. -> pedia text (PL env = length)
  python tt.py u NAME_OR_TYPE .. -> unlocks only
  python tt.py ps re ...         -> pedia full-text search over tech pedias (lists techs whose pedia matches)
"""
import sys, re, os, glob, pickle
import xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
FILES = [os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'),
         os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')]
REG = os.path.join(HZ, 'content', 'r9', 'names_existing_r9.tsv')
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_cache.pkl')


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]


def load():
    if os.path.exists(CACHE) and os.path.getmtime(CACHE) > max(os.path.getmtime(f) for f in FILES + [REG]):
        return pickle.load(open(CACHE, 'rb'))
    techs = {}
    for f in FILES:
        root = ET.parse(f).getroot()
        strip_ns(root)
        for ti in root.iter('TechInfo'):
            t = ti.findtext('Type')
            if not t:
                continue
            d = techs.get(t, {'type': t})
            for k in ('Description', 'Era', 'iGridX', 'iGridY', 'bDisable', 'iCost'):
                v = ti.findtext(k)
                if v is not None:
                    d[k] = v
            for k in ('OrPreReqs', 'AndPreReqs'):
                e = ti.find(k)
                if e is not None:
                    d[k] = [p.text for p in e.iter('PrereqTech')]
            techs[t] = d
    names = {}
    unl = {}
    regrows = []
    for line in open(REG, encoding='utf-8'):
        f = line.rstrip('\n').split('\t')
        if len(f) < 3 or f[0] == 'kind':
            continue
        regrows.append(f)
        if f[0] == 'tech':
            names[f[1]] = f[2]
        elif len(f) > 7 and f[7]:
            if not (len(f) > 9 and f[9]):
                unl.setdefault(f[7], []).append('%s:%s' % (f[0], f[2]))
    data = (techs, names, unl, regrows)
    pickle.dump(data, open(CACHE, 'wb'))
    return data


techs, names, unl, regrows = load()
for t, d in techs.items():
    d['name'] = names.get(t, t)
    d['x'] = int(d.get('iGridX', 0) or 0)
    d['y'] = int(d.get('iGridY', 0) or 0)
    d['dis'] = d.get('bDisable') == '1'
    d['era'] = d.get('Era', '').replace('C2C_ERA_', '')
byname = {}
for d in techs.values():
    byname.setdefault(d['name'].lower(), d)
succ = {}
for d in techs.values():
    for k, lab in (('AndPreReqs', 'AND'), ('OrPreReqs', 'OR')):
        for p in d.get(k, []):
            succ.setdefault(p, []).append((d['type'], lab))


def nm(t):
    d = techs.get(t)
    return '%s[%s %s/%s%s]' % (d['name'], d['era'][:4], d['x'], d['y'], ' DIS' if d['dis'] else '') if d else t + '?'


def find(a):
    return techs.get(a) or techs.get('TECH_' + a.upper()) or byname.get(a.lower())


cmd, args = sys.argv[1], sys.argv[2:]
if cmd == 's':
    pat = re.compile('|'.join(args), re.I)
    for d in sorted(techs.values(), key=lambda d: d['x']):
        if pat.search(d['name']) or pat.search(d['type']):
            print('%-36s %-32s %-11s x=%3d y=%2d %s' % (d['type'], d['name'], d['era'], d['x'], d['y'], 'DISABLED' if d['dis'] else ''))
elif cmd in ('t', 'u'):
    for a in args:
        d = find(a)
        if not d:
            print('?? ' + a)
            continue
        if cmd == 't':
            print('%s  %s  era=%s x=%d y=%d %s' % (d['type'], d['name'], d['era'], d['x'], d['y'], 'DISABLED' if d['dis'] else ''))
            print('   AND: ' + ', '.join(nm(p) for p in d.get('AndPreReqs', [])))
            print('   OR : ' + ', '.join(nm(p) for p in d.get('OrPreReqs', [])))
            print('   ->  ' + ', '.join('%s(%s)' % (nm(t), k) for t, k in succ.get(d['type'], [])))
        print('   U : ' + '; '.join(unl.get(d['type'], [])))
elif cmd == 'n':
    pat = re.compile('|'.join(args), re.I)
    for f in regrows:
        if pat.search(f[2]) or pat.search(f[1]):
            print('\t'.join(f[:3] + [f[7] if len(f) > 7 else '']))
elif cmd == 'col':
    for d in sorted(techs.values(), key=lambda d: d['y']):
        if d['x'] == int(args[0]) and not d['dis']:
            print('%2d %-32s %s' % (d['y'], d['name'], d['type']))
elif cmd in ('p', 'ps'):
    files = glob.glob(os.path.join(MOD, 'Assets', '**', '*GameText*.xml'), recursive=True) + glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Text', '**', '*.xml'), recursive=True)
    texts = {}
    for f in set(files):
        s = open(f, encoding='utf-8', errors='replace').read()
        for m in re.finditer(r'<Tag>(TXT_KEY_TECH_[A-Z0-9_]+_PEDIA)</Tag>\s*<English>(.*?)</English>', s, re.S):
            texts[m.group(1)] = m.group(2)
    if cmd == 'p':
        for a in args:
            d = find(a)
            k = 'TXT_KEY_' + d['type'] + '_PEDIA'
            print('== %s (%s): %s\n' % (d['name'], d['type'], texts.get(k, '??')[:int(os.environ.get('PL', '900'))]))
    else:
        pat = re.compile('|'.join(args), re.I)
        for k, v in texts.items():
            m = pat.search(v)
            if m:
                t = k[8:-6]
                d = techs.get(t)
                if d and not d['dis']:
                    print('%-34s %-28s x=%3d  ...%s...' % (t, d['name'], d['x'], v[max(0, m.start() - 50):m.end() + 50].replace('\n', ' ')))
