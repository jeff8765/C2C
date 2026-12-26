"""Own verifier of a round-17 batch (AUTHOR_BRIEF_R17 step 5):
  * every plan row of the batch has at least `need` staged items homed on it (PrereqTech = the plan technology);
  * every staged item's PrereqTech is a plan technology of the batch, and it has no TechTypes / other tech gates;
  * every item has its three texts, art define, and (World and National Wonders) a splash row in the art requests.
python -B verify_ft.py            (batch taken from the folder name; exit 1 on any failure)"""
import csv
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.dirname(HERE)
BATCH = os.path.basename(STAGE)
R17 = os.path.normpath(os.path.join(STAGE, '..', '..'))
PLAN = os.path.join(R17, 'research', 'thin_techs_r17.tsv')
NS = re.compile(r'^\{[^}]*\}')


def strip(t):
    return NS.sub('', t)


def load(path):
    root = ET.parse(path).getroot()
    for e in root.iter():
        e.tag = strip(e.tag)
    return root


def main():
    bad = []
    plan = {}
    with io.open(PLAN, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['batch'] == BATCH:
                plan[r['tech']] = int(r['need'])
    bx = os.path.join(STAGE, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH)
    ax = os.path.join(STAGE, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Building.xml' % BATCH)
    tx = os.path.join(STAGE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH)
    art = os.path.join(HERE, 'art_%s.tsv' % BATCH)
    tags = set(e.findtext('Tag') for e in load(tx).iter('TEXT'))
    arts = set(e.findtext('Type') for e in load(ax).iter('BuildingArtInfo'))
    with io.open(art, encoding='ascii') as f:
        arows = list(csv.DictReader(f, delimiter='\t'))
    homed = dict((t, 0) for t in plan)
    kinds = {}
    n = 0
    for b in load(bx).iter('BuildingInfo'):
        n += 1
        t = b.findtext('Type')
        pre = b.findtext('PrereqTech')
        if pre not in plan:
            bad.append('%s: PrereqTech %s is not a plan technology of %s' % (t, pre, BATCH))
        else:
            homed[pre] += 1
        if b.find('TechTypes') is not None and len(list(b.find('TechTypes'))):
            bad.append('%s: has TechTypes' % t)
        for k in ('Description', 'Civilopedia', 'Strategy'):
            if b.findtext(k) not in tags:
                bad.append('%s: text %s missing' % (t, b.findtext(k)))
        if b.findtext('ArtDefineTag') not in arts:
            bad.append('%s: art define missing' % t)
        ww = (b.findtext('iMaxGlobalInstances') or '-1') not in ('-1', '0')
        nw = (b.findtext('iMaxPlayerInstances') or '-1') not in ('-1', '0')
        kind = 'WW' if ww else 'NW' if nw else 'REG'
        kinds[kind] = kinds.get(kind, 0) + 1
        name = t[len('BUILDING_'):].lower()
        mine = [r for r in arows if name in r['id'].lower()]
        if not any(r['kind'] == 'icon' for r in mine):
            bad.append('%s: no button request' % t)
        if (kind in ('WW', 'NW')) != any(r['kind'] == 'splash' for r in mine):  # r17-rev3: NW splash too
            bad.append('%s: splash request wrong for %s' % (t, kind))
    for t, need in sorted(plan.items()):
        if homed[t] < need:
            bad.append('plan row %s: %d homed, need %d' % (t, homed[t], need))
    print('verify %s: %d plan rows, %d items (%s), need %d, homed rows met %d' % (
        BATCH, len(plan), n, ', '.join('%s %d' % kv for kv in sorted(kinds.items())), sum(plan.values()),
        sum(1 for t in plan if homed[t] >= plan[t])))
    for x in bad:
        print('FAIL', x)
    print('VERIFY: %s' % ('OK' if not bad else '%d failure(s)' % len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
