# -*- coding: ascii -*-
"""Decision 14 pairing check (reviewer r11-rev-c, 2026-11-28): every BuildingType a round-11 civic names must be a live
building or a building staged by the civic's PAIRED thread batch, by its exact Type (an unknown name in
BuildingProductionModifiers silently hits another building - ENGINE_FACTS_R7_CIVIC trap 5; other lists drop the line).

    python pairings_r11.py        -> one line per reference, ends with "PAIRINGS: n errors"

Re-run after the thread reviews (RD, RY, RW, RL): thread reviewers may drop or rename DISPLAY names, never Types.
Also checked: the building exists when the civic does (its technology column <= the civic's, new grid), and is not
a World / National Wonder in BuildingHappinessChanges (the AI skips limited wonders, CvPlayerAI.cpp 14484).
"""
import os, io, sys, csv, json
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
R11 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R11))
STAGE = os.path.join(HZ, 'staging')
REFS = os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PAIR = {'IA': 'RD', 'IB': 'RY', 'IC': 'RW', 'IE': 'RL', 'ID': None}   # ID: decided per civic by its technology's thread
LISTS = ('BuildingHappinessChanges', 'BuildingHealthChanges', 'BuildingProductionModifiers', 'BuildingCommerceModifiers')


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def cols():
    out = {}
    for r in tsv(GRID):
        try:
            out[r['type']] = int(r['x_new'])
        except (ValueError, TypeError):
            pass
    for r in tsv(PLAN):
        try:
            out[r['type']] = int(r['x_new'])
        except (ValueError, TypeError):
            pass
    return out


def staged(code):
    out = {}
    if not code:
        return out
    d = os.path.join(STAGE, code, 'Modules', 'Horizons')
    if not os.path.isdir(d):
        return out
    for f in os.listdir(d):
        if f.endswith('_CIV4BuildingInfos.xml') and not f.startswith('zDepend'):
            for e in strip_ns(ET.parse(os.path.join(d, f)).getroot()).iter('BuildingInfo'):
                wonder = (int(e.findtext('iMaxGlobalInstances') or -1) > 0) or (int(e.findtext('iMaxPlayerInstances') or -1) > 0)
                out[e.findtext('Type')] = (e.findtext('PrereqTech'), wonder)
    return out


def all_staged_types():
    out = {}
    for b in os.listdir(STAGE):
        for k in staged(b):
            out.setdefault(k, []).append(b)
    return out


TECH_THREAD = dict((r['type'], r['thread']) for r in tsv(PLAN) if r.get('round') == '11')


def main():
    refs = json.load(io.open(REFS, encoding='utf-8'))['buildings']
    C = cols()
    everywhere = all_staged_types()
    errs = 0
    for civ, thread in sorted(PAIR.items()):
        f = os.path.join(STAGE, civ, 'Modules', 'Horizons', 'Horizons_%s_CIV4CivicInfos.xml' % civ)
        if not os.path.exists(f):
            continue
        for e in strip_ns(ET.parse(f).getroot()).iter('CivicInfo'):
            t, tech = e.findtext('Type'), e.findtext('TechPrereq')
            th = thread if thread else TECH_THREAD.get(tech)     # ID: the thread that owns the civic's technology
            mine = staged(th)
            ccol = C.get(tech)
            for lst in LISTS:
                for x in e.iter(lst):
                    for b in x.iter('BuildingType'):
                        n = b.text
                        if n in refs:
                            live = refs[n]
                            bcol = C.get(live.get('tech'))
                            state = 'live (%s)' % live.get('cls')
                            bad = False
                            if live.get('cls') in ('WW', 'NW') and lst == 'BuildingHappinessChanges':
                                state += ' NOTE: a limited wonder - the AI does not value this line (CvPlayerAI.cpp 14484)'
                        elif n in mine:
                            bt, wonder = mine[n]
                            bcol = C.get(bt)
                            state = 'staged %s on %s' % (th, bt)
                            bad = wonder and lst == 'BuildingHappinessChanges'
                        else:
                            other = everywhere.get(n)
                            state = 'UNKNOWN' + (' (staged by %s, not the paired thread)' % ','.join(other) if other else '')
                            bcol, bad = None, True
                        late = bcol is not None and ccol is not None and bcol > ccol
                        flag = 'ERROR' if (bad or 'UNKNOWN' in state) else ('LATE ' if late else 'ok   ')
                        if flag == 'ERROR':
                            errs += 1
                        print('%s %s %-36s %-26s %-44s %s (building col %s, civic col %s)' % (
                            flag, civ, t, lst.replace('Building', 'B'), n, state, bcol, ccol))
    print('PAIRINGS: %d errors' % errs)
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
