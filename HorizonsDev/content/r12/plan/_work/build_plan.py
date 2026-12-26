"""r12-design: src_*.psv ('|' separated, written by hand) -> ..\*.tsv (tab separated) with computed columns and checks.
python -I build_plan.py
Checks: every TECH_/BUILDING_/UNIT_/IMPROVEMENT_/BUILD_/TERRAIN_/FEATURE_/PROJECT_ token is live or defined by this plan;
no tech of this plan at column <= 26; ASCII only; display names clash-free (namecheck's rule); wonder cost = house rule."""
import os
import re
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
RES = os.path.join(HZ, 'content', 'r12', 'research')
problems = []


def rows(path):
    out = []
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if l:
            out.append(l.split('|'))
    return out


def col1(path, sep='\t', skip=1, idx=0):
    s = set()
    for i, l in enumerate(open(path, encoding='utf-8')):
        if i < skip:
            continue
        p = l.rstrip('\n').split(sep)
        if len(p) > idx:
            s.add(p[idx])
    return s


# ---- live types
tech = {}
for i, l in enumerate(open(os.path.join(HERE, 'tech_grid.tsv'), encoding='utf-8')):
    if i:
        p = l.rstrip('\n').split('\t')
        tech[p[0]] = (int(p[2]), p[6] == '1', p[4])
live = set(tech)
live |= col1(os.path.join(RES, '_work_census', 'cen', 'buildings_all.tsv'))
live |= col1(os.path.join(RES, 'improvements_r12.tsv'))
live |= col1(os.path.join(RES, 'builds_r12.tsv'))
live |= col1(os.path.join(RES, 'terrains_r12.tsv'))
live |= col1(os.path.join(RES, 'features_r12.tsv'))
live |= col1(os.path.join(HERE, 'projects.tsv'))
unit_dump = os.path.join(HERE, 'units_all.txt')
if os.path.exists(unit_dump):
    live |= set(open(unit_dump, encoding='utf-8').read().split())
live |= col1(os.path.join(HERE, 'units_workers.tsv'))

# ---- costs
sys.path.insert(0, HERE)
sys.argv = ['costs.py', '27']
import io
import contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import costs
MED = {'Ancient': 12.45, 'Classical': 7.97, 'Medieval': 6.71, 'Renaissance': 4.07, 'Industrial': 5.63, 'Atomic': 5.24,
       'Information': 3.49, 'Nanotech': 1.64, 'Transhuman': 5.50, 'Stellar': 6.15}

# ---- names
sys.path.insert(0, HERE)


def norm(s):
    s = re.sub(r"[^a-z0-9 ]+", ' ', s.lower())
    s = re.sub(r'\s+', ' ', s).strip()
    return s[4:] if s.startswith('the ') else s


live_names = {}
for i, l in enumerate(open(os.path.join(HERE, 'names_all.tsv'), encoding='utf-8')):
    if i:
        p = l.rstrip('\n').split('\t')
        if len(p) > 1:
            live_names.setdefault(norm(p[1]), p[0])
plan_names = {}


def name(n, where):
    k = norm(n)
    if k in live_names:
        problems.append('NAME CLASH %s: "%s" = %s' % (where, n, live_names[k]))
    if k in plan_names and plan_names[k] != where:
        problems.append('NAME TWICE: "%s" in %s and %s' % (n, plan_names[k], where))
    plan_names[k] = where


# ---- read sources
S = {k: rows(os.path.join(HERE, 'src_%s.psv' % k)) for k in ('works', 'techs', 'wonders', 'markers', 'feeds', 'sol', 'units', 'stories')}
new = set()
for r in S['techs'][1:]:
    new.add(r[2])
    name(r[3], 'techs')
    if int(r[5]) <= 26:
        problems.append('CUT-OFF: %s at column %s' % (r[2], r[5]))
for r in S['wonders'][1:]:
    new.add(r[2])
    name(r[3], 'wonders')
for r in S['markers'][1:]:
    new.add(r[1])
for r in S['units'][1:]:
    if r[1].startswith('UNIT_'):
        new.add(r[1])
        name(r[2], 'units')
for r in S['works'][1:]:
    name(r[0], 'works')
for r in S['sol'][1:]:
    if r[0] in ('stage', 'project', 'handbuild') and 'the LIVE' not in r[4]:
        name(r[3], 'sol')
for r in S['stories'][1:]:
    name(r[3], 'stories')
TOK = re.compile(r'\b(?:TECH|BUILDING|UNIT|IMPROVEMENT|BUILD|TERRAIN|FEATURE|PROJECT)_[A-Z0-9_]+\b')
alltext = '\n'.join('|'.join(r) for k in S for r in S[k])
for t in sorted(set(TOK.findall(alltext))):
    if t in live or t in new:
        continue
    if re.match(r'(IMPROVEMENT|BUILD|FEATURE|PROJECT)_HZ_', t) or t.startswith('BUILDING_HZ_MARK_'):
        continue  # defined by this plan (works, stage features, projects, hand builds)
    problems.append('UNKNOWN TYPE %s' % t)
