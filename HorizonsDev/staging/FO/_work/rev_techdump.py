"""Read-only: for every FS plan technology print its pedia text, prerequisites and the live buildings on it
(name, class, map categories). Output -> _work/techdump.txt"""
import io, json, os, re, glob
import xml.etree.ElementTree as ET

MOD = 'C:/Users/jeffr/Downloads/Caveman2Cosmos'
HZ = MOD + '/HorizonsDev'
R = json.load(io.open(HZ + '/content/r16/tools/hz_refs_r16.json', encoding='utf-8'))
rows = [l.split('\t') for l in io.open(HZ + '/content/r17/research/thin_techs_r17.tsv', encoding='utf-8').read().splitlines()]
hdr = rows[0]
plan = [dict(zip(hdr, r)) for r in rows[1:] if r[0] == 'FO']

# texts
want = set()
for p in plan:
    want.add('TXT_KEY_' + p['tech'] + '_PEDIA')
    want.add('TXT_KEY_' + p['tech'] + '_QUOTE')
texts = {}
for f in glob.glob(MOD + '/Assets/XML/GameText/**/*.xml', recursive=True):
    try:
        s = io.open(f, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    for m in re.finditer(r'<Tag>(TXT_KEY_TECH_[A-Z0-9_]+)</Tag>\s*<English>(.*?)</English>', s, re.S):
        if m.group(1) in want:
            texts[m.group(1)] = m.group(2)

# tech prereqs from tech xml files
prq = {}
for f in [MOD + '/Assets/XML/Technologies/CIV4TechInfos.xml'] + glob.glob(MOD + '/Assets/Modules/**/*CIV4TechInfos.xml', recursive=True):
    try:
        root = ET.parse(f).getroot()
    except Exception as e:
        continue
    for t in root.iter():
        if t.tag.split('}')[-1] != 'TechInfo':
            continue
        k = {c.tag.split('}')[-1]: c for c in t}
        ty = k.get('Type')
        if ty is None:
            continue
        ors = [x.text for x in k['OrPreReqs']] if 'OrPreReqs' in k else []
        ands = [x.text for x in k['AndPreReqs']] if 'AndPreReqs' in k else []
        prq[ty.text] = (ors, ands)

bytech = {}
for b, r in R['buildings'].items():
    if r.get('live'):
        bytech.setdefault(r.get('tech'), []).append((b, r))

out = []
for p in plan:
    t = p['tech']
    out.append('=' * 100)
    out.append('%s  %s  col %s row %s era %s need %s' % (t, p['name'], p['col'], p['row'], p['era'], p['need']))
    o, a = prq.get(t, ([], []))
    out.append('  OR: %s  AND: %s' % (', '.join('%s(%s)' % (x, R['techs'].get(x, {}).get('desc')) for x in o),
                                       ', '.join('%s(%s)' % (x, R['techs'].get(x, {}).get('desc')) for x in a)))
    req_by = [x for x, (oo, aa) in prq.items() if t in oo or t in aa]
    out.append('  required by: %s' % ', '.join('%s(%s)' % (x, R['techs'].get(x, {}).get('desc')) for x in req_by))
    out.append('  PEDIA: ' + texts.get('TXT_KEY_' + t + '_PEDIA', '-'))
    for b, r in sorted(bytech.get(t, [])):
        out.append('    %-3s %-50s %-40s %s' % (r.get('cls'), b, r.get('name'), ','.join(c.replace('MAPCATEGORY_', '') for c in r.get('cats', []))))
    # neighbours: techs one column either side, same row +-2
    col, row = int(p['col']), int(p['row'])
    nb = [(x, v) for x, v in R['techs'].items() if v.get('enabled', True) and v.get('gx') is not None and abs(v['gx'] - col) <= 1 and abs(v['y'] - row) <= 2 and x != t]
    for x, v in sorted(nb, key=lambda z: (z[1]['gx'], z[1]['y'])):
        bl = bytech.get(x, [])
        out.append('  nb %s %-40s (%s,%s) %d bldgs: %s' % ('', x, v['gx'], v['y'], len(bl), '; '.join('%s %s [%s]' % (r.get('cls'), r.get('name'), ','.join(c.replace('MAPCATEGORY_', '')[:3] for c in r.get('cats', []))) for b, r in bl[:8])))
io.open(HZ + '/content/r17/staging/FO/_work/rev_techdump.txt', 'w', encoding='utf-8').write('\n'.join(out))
print(len(out))
