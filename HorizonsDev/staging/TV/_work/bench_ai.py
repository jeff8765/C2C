# -*- coding: ascii -*-
"""What the bench measured for the civics of batch TV (read-only; the numbers behind the iAIWeight changes).

    python bench_ai.py [run]            default run: r7a  (HorizonsDev\\bench\\out\\<run>\\civic_ai.tsv)

civic_ai.tsv = CyPlayer.AI_civicValue of every civic for the bench's test civilization: TWO cities (12 and 8 citizens),
every technology but the capstone, the default civic in every category, at peace (bench\\scenarios\\tapestry_check.py,
g3()). iAIWeight adds weight x cities to that value (CvPlayerAI.cpp:13150), so in this empire one point of weight is
two points of value.

The coordinator's rule of 2026-11-14 for LATE civics (technology of the Information era or later): a civic whose value
is under half the median of its category is raised to that median. "Category" = every civic of the category in the
file, old and new, the default included. Printed per category: the median, and for each TV civic its value, rank,
era and - where the rule applies - the weight that lifts it to the median. Run r7a was measured before the three
bench weights were set (MEASURED_WITH); a later run needs no entry there. For Liquid Democracy and Network Society the
coordinator took a smaller weight than the rule's (FIRST_STEP).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_tv as L

LATE = ('INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'GALACTIC')
TEST_CITIES = 2
# the iAIWeight a civic had when a run was measured, where the staged file of today has another one
MEASURED_WITH = {
    'r7a': {'CIVIC_HZ_LIQUID_DEMOCRACY': 0, 'CIVIC_HZ_NETWORK_SOCIETY': 0, 'CIVIC_HZ_MASS_MOBILIZATION': 0},
}
# the coordinator's decision of 2026-11-14: not the full weight of the rule but a cautious first step, because a weight
# counts per city and the rule's figure comes from a two-city empire
FIRST_STEP = {'CIVIC_HZ_LIQUID_DEMOCRACY': 10, 'CIVIC_HZ_NETWORK_SOCIETY': 8}


def median(v):
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else 'r7a'
    p = os.path.join(L.HZ, 'bench', 'out', run, 'civic_ai.tsv')
    if not os.path.isfile(p):
        print('no file %s' % p)
        return 1
    rows = []
    with open(p, encoding='utf-8') as f:
        head = f.readline().rstrip('\r\n').split('\t')
        for line in f:
            if line.strip():
                rows.append(dict(zip(head, line.rstrip('\r\n').split('\t'))))
    live = L.Live()
    techs = live.techs()
    draft, final = L.plan_techs()
    plan = dict(draft)
    plan.update(final)
    # the civics of this batch, from the staged file
    mine = {}
    root = L.parse(os.path.join(L.TV, 'Modules', 'Horizons', 'Horizons_TV_CIV4CivicInfos.xml'))
    for e in root.iter():
        if L.ln(e) == 'CivicInfo':
            t = L.kidtxt(e, 'Type', '')
            tech = L.kidtxt(e, 'TechPrereq', 'NONE')
            era = techs[tech]['era'].replace('C2C_ERA_', '') if tech in techs else plan.get(tech, '-')
            mine[t] = (era, L.kidtxt(e, 'iAIWeight', '0'))
    by = {}
    for r in rows:
        by.setdefault(r['option'], []).append(r)
    print('run %s: %d civics; one point of iAIWeight = %d points of value in this empire' % (run, len(rows), TEST_CITIES))
    for opt in sorted(by, key=lambda o: [r['option'] for r in rows].index(o)):
        lst = sorted(by[opt], key=lambda r: -int(r['ai_value']))
        if not any(r['type'] in mine for r in lst):
            continue
        vals = [int(r['ai_value']) for r in lst]
        old = [int(r['ai_value']) for r in lst if r['new'] == '0']
        med = median(vals)
        print('')
        print('%s: %d civics, median %s (half %s); median of the %d old ones %s' % (opt.replace('CIVICOPTION_', ''), len(vals), med, med / 2.0,
                                                                              len(old), median(old) if old else '-'))
        for i, r in enumerate(lst):
            if r['type'] not in mine:
                continue
            era, w = mine[r['type']]
            w = int(w)
            w0 = MEASURED_WITH.get(run, {}).get(r['type'], w)
            v = int(r['ai_value'])
            note = ''
            if era in LATE:
                if v < med / 2.0:
                    need = med - v
                    want = w0 + int(round(need / float(TEST_CITIES)))
                    if w == want:
                        how = 'that is what is staged'
                    elif FIRST_STEP.get(r['type']) == w:
                        how = 'staged is the cautious first step %+d (%d in this empire)' % (w, v + (w - w0) * TEST_CITIES)
                    else:
                        how = 'the staged weight DIFFERS'
                    note = 'LATE, under half the median: +%s to reach it = iAIWeight %+d; %s' % (need, want, how)
                else:
                    note = 'late, not under half the median'
            print('   %2d of %2d  %-34s %-12s value %5d  iAIWeight when measured %3d, staged %3d  %s' % (
                i + 1, len(lst), r['type'], era.title(), v, w0, w, note))
    return 0


if __name__ == '__main__':
    sys.exit(main())
