"""census_actions.py - read-only: every unit (live XML) with outcome-mission <Actions>, its DefaultUnitAI, UnitAIs,
missions, outcome types, whether the outcome has a Python getAIValue, bKill. Output census_actions.txt."""
import os, re, collections
import xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ROOTS = [os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'census_actions.txt')

def s(t):
    return t.split('}', 1)[-1]

rows = []
for r in ROOTS:
    for d, _, fs in os.walk(r):
        for f in fs:
            if not f.lower().endswith('.xml'):
                continue
            p = os.path.join(d, f)
            try:
                root = ET.parse(p).getroot()
            except Exception:
                continue
            for el in root.iter():
                if s(el.tag) != 'UnitInfo':
                    continue
                kids = {s(c.tag): c for c in el}
                if 'Actions' not in kids:
                    continue
                ty = (kids['Type'].text or '').strip() if 'Type' in kids else '?'
                dai = (kids['DefaultUnitAI'].text or '').strip() if 'DefaultUnitAI' in kids and kids['DefaultUnitAI'].text else ''
                ais = []
                if 'UnitAIs' in kids:
                    for g in kids['UnitAIs'].iter():
                        if s(g.tag) == 'UnitAIType' and g.text:
                            ais.append(g.text.strip())
                acts = []
                for a in kids['Actions']:
                    ak = {s(c.tag): c for c in a}
                    mis = (ak['MissionType'].text or '').strip() if 'MissionType' in ak and ak['MissionType'].text else '?'
                    kill = (ak['bKill'].text or '').strip() if 'bKill' in ak and ak['bKill'].text else 'default(1)'
                    outs = []
                    for o in a.iter():
                        if s(o.tag) == 'Outcome':
                            ok = {s(c.tag): c for c in o}
                            ot = (ok['OutcomeType'].text or '').strip() if 'OutcomeType' in ok and ok['OutcomeType'].text else '?'
                            py = ok.get('Python')
                            pytxt = (py.text or '') if py is not None else ''
                            outs.append('%s%s' % (ot, '[py:AIValue]' if 'getAIValue' in pytxt else ('[py]' if pytxt.strip() else '')))
                    acts.append('%s kill=%s -> %s' % (mis, kill, ','.join(outs)))
                rows.append((('Horizons' in p) or ('Hz' in f) or ('HZ' in ty), ty, dai, ais, acts, os.path.relpath(p, MOD)))
with open(OUT, 'w') as o:
    o.write('units with <Actions>: %d (pack files: %d)\n' % (len(rows), sum(1 for r in rows if r[0])))
    c = collections.Counter(r[2] for r in rows if r[0])
    o.write('pack DefaultUnitAI: %s\n\n' % dict(c))
    for r in sorted(rows, key=lambda x: (not x[0], x[1])):
        o.write('%s %s  default=%s  ais=%s\n    %s\n    %s\n' % ('PACK' if r[0] else 'core', r[1], r[2], ','.join(r[3]), '\n    '.join(r[4]), r[5]))
print(open(OUT).read()[:3000])
