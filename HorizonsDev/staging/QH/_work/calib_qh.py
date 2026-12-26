# -*- coding: utf-8 -*-
"""calib_qh.py - how rare are the QH triggers?  For the middle column of each QH window, sum the iWeight of every live
trigger (core + MLF-enabled modules, incl. the installed Horizons rounds) whose tech window contains that column.
Buildings, plots, civics, cities and other civs are ignored, so the competing weight is an UPPER bound and the QH share a
LOWER bound of the real share once the QH trigger's own conditions hold.  CvPlayer::doEvents rolls for a new event each
turn with probability iEventChancePerTurn / EVENT_PROBABILITY_ROLL_SIDES of the player's era, then picks one possible
trigger by weight."""
import os, re, sys, json
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']
ERA_CHANCE = {'C2C_ERA_ANCIENT': 7, 'C2C_ERA_CLASSICAL': 8, 'C2C_ERA_MEDIEVAL': 8, 'C2C_ERA_RENAISSANCE': 9,
              'C2C_ERA_INDUSTRIAL': 9, 'C2C_ERA_ATOMIC': 10, 'C2C_ERA_INFORMATION': 10}


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def val(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return None


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def mlf_dirs():
    out = []

    def walk(d):
        mlf = os.path.join(d, 'MLF_CIV4ModularLoadingControls.xml')
        if not os.path.isfile(mlf):
            out.append(d)
            return
        for m in parse(mlf).iter():
            if ln(m) == 'Module' and val(m, 'bLoad') == '1' and val(m, 'Directory'):
                walk(os.path.join(d, val(m, 'Directory')))
    walk(os.path.join(ASSETS, 'Modules'))
    return out


files = [os.path.join(ASSETS, 'XML', 'Events', 'CIV4EventTriggerInfos.xml')]
for d in mlf_dirs():
    for base, ds, fs in os.walk(d):
        files += [os.path.join(base, f) for f in fs if f.lower().endswith('civ4eventtriggerinfos.xml')]
live = []
for f in files:
    for el in parse(f).iter():
        if ln(el) != 'EventTriggerInfo' or not val(el, 'Type'):
            continue
        w = int(val(el, 'iWeight') or 0)
        if w <= 0 or val(el, 'iPercentGamesActive') in (None, '0'):
            continue
        andx = [T[t]['x'] for t in leaves(el, 'AndPreReqs', 'PrereqTech') if t in T]
        orx = [T[t]['x'] for t in leaves(el, 'OrPreReqs', 'PrereqTech') if t in T]
        lo = max(andx + [min(orx)] if orx else andx or [0])
        obs = [T[t]['x'] for t in leaves(el, 'ObsoleteTechs', 'ObsoleteTech') if t in T]
        hi = min(obs or [999])
        cond = [k for k in ('UnitsRequired', 'BuildingsRequired', 'iNumPlotsRequired', 'Civic', 'ReligionsRequired',
                            'bPickReligion', 'bPickCorporation', 'iNumReligions', 'PythonCanDo', 'PythonCanDoCity',
                            'bPickPlayer', 'PrereqEvents', 'iAngry', 'iUnhealthy', 'iMinPopulation')
                if val(el, k) is not None]
        live.append((val(el, 'Type'), w, lo, hi, val(el, 'bRecurring') == '1', cond))
print('live triggers with a positive weight: %d (files: %d)' % (len(live), len(files)))
big = sorted(live, key=lambda x: -x[1])[:25]
print('largest weights:', ', '.join('%s=%d[%s]' % (x[0][13:], x[1], '/'.join(x[5])) for x in big))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'all'
if MODE == 'plain':      # only triggers with no condition beyond techs (a lower bound of the competing weight)
    live = [x for x in live if not x[5]]
elif MODE == 'cap':      # cap the specialised giants (unit / plot multiplied weights) at 100
    live = [(x[0], min(x[1], 100)) + x[2:] for x in live]
qh = parse(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QH_CIV4EventTriggerInfos.xml'))
print('%-22s %-7s %-6s %-9s %-10s %s' % ('QH trigger', 'window', 'weight', 'competing', 'share/roll', 'chance per turn'))
for el in qh.iter():
    if ln(el) != 'EventTriggerInfo':
        continue
    typ = val(el, 'Type')
    w = int(val(el, 'iWeight'))
    lo = max(T[t]['x'] for t in leaves(el, 'AndPreReqs', 'PrereqTech'))
    hi = min(T[t]['x'] for t in leaves(el, 'ObsoleteTechs', 'ObsoleteTech'))
    mid = (lo + hi) // 2
    era = T[max(leaves(el, 'AndPreReqs', 'PrereqTech'), key=lambda t: T[t]['x'])]['era']
    comp = sum(x[1] for x in live if x[0] != typ and x[2] <= mid < x[3])
    share = w / float(w + comp)
    print('%-22s x%d-%d  %-6d %-9d %-10s %.2f percent' % (typ[19:], lo, hi, w, comp, '%.1f%%' % (100 * share),
                                                          ERA_CHANCE.get(era, 8) * share))
