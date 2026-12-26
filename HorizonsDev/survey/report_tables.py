# -*- coding: utf-8 -*-
"""Compact tables for the hand-back report, derived only from the TSVs written by survey.py."""
import io, os, csv
from collections import Counter, defaultdict, OrderedDict

OUT = os.path.dirname(os.path.abspath(__file__))
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'GALACTIC']
EN = {'PREHISTORIC': 'Prehistoric', 'ANCIENT': 'Ancient', 'CLASSICAL': 'Classical', 'MEDIEVAL': 'Medieval', 'RENAISSANCE': 'Renaissance',
      'INDUSTRIAL': 'Industrial', 'ATOMIC': 'Atomic', 'INFORMATION': 'Information', 'NANOTECH': 'Nanotech', 'TRANSHUMAN': 'Transhuman',
      'GALACTIC': 'Stellar', '': '(no PrereqTech)'}


def rd(name):
    with io.open(os.path.join(OUT, name), encoding='utf-8') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        hdr = next(r)
        return [dict(zip(hdr, row)) for row in r]


def pct(vals, q):
    s = sorted(vals)
    if not s:
        return None
    if len(s) == 1:
        return float(s[0])
    pos = (len(s) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


B = rd('buildings_all.tsv')
T = rd('tech_coverage.tsv')
L = []

for b in B:
    b['cost'] = int(b['iCost']) if b['iCost'] else None
    b['build'] = b['Buildable'] == '1'
    b['earth'] = b['EarthBuildable'] == '1'

L.append("TABLE 1 - per era (live buildings, attributed to era of <PrereqTech>)")
L.append("era | enabled techs | WW total | WW great Earth | WW group Earth | WW culture | WW corpHQ/unbuildable | WW space | NW total | NW Earth buildable | NW space | NW unbuildable | REG total | REG Earth buildable | REG space buildable | REG unbuildable | zero-Earth-bldg techs (truly empty) | techs w/o any WW/NW | techs w/o real Earth wonder")
tot = Counter()
for era in [''] + ERAS:
    bs = [b for b in B if b['TechEra'] == era]
    ts = [t for t in T if t['Era'] == era]
    ww = [b for b in bs if b['Class'] == 'WW']
    nw = [b for b in bs if b['Class'] == 'NW']
    rg = [b for b in bs if b['Class'] == 'REG']
    row = OrderedDict()
    row['techs'] = len(ts)
    row['WW'] = len(ww)
    row['WWgreatE'] = sum(1 for b in ww if b['build'] and b['earth'] and b['SubClass'] in ('', 'PUNK'))
    row['WWgroupE'] = sum(1 for b in ww if b['build'] and b['earth'] and b['SubClass'] == 'GROUP')
    row['WWcult'] = sum(1 for b in ww if b['SubClass'] == 'CULTURE')
    row['WWhq'] = sum(1 for b in ww if not b['build'])
    row['WWspace'] = sum(1 for b in ww if b['build'] and not b['earth'] and b['SubClass'] != 'CULTURE')
    row['NW'] = len(nw)
    row['NWearth'] = sum(1 for b in nw if b['build'] and b['earth'])
    row['NWspace'] = sum(1 for b in nw if b['build'] and not b['earth'])
    row['NWnob'] = sum(1 for b in nw if not b['build'])
    row['REG'] = len(rg)
    row['REGearth'] = sum(1 for b in rg if b['build'] and b['earth'])
    row['REGspace'] = sum(1 for b in rg if b['build'] and not b['earth'])
    row['REGnob'] = sum(1 for b in rg if not b['build'])
    zero = [t for t in ts if t['n_earth_buildable_all(REG+WW+NW)'] == '0']
    truly = [t for t in zero if t['TrulyEmpty(no direct or indirect Earth building)'] == '1']
    now = [t for t in ts if t['n_WW'] == '0' and t['n_NW'] == '0']
    noreal = [t for t in ts if int(t['n_WW_earth_buildable_nonCulture']) + int(t['n_NW_earth_buildable']) == 0]
    row['zero'] = len(zero)
    row['truly'] = len(truly)
    row['now'] = len(now)
    row['noreal'] = len(noreal)
    for k, v in row.items():
        tot[k] += v
    L.append("%s | %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %s | %s | %s" % (
        EN[era], row['techs'] if era else '-', row['WW'], row['WWgreatE'], row['WWgroupE'], row['WWcult'], row['WWhq'], row['WWspace'],
        row['NW'], row['NWearth'], row['NWspace'], row['NWnob'], row['REG'], row['REGearth'], row['REGspace'], row['REGnob'],
        ("%d (%d)" % (row['zero'], row['truly'])) if era else '-', row['now'] if era else '-', row['noreal'] if era else '-'))
L.append("TOTAL | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d (%d) | %d | %d" % (
    tot['techs'], tot['WW'], tot['WWgreatE'], tot['WWgroupE'], tot['WWcult'], tot['WWhq'], tot['WWspace'], tot['NW'], tot['NWearth'], tot['NWspace'], tot['NWnob'],
    tot['REG'], tot['REGearth'], tot['REGspace'], tot['REGnob'], tot['zero'], tot['truly'], tot['now'], tot['noreal']))
L.append("check WW: great+group+culture+hq+space = %d vs %d" % (tot['WWgreatE'] + tot['WWgroupE'] + tot['WWcult'] + tot['WWhq'] + tot['WWspace'], tot['WW']))
L.append("")

L.append("TABLE 2 - iCost p25 / median / p75 (live, buildable, Earth) + tech cost")
L.append("era | gridX | tech iCost median | REG | NW | WW great (x6 rule) | WW group | WW culture")
for era in ERAS:
    ts = [t for t in T if t['Era'] == era]
    gx = [int(t['iGridX']) for t in ts]
    tc = [int(t['iCost']) for t in ts]
    bs = [b for b in B if b['TechEra'] == era and b['build'] and b['earth']]

    def q(sel):
        v = [b['cost'] for b in sel]
        if not v:
            return "-"
        return "%.0f / %.0f / %.0f (n=%d)" % (pct(v, .25), pct(v, .5), pct(v, .75), len(v))
    L.append("%s | %d-%d | %.0f | %s | %s | %s | %s | %s" % (
        EN[era], min(gx), max(gx), pct(tc, .5),
        q([b for b in bs if b['Class'] == 'REG']),
        q([b for b in bs if b['Class'] == 'NW']),
        q([b for b in bs if b['Class'] == 'WW' and b['SubClass'] in ('', 'PUNK')]),
        q([b for b in bs if b['Class'] == 'WW' and b['SubClass'] == 'GROUP']),
        q([b for b in bs if b['Class'] == 'WW' and b['SubClass'] == 'CULTURE'])))
L.append("")

L.append("TABLE 3 - zero-Earth-building techs, compact (! = nothing indirect either)")
for era in ERAS:
    ts = [t for t in T if t['Era'] == era and t['n_earth_buildable_all(REG+WW+NW)'] == '0']
    items = []
    for t in sorted(ts, key=lambda t: (int(t['iGridX']), int(t['iGridY']))):
        flag = '!' if t['TrulyEmpty(no direct or indirect Earth building)'] == '1' else ''
        note = []
        if t['FoundsReligion']:
            note.append('religion')
        if int(t['n_gated_via_SpecialBuilding']):
            note.append('special:%s' % t['n_gated_via_SpecialBuilding'])
        if int(t['n_TechTypes_or_GOM_refs(other PrereqTech)']):
            note.append('TechTypes:%s' % t['n_TechTypes_or_GOM_refs(other PrereqTech)'])
        if int(t['n_space_only_buildable']):
            note.append('space:%s' % t['n_space_only_buildable'])
        if int(t['n_not_buildable']):
            note.append('auto:%s' % t['n_not_buildable'])
        items.append("%s%s [x%s%s]" % (flag, t['EnglishName'], t['iGridX'], (' ' + ','.join(note)) if note else ''))
    L.append("%s (%d): %s" % (EN[era], len(ts), "; ".join(items)))
L.append("")

L.append("TABLE 4 - densest / emptiest: enabled techs with the most Earth 'great' WW on one PrereqTech")
top = sorted(T, key=lambda t: -int(t['n_WW_earth_buildable_nonCulture']))[:12]
for t in top:
    L.append("  %s (%s x%s): %s WW  [%s]" % (t['EnglishName'], EN[t['Era']], t['iGridX'], t['n_WW_earth_buildable_nonCulture'], t['WW_names(nonCulture)'][:160]))
L.append("")
L.append("gridX columns (enabled techs) with no Earth great/group WW and no Earth NW on any tech of the column:")
col = defaultdict(lambda: [0, 0, 0, ''])
for t in T:
    x = int(t['iGridX'])
    col[x][0] += 1
    col[x][1] += int(t['n_WW_earth_buildable_nonCulture'])
    col[x][2] += int(t['n_NW_earth_buildable'])
    col[x][3] = EN[t['Era']]
empty_cols = [(x, v) for x, v in sorted(col.items()) if v[1] + v[2] == 0]
L.append("  " + ", ".join("x%d(%s,%d techs)" % (x, v[3][:4], v[0]) for x, v in empty_cols))
nowwcols = [(x, v) for x, v in sorted(col.items()) if v[1] == 0]
L.append("columns with no Earth great/group WW (NW may exist): %d of %d columns: %s" % (len(nowwcols), len(col), ", ".join("x%d" % x for x, v in nowwcols)))

with io.open(os.path.join(OUT, 'report_tables.txt'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(L) + '\n')
print('\n'.join(L))
