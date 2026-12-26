# -*- coding: ascii -*-
"""compare_IA.txt / compare_IA.md: each Family civic beside the live civics of its era (new grid) that carry the same
kind of lines (growth, health, happiness, great people, percent anger, building happiness), with the rough AI estimate
of verify_ia.ai_estimate for an empire of that era (at the happiness cap / with happiness to spare). Read-only.

    python compare_ia.py

Live civics: core CIV4CivicInfos.xml + every installed module civic file (live_ia.civics(); only the lines live_ia
reads - maintenance, specialists and unit lines of the live civics are left out, so their estimate is a lower bound).
The era of a live civic is the era of its technology's column on the new grid (content\\r11\\weave\\grid_after.tsv)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_ia
import verify_ia as V

FAMILY_LINES = ('iPopulationgrowthratepercentage', 'iExtraHealth', 'iCivicHappiness', 'iGreatPeopleRateModifier',
                'iCivicPercentAnger', 'BuildingHappinessChanges')
SHORT = {'iPopulationgrowthratepercentage': 'GR', 'iExtraHealth': 'HE', 'iCivicHappiness': 'H',
         'iGreatPeopleRateModifier': 'GP', 'iCivicPercentAnger': 'ANG', 'YieldModifiers': 'Y', 'CommerceModifiers': 'C',
         'BuildingHappinessChanges': 'BH', 'iAIWeight': 'AIW', 'iTradeRoutes': 'routes', 'iLargestCityHappiness': 'LCH',
         'iDistanceMaintenanceModifier': 'DM', 'iNumCitiesMaintenanceModifier': 'CM', 'iWorkerSpeedModifier': 'workers'}


def fmt(fx):
    out = []
    for k, v in fx.items():
        if k == 'BuildingHappinessChanges':
            out.append('BH %+d on %d' % (sum(n for _, n in v), len(v)))
        elif isinstance(v, tuple):
            out.append('%s %s' % (SHORT.get(k, k), '/'.join(str(x) for x in v)))
        elif k in SHORT:
            out.append('%s %+d' % (SHORT[k], v))
    return '; '.join(out)


def as_civic(fx, upkeep):
    """live_ia fx dict -> the dict form verify_ia.ai_estimate reads"""
    c = {}
    for k, v in fx.items():
        c[k] = v if isinstance(v, (tuple, list)) else str(v)
    if upkeep not in ('-', 'NONE', ''):
        c['Upkeep'] = 'UPKEEP_' + upkeep
    return c


def main():
    mine = V.read_civics()
    live = [c for c in live_ia.civics() if c['option'] != V.OPTION]
    txt = V.read_text()
    out = ['Batch IA - each Family civic beside the live civics of its era that use the same kind of lines',
           'Columns: new grid. AI = verify_ia.ai_estimate for an empire of the era (cities x size: %s), "cap" = every city at'
           % ', '.join('%s %dx%d' % (e[:4], a, b) for e, (a, b) in V.MODEL.items()),
           'its happiness limit, "spare" = happiness to spare. GR = food to grow (negative = faster), HE health, H happy, GP',
           'great people percent, ANG percent anger, C commerce percent G/R/C/E, Y yield percent F/P/C, BH building happiness.',
           'Live civics: only the lines live_ia reads (a lower bound for those with maintenance / specialist / unit lines).', '']
    md = ['# Batch IA - Family civics beside their era\'s live neighbours', '',
          'Written by `_work\\compare_ia.py`. New-grid columns; AI = rough estimate (verify_ia.ai_estimate) for an empire '
          'of the era, cities at their happiness cap / with happiness to spare. Live rows: civics of the same era that use '
          'growth, health, happiness, great people, percent anger or building happiness (the Family levers).', '']
    for c in mine:
        t = c['Type']
        if t == 'CIVIC_HZ_KIN_BAND':
            out.append('== Kin Band (default): no effect. Live defaults of the other categories are penalties (ENGINE_FACTS_R7_CIVIC 3).')
            out.append('')
            continue
        col = live_ia.col(c['TechPrereq']) or int(live_ia.plan()[c['TechPrereq']]['x_new'])
        era = live_ia.era_of_col(col)
        name = txt.get(c['Description'])
        fx = dict((k, v) for k, v in c.items() if k not in V.IDENTITY and k not in ('iAnarchyLength', 'Upkeep', 'Flavors'))
        for k in list(fx):
            if isinstance(fx[k], str):
                fx[k] = int(fx[k])
        head = '%-28s x%-4d %-12s upkeep %-7s AI %6.0f / %5.0f   %s' % (
            name, col, era, c.get('Upkeep', '-').replace('UPKEEP_', ''), V.ai_estimate(c, era, True),
            V.ai_estimate(c, era, False), fmt(fx))
        out.append('=' * 150)
        out.append('NEW ' + head)
        md += ['## %s (%s, column %d)' % (name, era.title(), col), '',
               '| | x | civic | category | upkeep | lines | AI cap / spare |', '|---|---|---|---|---|---|---|',
               '| **new** | %d | **%s** | Family | %s | %s | %.0f / %.0f |' % (
                   col, name, c.get('Upkeep', '-').replace('UPKEEP_', '').title(), fmt(fx),
                   V.ai_estimate(c, era, True), V.ai_estimate(c, era, False))]
        rows = [l for l in live if l['era'] == era and any(k in l['fx'] for k in FAMILY_LINES)]
        rows.sort(key=lambda l: (l['col'] or 0, l['type']))
        best = {}
        for l in rows:
            lc = as_civic(l['fx'], l['upkeep'])
            a1, a2 = V.ai_estimate(lc, era, True), V.ai_estimate(lc, era, False)
            out.append('    x%-4s %-36s %-26s %-7s AI %6.0f / %5.0f   %s' % (
                l['col'], l['type'].replace('CIVIC_', ''), l['option'].replace('CIVICOPTION_', ''), l['upkeep'], a1, a2,
                fmt(l['fx'])))
            md.append('| %s | %s | %s | %s | %s | %s | %.0f / %.0f |' % (
                'pack' if l['src'] != 'core' else 'core', l['col'], l['type'].replace('CIVIC_', '').replace('_', ' ').title(),
                l['option'].replace('CIVICOPTION_', '').title(), l['upkeep'].title(), fmt(l['fx']), a1, a2))
            for k in ('iPopulationgrowthratepercentage', 'iCivicPercentAnger'):
                if k in l['fx']:
                    best[k] = min(best.get(k, 0), l['fx'][k])
            for k in ('iExtraHealth', 'iCivicHappiness', 'iGreatPeopleRateModifier'):
                if k in l['fx']:
                    best[k] = max(best.get(k, 0), l['fx'][k])
        ext = ', '.join('%s %+d' % (SHORT[k], v) for k, v in sorted(best.items()))
        out.append('    era extremes among these live civics: %s' % ext)
        md += ['', 'Era extremes among these live civics: %s.' % ext, '']
        out.append('')
    open(os.path.join(HERE, 'compare_IA.txt'), 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(out) + '\n')
    open(os.path.join(HERE, 'compare_IA.md'), 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(md) + '\n')
    print('written: compare_IA.txt (%d lines), compare_IA.md (%d lines)' % (len(out), len(md)))


if __name__ == '__main__':
    main()
