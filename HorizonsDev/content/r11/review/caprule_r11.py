"""The round-11 capstone rule (DECISIONS_R11 23) for the batches' own verifiers - one definition, read-only.

    investment(batch, capstone_type) = own iCost + sum(stated iNumBuildingNeeded x that building's iCost)
    target(investment, era_value)    = 1.5 x investment x era_value / 1000   (era_value: content\\balance\\
                                       era_targets.tsv core_median, as tools\\capstone_plan.py reads it)
    ok(value, target)                = within 5 percent

The prerequisite buildings are looked up in the batch's own staged BuildingInfos, then in every other staged batch
of the round-11 registry (bForceNoPrereqScaling 1 on every capstone: the stated count is the count on every map).
"""
import glob
import io
import os
import re
import xml.etree.ElementTree as ET

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TOL = 0.05
_COST = {}
_PRE = {}


def _load():
    if _COST:
        return
    for p in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', 'Horizons', 'Horizons_*_CIV4BuildingInfos.xml')):
        s = re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8').read(), flags=re.S)
        try:
            root = ET.fromstring(s.encode('utf-8'))
        except ET.ParseError:
            continue
        for b in root.iter():
            if b.tag.split('}')[-1] != 'BuildingInfo':
                continue
            k = dict((c.tag.split('}')[-1], c) for c in b)
            t = (k.get('Type').text or '').strip() if k.get('Type') is not None else ''
            if not t or k.get('iCost') is None:
                continue
            _COST.setdefault(t, int(k['iCost'].text))
            pre = []
            if k.get('PrereqAmountBuildings') is not None:
                for pb in k['PrereqAmountBuildings']:
                    pk = dict((c.tag.split('}')[-1], c) for c in pb)
                    pre.append((pk['BuildingType'].text.strip(), int(pk['iNumBuildingNeeded'].text)))
            _PRE.setdefault(t, pre)


def investment(capstone_type):
    _load()
    return _COST[capstone_type] + sum(n * _COST[b] for b, n in _PRE[capstone_type])


def target(inv, era_value):
    return 1.5 * inv * era_value / 1000.0


def ok(value, tgt):
    return abs(value / tgt - 1.0) <= TOL


def describe(capstone_type):
    _load()
    return '%d own + %s' % (_COST[capstone_type], ' + '.join('%d x %d' % (n, _COST[b]) for b, n in _PRE[capstone_type]))
