# -*- coding: ascii -*-
"""Batch verifier (ZL / ZM): every plan row of the batch's F code present (by display name, or named in RENAMED with a
reason), on the plan's technology (or a MOVED one), every tech home live, enabled, not bGlobal, live column >= 40;
texts: Pedia 90-160 words, Strategy without digits.
    python verify_zl.py ZL F4      /     python verify_zl.py ZM F5"""
import io, os, re, sys, json, importlib.util
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HZ = os.path.dirname(os.path.dirname(R14))
MOD = os.path.dirname(HZ)
b, f = sys.argv[1], sys.argv[2]
gen = os.path.join(R14, 'staging', b, '_work', 'gen_%s.py' % b.lower())
spec = importlib.util.spec_from_file_location('gen_' + b.lower(), gen)
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)
R = json.load(io.open(os.path.join(R14, 'tools', 'hz_refs_r14.json'), encoding='utf-8'))
RENAMED = getattr(G, 'RENAMED', {})      # plan name -> (our name, why)
MOVED = getattr(G, 'MOVED', {})          # our key -> why
DROPPED = getattr(G, 'DROPPED', {})      # plan name -> why (reviewer r14-rev-f: plan rows removed for cause)


def global_techs():
    out = set()
    for root in (os.path.join(MOD, 'Assets', 'XML', 'Technologies'), os.path.join(MOD, 'Assets', 'Modules')):
        for dp, dn, fn in os.walk(root):
            for x in fn:
                if x.endswith('TechInfos.xml'):
                    s = io.open(os.path.join(dp, x), encoding='utf-8', errors='replace').read()
                    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
                    for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', s, re.S):
                        body = m.group(1)
                        t = re.search(r'<Type>(.*?)</Type>', body)
                        if t and re.search(r'<bGlobal>1</bGlobal>', body):
                            out.add(t.group(1).strip())
    return out


GLOB = global_techs()
rows = [l.split('\t') for l in io.open(os.path.join(R14, 'plan', 'infill_r14.tsv'), encoding='utf-8').read().splitlines()[1:]]
rows = [r for r in rows if r and r[0] == f]
by_name = dict((e['name'], e) for e in G.SPEC)
err = 0
for r in rows:
    name, tech = r[4], r[1]
    e = by_name.get(name)
    if e is None and name in RENAMED:
        e = by_name.get(RENAMED[name][0])
    if e is None and name in DROPPED:
        print('dropped plan row %s: %s' % (name, DROPPED[name])); continue
    if e is None:
        print('MISSING plan row %s (%s)' % (name, tech)); err += 1; continue
    if e['tech'] != tech and e['key'] not in MOVED:
        print('TECH %s: plan %s, ours %s' % (name, tech, e['tech'])); err += 1
for e in G.SPEC:
    t = R['techs'].get(e['tech'])
    if not t or not t.get('enabled'):
        print('DEAD tech %s for %s' % (e['tech'], e['key'])); err += 1; continue
    if (t.get('gx') or 0) < 40:
        print('EARLY %s col %s' % (e['key'], t.get('gx'))); err += 1
    if e['tech'] in GLOB:
        print('GLOBAL tech %s for %s' % (e['tech'], e['key'])); err += 1
    n = len(e['pedia'].split())
    if not 90 <= n <= 160:
        print('PEDIA %s %d words' % (e['key'], n)); err += 1
    if re.search(r'\d', e['strategy']):
        print('STRATEGY digits %s' % e['key']); err += 1
    if e.get('obs'):
        o = R['techs'].get(e['obs'][0])
        if not o or (o.get('gx') or 0) <= (t.get('gx') or 0):
            print('OBSOLETE tech not later: %s' % e['key']); err += 1
print('%s: %d plan rows, %d buildings, %d bGlobal techs known; VERIFY ERRORS %d' % (b, len(rows), len(G.SPEC), len(GLOB), err))
sys.exit(1 if err else 0)