for t in sorted(set(re.findall(r'\bTECH_[A-Z0-9_]+', alltext))):
    if t in tech and tech[t][1]:
        problems.append('DISABLED TECH %s' % t)
    if t in tech and tech[t][0] <= 26 and t not in ('TECH_MASONRY',):
        problems.append('TECH AT OR BEFORE CUT-OFF used: %s (col %d)' % (t, tech[t][0]))
bad = [c for c in alltext if ord(c) > 126]
if bad:
    problems.append('NON-ASCII characters: %r' % sorted(set(bad)))


def w(fname, head, body):
    with open(os.path.join(OUT, fname), 'w', encoding='ascii', newline='\n') as f:
        f.write('\t'.join(head) + '\n')
        for r in body:
            f.write('\t'.join(str(x) for x in r) + '\n')
    print('%-14s %3d rows' % (fname, len(body)))


def tcol(t, given=None):
    if t in tech:
        return tech[t][0]
    return int(given) if given else -1


# works
w('works.tsv', S['works'][0], S['works'][1:])
# techs: add cost_col, column base, free cells note
head = S['techs'][0][:6] + ['cost_col', 'free_rows_in_that_column_today'] + S['techs'][0][6:]
free = {}
for i, l in enumerate(open(os.path.join(HERE, 'tech_free_cells.tsv'), encoding='utf-8')):
    if i:
        p = l.rstrip('\n').split('\t')
        free[int(p[0])] = p[2]
body = []
for r in S['techs'][1:]:
    x = int(r[5])
    body.append(r[:6] + [costs.cost_col(x), free.get(x, '') or 'FULL: new column or another cell'] + r[6:])
    for dep in re.findall(r'TECH_[A-Z0-9_]+', r[7]):
        if dep in tech and tech[dep][0] <= x:
            problems.append('WEAVE: %s (col %d) cannot require %s (col %d)' % (dep, tech[dep][0], r[2], x))
    for pre in re.findall(r'TECH_[A-Z0-9_]+', r[6]):
        if pre in tech and tech[pre][0] >= x:
            problems.append('PREREQ: %s (col %d) is not left of %s (col %d)' % (pre, tech[pre][0], r[2], x))
w('techs.tsv', head, body)
# wonders: cost + target value
newcol = {r[2]: int(r[5]) for r in S['techs'][1:]}
head = S['wonders'][0][:6] + ['cost_col', 'iCost (house rule)', 'live_cost_same_column', 'era_median_per_1000', 'target_value',
                              'value_factor'] + S['wonders'][0][7:]
body = []
for r in S['wonders'][1:]:
    t = r[4]
    x = tech[t][0] if t in tech else newcol.get(t, -1)
    if x != int(r[5]):
        problems.append('WONDER COLUMN %s: %s is at %d, row says %s' % (r[3], t, x, r[5]))
    c = costs.row(x)
    cost = c[5] if r[1] == 'WW' else c[4]
    era = c[2]
    k = float(r[6])
    liveww = ('%s (median of %s live WW)' % (c[8], c[7])) if c[8] else 'none live'
    body.append(r[:6] + [c[1], cost, liveww, MED.get(era, 0), '%.1f' % (cost / 1000.0 * MED.get(era, 0) * k), r[6]] + r[7:])
w('wonders.tsv', head, body)
w('markers.tsv', S['markers'][0], S['markers'][1:])
w('feeds.tsv', S['feeds'][0], S['feeds'][1:])
w('sol.tsv', S['sol'][0], S['sol'][1:])
w('units.tsv', S['units'][0], S['units'][1:])
# stories: add column and era of the tech
head = S['stories'][0][:5] + ['col'] + S['stories'][0][5:]
body = []
ERA = {'ANCIENT': '01', 'CLASSICAL': '02', 'MEDIEVAL': '03', 'RENAISSANCE': '04', 'INDUSTRIAL': '05', 'ATOMIC': '06', 'INFORMATION': '07'}
newera = {r[2]: r[4] for r in S['techs'][1:]}
for r in S['stories'][1:]:
    t = r[4]
    x = tech[t][0] if t in tech else newcol.get(t, -1)
    era = (tech[t][2].replace('C2C_ERA_', '') if t in tech else newera.get(t, '?'))
    if ERA.get(era) != r[1]:
        problems.append('STORY ERA %s: tech %s is %s, row says %s' % (r[3], t, era, r[1]))
    if x <= 26:
        problems.append('STORY CUT-OFF %s: %s col %d' % (r[3], t, x))
    body.append(['%s' % r[0], r[1], 'EVENTTRIGGER_HZ_KE_E%s_%s' % (r[1], r[2]), r[3], t, x] + r[5:])
w('stories.tsv', ['n', 'era', 'trigger_type'] + head[3:], body)
print('\n%d problems' % len(problems))
for p in problems:
    print('  ' + p)
