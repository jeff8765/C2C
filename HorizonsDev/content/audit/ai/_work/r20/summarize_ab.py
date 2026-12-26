# Means per engine over the seeds of the r20 uptake runs (U_A .. U_D), from analyse_soak.py's per-run metrics.
#   python -I summarize_ab.py <bench out> <engine tag> ...      e.g. 19b 20 20b 20-rc3a 20-rc3b
# A run counts when its folder r20U<seed>_<tag> holds r20_progress.tsv. Output: one table (engine x metric, mean and n).
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'analyse_soak.py'), encoding='utf-8').read().replace('\nmain()\n', '\n')
ns = {'__file__': os.path.join(HERE, 'analyse_soak.py')}
exec(compile(src, 'analyse_soak.py', 'exec'), ns)
base = sys.argv[1]
KEYS = ('cities_sum', 'pop_sum', 'score_sum', 'hammers_sum', 'built_kind_regular', 'built_kind_regular_hz',
        'built_kind_limited', 'built_kind_limited_hz', 'built_kind_world', 'built_kind_world_hz', 'built_prop',
        'crime_mean', 'disease_mean')
rows = {}
for tag in sys.argv[2:]:
    vals = dict((k, []) for k in KEYS)
    up = []
    seeds = []
    for s in 'ABCD':
        run = 'r20U%s_%s' % (s, tag)
        if not os.path.isfile(os.path.join(base, run, 'r20_progress.tsv')):
            continue
        r = ns['one'](base, run)
        seeds.append(s)
        for k in KEYS:
            vals[k].append(float(r[k]))
        up.append(float(r['uptake_ALL'].split('%')[0]))
    rows[tag] = (seeds, vals, up)
print('metric\t' + '\t'.join('%s (n=%d %s)' % (t, len(rows[t][0]), ''.join(rows[t][0])) for t in sys.argv[2:]))
for k in KEYS:
    print(k + '\t' + '\t'.join('%.1f' % (sum(rows[t][1][k]) / max(1, len(rows[t][1][k]))) for t in sys.argv[2:]))
print('uptake_ALL_pct\t' + '\t'.join('%.2f' % (sum(rows[t][2]) / max(1, len(rows[t][2]))) for t in sys.argv[2:]))
