"""census.py - read-only census of the live XML (Assets\XML + Assets\Modules) for the r12-aiperf paper:
info counts (techs, buildings, units, promotions, bonuses, event triggers, spawn infos, property manipulators) and the
event-trigger shapes that cost turn time (iWeight -1 = tested every turn for every non-NPC player; plot picking without
bPickCity = whole-map scan; PythonCanDo evaluated after the picking). Parses with ElementTree (comments are dropped by
the parser). Output to census.txt beside the script."""
import os, re, sys, collections
import xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ROOTS = [os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'census.txt')

def strip(tag):
    return tag.split('}', 1)[-1]

def iter_files():
    for r in ROOTS:
        for d, _, fs in os.walk(r):
            for f in fs:
                if f.lower().endswith('.xml'):
                    yield os.path.join(d, f)

INFO = {'TechInfo': 'tech', 'BuildingInfo': 'building', 'UnitInfo': 'unit', 'PromotionInfo': 'promotion',
        'BonusInfo': 'bonus', 'EventTriggerInfo': 'trigger', 'EventInfo': 'event', 'SpawnInfo': 'spawn',
        'CivicInfo': 'civic', 'ProjectInfo': 'project', 'VoteInfo': 'vote', 'OutcomeInfo': 'outcome',
        'PromotionLineInfo': 'promoline', 'BuildInfo': 'build', 'ImprovementInfo': 'improvement'}
counts = collections.Counter()
types = collections.defaultdict(set)
trig = {}
bld = {}
manip_b = 0
src_files = collections.Counter()
for p in iter_files():
    try:
        root = ET.parse(p).getroot()
    except Exception as e:
        continue
    for el in root.iter():
        t = strip(el.tag)
        if t in INFO:
            ty = None
            for ch in el:
                if strip(ch.tag) == 'Type':
                    ty = (ch.text or '').strip()
                    break
            if not ty:
                continue
            types[INFO[t]].add(ty)
            if t == 'EventTriggerInfo':
                d = {}
                for ch in el:
                    d[strip(ch.tag)] = ch
                def txt(k, dflt=''):
                    return (d[k].text or '').strip() if k in d and d[k].text else dflt
                rec = trig.setdefault(ty, {})
                rec['weight'] = txt('iWeight', rec.get('weight', '0'))
                rec['pickcity'] = txt('bPickCity', rec.get('pickcity', '0'))
                rec['plots'] = txt('iNumPlotsRequired', rec.get('plots', '0'))
                rec['py'] = txt('PythonCanDo', rec.get('py', ''))
                rec['units'] = txt('iNumUnits', rec.get('units', '0'))
                rec['unitsglobal'] = txt('iNumUnitsGlobal', rec.get('unitsglobal', '0'))
                rec['file'] = os.path.relpath(p, MOD)
                rec['hz'] = ('HZ' in ty.upper()) or ('Horizons' in p)
            if t == 'BuildingInfo':
                has = any(strip(ch.tag) == 'PropertyManipulators' and len(list(ch)) > 0 for ch in el)
                bld.setdefault(ty, False)
                bld[ty] = bld[ty] or has
with open(OUT, 'w') as o:
    for k in sorted(types):
        o.write('%-12s %6d distinct types\n' % (k, len(types[k])))
    o.write('\nbuildings with PropertyManipulators: %d\n' % sum(1 for v in bld.values() if v))
    w1 = [k for k, r in trig.items() if r['weight'] == '-1']
    o.write('\nevent triggers: %d; weight -1: %d (pack-named: %d)\n' % (len(trig), len(w1), sum(1 for k in w1 if trig[k]['hz'])))
    def b(x):
        return x in ('1', 'true', 'True')
    mapscan = [k for k, r in trig.items() if int(r['plots'] or 0) > 0 and not b(r['pickcity'])]
    o.write('plot-picking triggers without bPickCity (whole-map scan when tested): %d (weight -1 among them: %d)\n' % (
        len(mapscan), sum(1 for k in mapscan if trig[k]['weight'] == '-1')))
    pyafter = [k for k in w1 if trig[k]['py']]
    o.write('weight -1 triggers with PythonCanDo (picked first, Python asked last): %d\n' % len(pyafter))
    pc = [k for k in w1 if b(trig[k]['pickcity'])]
    o.write('weight -1 with bPickCity: %d; with units: %d\n' % (len(pc), sum(1 for k in w1 if int(trig[k]['units'] or 0) > 0)))
    o.write('\nweight -1 triggers (first 400):\n')
    for k in sorted(w1)[:400]:
        r = trig[k]
        o.write('  %s pickcity=%s plots=%s units=%s py=%s  %s\n' % (k, r['pickcity'], r['plots'], r['units'], r['py'], r['file']))
    o.write('\nmap-scan triggers:\n')
    for k in sorted(mapscan):
        r = trig[k]
        o.write('  %s w=%s plots=%s py=%s  %s\n' % (k, r['weight'], r['plots'], r['py'], r['file']))
print(open(OUT).read()[:1500])
