"""Live tech tree search for round-11 scouting (read-only).
Sources: live XML (core CIV4TechInfos.xml + Horizons module tech file; parsed with ElementTree, so comments are
ignored), names/positions/enabled from r11\research\save_techs.tsv (the live game dump), unlocks from
r9\names_existing_r9.tsv.
Usage:
  python tt11.py s regex...      techs whose name/type matches (enabled only; add -a for disabled too)
  python tt11.py t NAME_OR_TYPE  detail: prereqs, successors, unlocks
  python tt11.py n regex...      names registry search (all kinds)
  python tt11.py p NAME_OR_TYPE  pedia text
  python tt11.py col X           techs in column X
"""
import sys, re, csv, os, glob
import xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
NS = ''

def strip(tag):
    return tag.split('}')[-1]

def load_xml(path):
    tree = ET.parse(path)
    out = {}
    for ti in tree.getroot().iter():
        if strip(ti.tag) != 'TechInfo':
            continue
        d = {'and': [], 'or': [], 'disable': '0'}
        for ch in ti:
            t = strip(ch.tag)
            if t == 'Type': d['type'] = (ch.text or '').strip()
            elif t == 'bDisable': d['disable'] = (ch.text or '0').strip()
            elif t == 'AndPreReqs': d['and'] = [(p.text or '').strip() for p in ch]
            elif t == 'OrPreReqs': d['or'] = [(p.text or '').strip() for p in ch]
            elif t == 'Civilopedia': d['pedia'] = (ch.text or '').strip()
        if 'type' in d:
            out[d['type']] = d
    return out

techs = load_xml(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'))
for k, v in load_xml(os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')).items():
    if k in techs:
        # merge entry: module values replace given lists
        for f in ('and', 'or'):
            if v[f]: techs[k][f] = v[f]
        if v.get('disable', '0') != '0': techs[k]['disable'] = v['disable']
    else:
        techs[k] = v

live = {}
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r11', 'research', 'save_techs.tsv'), encoding='utf-8'), delimiter='\t'):
    live[r['Type']] = r
for t, r in live.items():
    d = techs.setdefault(t, {'and': [], 'or': [], 'disable': '0', 'type': t})
    d['name'] = r['description'].lstrip('|')
    d['x'] = int(r['iGridX']); d['y'] = int(r['iGridY'])
    d['era'] = r['era'].replace('C2C_ERA_', '')
    d['enabled'] = r['enabled'] == '1'
    d['has'] = r['human_has'] == '1'

succ = {}
for t, d in techs.items():
    for k in ('and', 'or'):
        for p in d[k]:
            succ.setdefault(p, []).append((t, k.upper()))

byname = {}
for t, d in techs.items():
    if 'name' in d:
        byname.setdefault(d['name'].lower(), d)

def find(a):
    return techs.get(a) or techs.get('TECH_' + a.upper()) or byname.get(a.lower())

def nm(t):
    d = techs.get(t)
    if not d or 'name' not in d: return t
    return '%s[%s %s/%s%s]' % (d['name'], d['era'][:4], d['x'], d['y'], '' if d['enabled'] else ' DIS')

def unlocks(t):
    out = []
    f = os.path.join(HZ, 'content', 'r9', 'names_existing_r9.tsv')
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        if r.get('tech') == t and not r.get('dead'):
            out.append('%s:%s' % (r['kind'], r['name']))
    return out

cmd = sys.argv[1]; args = [a for a in sys.argv[2:] if a != '-a']; alld = '-a' in sys.argv
if cmd == 's':
    pat = re.compile('|'.join(args), re.I)
    for t, d in sorted(techs.items(), key=lambda kv: kv[1].get('x', 0)):
        if 'name' not in d: continue
        if not alld and not d['enabled']: continue
        if pat.search(d['name']) or pat.search(t):
            print('%-36s %-32s %-11s x=%3s y=%2s %s' % (t, d['name'], d['era'][:11], d['x'], d['y'], '' if d['enabled'] else 'DIS'))
elif cmd == 't':
    for a in args:
        d = find(a)
        if not d: print('?? ' + a); continue
        t = d['type']
        print('%s  %s  era=%s x=%s y=%s enabled=%s has=%s' % (t, d.get('name'), d.get('era'), d.get('x'), d.get('y'), d.get('enabled'), d.get('has')))
        print('   AND: ' + ', '.join(nm(p) for p in d['and']))
        print('   OR : ' + ', '.join(nm(p) for p in d['or']))
        print('   ->  ' + ', '.join('%s(%s)' % (nm(s), k) for s, k in succ.get(t, [])))
        print('   unlocks: ' + '; '.join(unlocks(t)))
elif cmd == 'n':
    pat = re.compile('|'.join(args), re.I)
    f = os.path.join(HZ, 'content', 'r9', 'names_existing_r9.tsv')
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        if pat.search(r['name'] or '') or pat.search(r['type'] or ''):
            print('%s\t%s\t%s\t%s\t%s' % (r['kind'], r['type'], r['name'], r.get('tech', ''), 'DEAD' if r.get('dead') else ''))
elif cmd == 'p':
    files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*GameText*.xml'), recursive=True) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*Text*.xml'), recursive=True)
    want = []
    for a in args:
        d = find(a)
        if d: want.append(d.get('pedia') or ('TXT_KEY_' + d['type'] + '_PEDIA'))
    L = int(os.environ.get('PL', '700'))
    seen = set()
    for f in sorted(set(files)):
        try: s = open(f, encoding='utf-8', errors='replace').read()
        except Exception: continue
        for k in want:
            i = s.find('<Tag>' + k + '</Tag>')
            if i >= 0 and k not in seen:
                seen.add(k)
                j = s.find('<English>', i); e = s.find('</English>', j)
                print('== %s: %s\n' % (k, re.sub(r'\s+', ' ', s[j + 9:e])[:L]))
elif cmd == 'col':
    for lo in args:
        for t, d in sorted(techs.items(), key=lambda kv: kv[1].get('y', 0)):
            if d.get('x') == int(lo) and d.get('enabled'):
                print('%3s %2s %-32s %s' % (d['x'], d['y'], d['name'], t))
