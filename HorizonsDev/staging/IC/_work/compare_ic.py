# -*- coding: ascii -*-
"""What the AI's civic rating sees of the Doctrine civics (batch IC) - ARITHMETIC on the terms of CvPlayerAI::AI_civicValue,
not a game run.

    python compare_ic.py            prints the table and writes compare_IC.txt beside this script

Terms used (engine\\c2c\\Sources\\CvPlayerAI.cpp, read 2026-11-28):
  13150  base           6 x C + iAIWeight x C
  13159  upkeep         - 80 percent of getSingleCivicUpkeep (CvPlayer.cpp 14375-14414: max(0,(P-8) x pop%/100) + max(0,(C-1) x
                        city%/100); CIV4UpkeepInfo LOW 6/20, MEDIUM 12/40, HIGH 24/60, EXTREME 48/80; handicap civic upkeep 100
                        percent assumed, the AI-only handicap and per-era terms left out; minimum 1)
  13170-13178  great generals  (GG x m) / 10 + (dGG x m) / 20, m = 100 - 1000 / (10 + military units); divided by 3 with a war plan
  13532-13536  unit-combat production  2/3 per point, flat
  13546-13549  building production     2/5 per point, flat
  14214-14223  experience in borders   XPB x military units / 200, ONLY with a war plan
  14225  war weariness  - WW x C / 50 (peace) or / 10 (war plan)
  14301-14322  espionage commerce  (c x C / 3) x espionage weight / 500 x commerce weight / 100 (both weights 100 assumed)
  14101-14104  flavours       leader flavour x civic flavour (leader assumed MILITARY 5, ESPIONAGE 2, CULTURE 2, GROWTH 2)
  not counted: iNationalCaptureResistanceModifier (no line in the function)
Empires: "2 cities" = 2 cities of the era's small size with 6 military units; "20 cities" = 20 cities of the era's usual size with
40 military units; "100 cities" for the large-empire upkeep check with 150 units.
"""
import os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
IC = os.path.dirname(HERE)
CIV_FILE = os.path.join(IC, 'Modules', 'Horizons', 'Horizons_IC_CIV4CivicInfos.xml')
UPKEEP = {'UPKEEP_LOW': (6, 20), 'UPKEEP_MEDIUM': (12, 40), 'UPKEEP_HIGH': (24, 60), 'UPKEEP_EXTREME': (48, 80)}
LEADER = {'FLAVOR_MILITARY': 5, 'FLAVOR_ESPIONAGE': 2, 'FLAVOR_CULTURE': 2, 'FLAVOR_GROWTH': 2}
# average city size by the era of the civic's technology: (small empire, normal empire, large empire)
SIZE = {'ANCIENT': (4, 6, 6), 'CLASSICAL': (5, 8, 8), 'MEDIEVAL': (6, 10, 10), 'RENAISSANCE': (8, 14, 14),
        'INDUSTRIAL': (10, 18, 18), 'ATOMIC': (12, 22, 22), 'INFORMATION': (14, 26, 26), 'NANOTECH': (16, 30, 30),
        'TRANSHUMAN': (18, 36, 36), 'STELLAR': (20, 40, 40)}
EMPIRES = (('2 cities', 2, 6, 0), ('20 cities', 20, 40, 1), ('100 cities', 100, 150, 2))
ERA_OF_KEY = {'HEROIC_WARFARE': 'ANCIENT', 'COMBINED_ARMS': 'CLASSICAL', 'CHIVALRIC_WARFARE': 'MEDIEVAL',
              'DRILL_AND_VOLLEY': 'RENAISSANCE', 'MISSION_COMMAND': 'INDUSTRIAL', 'DEEP_OPERATIONS': 'ATOMIC',
              'NETWORKED_FORCES': 'INFORMATION', 'SPACE_CONTROL': 'NANOTECH', 'DETERRENCE_BY_DENIAL': 'TRANSHUMAN',
              'LIGHT_LAG_COMMAND': 'STELLAR'}


def cdiv(a, b):
    """C integer division (toward zero)"""
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q


def ns(t):
    return t.split('}', 1)[1] if '}' in t else t


def read():
    out = []
    for ci in ET.parse(CIV_FILE).getroot().iter():
        if ns(ci.tag) != 'CivicInfo':
            continue
        c = {}
        for ch in ci:
            t = ns(ch.tag)
            kids = list(ch)
            if t == 'CommerceModifiers':
                c[t] = [int(k.text) for k in kids]
            elif kids:
                c[t] = [((k[0].text or '').strip(), int(k[1].text)) for k in kids]
            else:
                c[t] = (ch.text or '').strip()
        out.append(c)
    return out


