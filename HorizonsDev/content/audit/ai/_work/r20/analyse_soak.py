# Offline analysis of the r20 A/B soak runs (scenario r20_soak.py). Usage:
#   python -I analyse_soak.py <bench out folder> <run> [<run> ...]
# Run names carry the engine and seed, e.g. s19b_m1 / s20_m1. Output: a table per run on stdout and r20\soak_summary.tsv
# (appended rows: run, metric, value). Metrics:
#   progress at the last scan: AIs, cities, population, technologies, score, hammers (sums over AIs; means per AI)
#   built: (civ, building) pairs first seen after the start scan, by origin and kind; property-control pairs (prop=1)
#   uptake: of the pairs some city of the civ could build at a could-scan, the share built by the end (T6 style), by origin
#   properties: mean crime and disease per city at the last scan (population-weighted)
import os, sys, csv, collections

def rd(p):
    with open(p, encoding='utf-8', errors='replace') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def one(base, run):
    d = os.path.join(base, run)
    prog = rd(os.path.join(d, 'r20_progress.tsv'))
    built = rd(os.path.join(d, 'r20_built.tsv'))
    could = rd(os.path.join(d, 'r20_could.tsv'))
    props = rd(os.path.join(d, 'r20_props.tsv'))
    t0 = min(int(r['turn']) for r in prog)
    tN = max(int(r['turn']) for r in prog)
    last = list(dict((r['player'], r) for r in prog if int(r['turn']) == tN).values())   # the end scan can repeat the last row
    out = collections.OrderedDict()
    out['turns'] = tN - t0
    out['AIs'] = len(last)
    for k in ('cities', 'pop', 'techs', 'score', 'hammers'):
        out[k + '_sum'] = sum(int(r[k]) for r in last)
        out[k + '_mean'] = round(out[k + '_sum'] / max(1, len(last)), 1)
    new = [r for r in built if int(r['first_turn']) > t0]
    for o in ('core', 'FutureBuildings', 'Horizons'):
        out['built_' + o] = len([r for r in new if r['origin'] == o])
    for kd in ('regular', 'limited', 'world'):
        out['built_kind_' + kd] = len([r for r in new if r['kind'] == kd])
        out['built_kind_%s_hz' % kd] = len([r for r in new if r['kind'] == kd and r['origin'] == 'Horizons'])
    out['built_prop'] = len([r for r in new if r['prop'] == '1'])
    bset = set((r['player'], r['building']) for r in built)
    for o in ('core', 'FutureBuildings', 'Horizons', 'ALL'):
        c = [r for r in could if (o == 'ALL' or r['origin'] == o)]
        b = [r for r in c if (r['player'], r['building']) in bset]
        out['uptake_%s' % o] = '%.1f%% (%d/%d)' % (100.0 * len(b) / max(1, len(c)), len(b), len(c))
    lp = [r for r in props if int(r['turn']) == tN]
    lp = lp[:len(lp) // 2] if len(lp) % 2 == 0 and lp[:len(lp) // 2] == lp[len(lp) // 2:] else lp
    for k in ('crime', 'disease'):
        vals = [(int(r['pop']), int(r[k])) for r in lp if r[k] not in ('', None)]
        w = sum(p for p, v in vals)
        out[k + '_mean'] = round(sum(p * v for p, v in vals) / max(1, w), 1)
    return out

def main():
    base = sys.argv[1]
    runs = sys.argv[2:]
    rows = []
    allk = None
    res = {}
    for r in runs:
        try:
            res[r] = one(base, r)
            allk = list(res[r].keys())
        except Exception as e:
            print('!!', r, e)
    if not allk:
        return
    print('metric\t' + '\t'.join(runs))
    for k in allk:
        print(k + '\t' + '\t'.join(str(res.get(r, {}).get(k, '')) for r in runs))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soak_summary.tsv'), 'a', encoding='utf-8') as f:
        for r in runs:
            for k, v in res.get(r, {}).items():
                f.write('%s\t%s\t%s\n' % (r, k, v))

main()
