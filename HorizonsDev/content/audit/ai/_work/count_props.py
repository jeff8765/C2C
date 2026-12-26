# Counts PropertyManipulators sources / Properties in building XML by origin, property and source type, and
# evaluates the live engine's getPropertySourceValue (CvCityAI.cpp live 14934-14991) for a typical source at city value 0.
# Output: _work/property_usage.tsv, _work/property_ai_value.tsv.  Run: python -I count_props.py
import os, re, csv
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')

def strip(t):
    return t.split('}', 1)[1] if '}' in t else t

def origin_of(path):
    rel = os.path.relpath(path, ASSETS).replace('\\', '/')
    if rel.startswith('Modules/Horizons/'):
        return 'Horizons'
    if rel.startswith('Modules/FutureBuildings'):
        return 'FutureBuildings'
    return 'core'

def kids(el, name):
    return [c for c in el if strip(c.tag) == name]

def text(el, name):
    for c in el:
        if strip(c.tag) == name:
            return (c.text or '').strip()
    return ''

usage = {}   # (origin, property, sourcetype) -> [nbuildings, sum amount]
static = {}  # (origin, property) -> [n, sum]
files = []
for root, dirs, fs in os.walk(ASSETS):
    for f in fs:
        if f.lower().endswith('.xml') and 'buildinginfos' in f.lower():
            files.append(os.path.join(root, f))
for p in sorted(files):
    org = origin_of(p)
    try:
        tree = ET.parse(p)
    except Exception:
        continue
    for bi in tree.getroot().iter():
        if strip(bi.tag) != 'BuildingInfo':
            continue
        for pm in kids(bi, 'PropertyManipulators'):
            for src in pm:
                if strip(src.tag) != 'PropertySource':
                    continue
                st = text(src, 'PropertySourceType')
                pr = text(src, 'PropertyType')
                amt = text(src, 'iAmountPerTurn') or text(src, 'iAmount') or '0'
                try:
                    a = int(amt)
                except ValueError:
                    a = 0
                k = (org, pr, st)
                v = usage.setdefault(k, [0, 0])
                v[0] += 1
                v[1] += a
        for pp in kids(bi, 'Properties'):
            for prop in pp.iter():
                if strip(prop.tag) == 'Property':
                    pr = text(prop, 'PropertyType')
                    try:
                        a = int(text(prop, 'iPropertyValue') or '0')
                    except ValueError:
                        a = 0
                    v = static.setdefault((org, pr), [0, 0])
                    v[0] += 1
                    v[1] += a
with open(os.path.join(HERE, 'property_usage.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['origin', 'property', 'kind', 'n_sources', 'sum_amount', 'mean_amount', 'ai_reads_it'])
    for (org, pr, st), (n, s) in sorted(usage.items()):
        w.writerow([org, pr, st, n, s, round(float(s) / n, 1) if n else 0,
                    'yes' if st == 'PROPERTYSOURCE_CONSTANT' else 'NO (buildingPropertiesValue reads CONSTANT only)'])
    for (org, pr), (n, s) in sorted(static.items()):
        w.writerow([org, pr, 'Properties(static)', n, s, round(float(s) / n, 1) if n else 0, 'yes'])

# property infos: AIWeight, range, decay
props = {}
for pf in [os.path.join(ASSETS, 'XML', 'GameInfo', 'CIV4PropertyInfos.xml'),
           os.path.join(ASSETS, 'Modules', 'Horizons', 'Horizons_YP_CIV4PropertyInfos.xml')]:
    tree = ET.parse(pf)
    for pi in tree.getroot().iter():
        if strip(pi.tag) != 'PropertyInfo':
            continue
        t = text(pi, 'Type')
        w_ = int(text(pi, 'iAIWeight') or 0)
        lo = int(text(pi, 'iOperationalRangeMin') or 0)
        hi = int(text(pi, 'iOperationalRangeMax') or 0)
        dec = 0
        for pm in kids(pi, 'PropertyManipulators'):
            for src in pm:
                if text(src, 'PropertySourceType') == 'PROPERTYSOURCE_DECAY':
                    dec = int(text(src, 'iPercent') or 0)
                    break
        props[t] = (w_, lo, hi, dec)

def c_div(a, b):  # C integer division (truncation toward zero)
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q

def ai_value(prop, amount, current=0):
    # buildingPropertiesValue + getPropertySourceValue, city with no other sources, value 'current'
    w_, lo, hi, dec = props[prop]
    rng = hi - lo
    if rng == 0 or amount == 0:
        return 0
    steady = c_div(100 * amount, max(1, dec))
    cur = current
    new = cur + steady
    rc = lambda x: min(max(x, lo), hi)
    cn = c_div((rc(cur) - lo) * 10000, rng)
    nn = c_div((rc(new) - lo) * 10000, rng)
    v = w_ * (nn - cn)
    nast = rng - min(cn, nn) if w_ > 0 else max(cn, nn)
    v = c_div(c_div(v * (c_div(rng, 2) + nast), rng), 100)
    if amount * w_ > 0:
        return max(1, c_div(v, 100))
    return min(-1, c_div(v, 100))

with open(os.path.join(HERE, 'property_ai_value.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['property', 'AIWeight', 'range_min', 'range_max', 'decay_pct', 'value_src_+5', 'value_src_+20', 'value_src_+100', 'value_src_-5', 'value_src_-20', 'value_src_-100'])
    for pr in sorted(props):
        w.writerow([pr] + list(props[pr]) + [ai_value(pr, a) for a in (5, 20, 100, -5, -20, -100)])
print('done', len(usage), len(static), len(props))