def upkeep(c, C, P):
    u = c.get('Upkeep')
    if not u:
        return 0
    p, q = UPKEEP[u]
    return max(1, max(0, cdiv((P - 8) * p, 100)) + max(0, cdiv((C - 1) * q, 100)))


def value(c, C, P, units, war):
    """(total, terms) of AI_civicValue for the lines this batch uses"""
    n = lambda k: int(c.get(k, 0) or 0)
    terms = {}
    terms['base'] = 6 * C + n('iAIWeight') * C
    terms['upkeep'] = -cdiv(upkeep(c, C, P) * 80, 100)
    m = 100 - cdiv(1000, 10 + max(1, min(100, units)))
    gg = cdiv(n('iGreatGeneralRateModifier') * m, 10) + cdiv(n('iDomesticGreatGeneralRateModifier') * m, 20)
    terms['GG'] = cdiv(gg, 3) if war else gg
    terms['UCP'] = sum(cdiv(v * 2, 3) for _, v in c.get('UnitCombatProductionModifiers', []))
    terms['BP'] = sum(cdiv(v * 2, 5) for _, v in c.get('BuildingProductionModifiers', []))
    terms['XPB'] = cdiv(n('iExpInBorderModifier') * units, 200) if war else 0
    terms['WW'] = -cdiv(n('iWarWearinessModifier') * C, 10 if war else 50)
    esp = c.get('CommerceModifiers', [0, 0, 0, 0])[3]
    terms['esp'] = cdiv(cdiv(cdiv(esp * C, 3) * 100, 500) * 100, 100)
    terms['flav'] = sum(LEADER.get(f, 0) * v for f, v in c.get('Flavors', []))
    return sum(terms.values()), terms


def main():
    civics = read()
    lines = []
    lines.append('AI rating of the Doctrine civics - ARITHMETIC on CvPlayerAI::AI_civicValue (see the docstring), not a game run.')
    lines.append('Peace = no war plan; war = a war plan (GG / 3, XPB counted, WW x 5). "vs prev" = this rung minus the rung below')
    lines.append('(same empire); default Customary War = 6 x C. Capture resistance is invisible to the AI.')
    lines.append('')
    hdr = '%-21s %-11s %-8s %3s | ' % ('civic', 'era', 'upkeep', 'aiw')
    for lab, C, units, k in EMPIRES:
        hdr += '%-10s %5s %6s %7s %7s | ' % (lab, 'upk', 'peace', 'vsprev', 'war')
    lines.append(hdr)
    prev = {}
    for c in civics:
        key = c['Type'][len('CIVIC_HZ_'):]
        era = ERA_OF_KEY.get(key, '-')
        row = '%-21s %-11s %-8s %3s | ' % (key.title().replace('_', ' ')[:21], era.title(), c.get('Upkeep', '-').replace('UPKEEP_', ''),
                                           c.get('iAIWeight', '0'))
        for lab, C, units, k in EMPIRES:
            size = SIZE.get(era, (3, 4, 4))[k]
            P = C * size
            v, t = value(c, C, P, units, False)
            w, _ = value(c, C, P, units, True)
            d = v - prev[lab] if lab in prev else 0
            row += '%-10s %5d %6d %+7d %7d | ' % ('', -t['upkeep'], v, d, w)
            prev[lab] = v
        lines.append(row)
    lines.append('')
    lines.append('Terms at 20 cities, peace:')
    for c in civics:
        key = c['Type'][len('CIVIC_HZ_'):]
        era = ERA_OF_KEY.get(key, '-')
        size = SIZE.get(era, (3, 4, 4))[1]
        v, t = value(c, 20, 20 * size, 40, False)
        lines.append('  %-21s %s = %d' % (key.title().replace('_', ' ')[:21], ', '.join('%s %d' % kv for kv in t.items() if kv[1]), v))
    lines.append('')
    lines.append('Terms at 2 cities, peace:')
    for c in civics:
        key = c['Type'][len('CIVIC_HZ_'):]
        era = ERA_OF_KEY.get(key, '-')
        size = SIZE.get(era, (3, 4, 4))[0]
        v, t = value(c, 2, 2 * size, 6, False)
        lines.append('  %-21s %s = %d' % (key.title().replace('_', ' ')[:21], ', '.join('%s %d' % kv for kv in t.items() if kv[1]), v))
    out = '\n'.join(lines)
    print(out)
    open(os.path.join(HERE, 'compare_IC.txt'), 'w', encoding='ascii', newline='\n').write(out + '\n')


if __name__ == '__main__':
    main()
