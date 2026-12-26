# Counts building XML tag usage per content origin (core / FutureBuildings / Horizons-rNN-BATCH).
# Output: _work/tag_usage.tsv (tag, n_core, n_fb, n_hz, n_all, sample buildings), _work/buildings_tags.tsv
# (one row per building: Type, origin, file, tags with an effect), _work/schema_tags.txt.
# Read-only on the game. Run: python -I count_tags.py   (from anywhere)
import os, re, sys, csv
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))  # ...\Caveman2Cosmos
ASSETS = os.path.join(MOD, 'Assets')

def strip(t):
    return t.split('}', 1)[1] if '}' in t else t

# batch -> round from integrate.py BATCHES if parsable
def batch_rounds():
    m = {}
    p = os.path.join(MOD, 'HorizonsDev', 'tools', 'integrate.py')
    try:
        src = open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        return m
    # look for lines like  'OU': ... round 3 ...  -- best effort, refined by README if needed
    for mm in re.finditer(r"['\"]([A-Z]{2})['\"]\s*:\s*\(?\s*['\"]?r?(\d+)", src):
        m.setdefault(mm.group(1), int(mm.group(2)))
    return m

TRIVIAL = set(['', '0', 'NONE', '-1', 'false', '0.0'])

def effective(el):
    if len(el):
        # list element: effective if any descendant has non trivial text
        for d in el.iter():
            if d is el:
                continue
            t = (d.text or '').strip()
            if t and t not in TRIVIAL:
                return True
        return False
    t = (el.text or '').strip()
    return t not in TRIVIAL

def origin_of(path):
    rel = os.path.relpath(path, ASSETS).replace('\\', '/')
    if rel.startswith('Modules/Horizons/'):
        b = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(path))
        return 'Horizons', (b.group(1) if b else '??')
    if rel.startswith('Modules/FutureBuildings'):
        return 'FutureBuildings', rel.split('/')[1]
    return 'core', ''

def main():
    files = []
    for root, dirs, fs in os.walk(ASSETS):
        for f in fs:
            if f.lower().endswith('.xml') and 'buildinginfos' in f.lower():
                files.append(os.path.join(root, f))
    files.sort()
    usage = {}  # tag -> {origin: count}
    sample = {}
    rows = []
    seen_types = {}
    for p in files:
        org, batch = origin_of(p)
        try:
            tree = ET.parse(p)
        except Exception as e:
            sys.stderr.write('PARSE FAIL %s %s\n' % (p, e))
            continue
        for bi in tree.getroot().iter():
            if strip(bi.tag) != 'BuildingInfo':
                continue
            typ = None
            tags = []
            for ch in bi:
                t = strip(ch.tag)
                if t == 'Type':
                    typ = (ch.text or '').strip()
                    continue
                if effective(ch):
                    tags.append(t)
            if not typ:
                continue
            key = org if org != 'Horizons' else 'Horizons'
            rows.append((typ, org, batch, os.path.relpath(p, MOD), ' '.join(tags)))
            # a later file may modify an earlier entry (merge); count each (type, origin) once per tag
            for t in tags:
                d = usage.setdefault(t, {})
                s = d.setdefault(key, set())
                s.add(typ)
                if len(sample.setdefault(t, [])) < 3 and typ not in sample[t]:
                    sample[t].append(typ)
    out = os.path.join(HERE, 'tag_usage.tsv')
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['tag', 'n_core', 'n_futurebuildings', 'n_horizons', 'n_all', 'samples'])
        for t in sorted(usage, key=lambda k: -sum(len(v) for v in usage[k].values())):
            d = usage[t]
            nc, nf, nh = len(d.get('core', ())), len(d.get('FutureBuildings', ())), len(d.get('Horizons', ()))
            w.writerow([t, nc, nf, nh, nc + nf + nh, ','.join(sample[t])])
    with open(os.path.join(HERE, 'buildings_tags.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['Type', 'origin', 'batch', 'file', 'tags'])
        for r in rows:
            w.writerow(r)
    # schema tags
    sch = os.path.join(ASSETS, 'XML', 'Schema', 'C2C_CIV4BuildingsSchema.xml')
    names = []
    try:
        txt = open(sch, encoding='utf-8', errors='replace').read()
        names = sorted(set(re.findall(r'<ElementType name="([^"]+)"', txt)))
    except Exception as e:
        sys.stderr.write('schema %s\n' % e)
    with open(os.path.join(HERE, 'schema_tags.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(names))
    print('files', len(files), 'building rows', len(rows), 'tags used', len(usage), 'schema names', len(names))

main()
