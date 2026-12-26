"""RZ research probe (read-only): live columns / cost columns of the anchor technologies, era medians, cost rows."""
import io, json, os, sys, statistics
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
cc = {}
for ln in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 1 and p[1].strip():
        cc[p[0]] = float(p[1])
plan = {}
lines = io.open(os.path.join(HZ, 'content', 'r11', 'TECH_PLAN_R11.tsv'), encoding='utf-8').read().splitlines()
h = lines[0].split('\t')
for ln in lines[1:]:
    d = dict(zip(h, ln.split('\t')))
    plan[d['type']] = d
def col(t):
    if t in plan:
        return float(plan[t]['cost_col'])
    return cc.get(t)
anchors = sys.argv[1:]
for t in anchors:
    i = R['techs'].get(t)
    print('%-40s gx=%s era=%s cost_col=%s desc=%s en=%s' % (t, i and i.get('gx'), i and i.get('era'), col(t), i and i.get('desc'), i and i.get('enabled')))
eras = {}
for t, i in R['techs'].items():
    if not i.get('enabled'):
        continue
    c = col(t)
    if c is None:
        continue
    eras.setdefault(i['era'], []).append(c)
for e, v in sorted(eras.items(), key=lambda kv: min(kv[1])):
    print('%-28s n=%4d cost_col min %s median %s max %s' % (e, len(v), min(v), statistics.median(v), max(v)))
