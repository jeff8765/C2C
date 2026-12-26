"""T3 offline comparison (r14-bench): the engine's dumps of a run against final/ and the plan.

    python -I t3_compare_r14.py <run name>        (dumps in HZ/bench/out/<run>/)
"""
import os
import sys
from collections import Counter

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
MOD = os.path.dirname(HZ)
R14 = os.path.join(HZ, 'content', 'r14')
RUN = sys.argv[1]
D = os.path.join(HZ, 'bench', 'out', RUN)


def tsv(p):
    rows = []
    hdr = None
    for line in open(p, encoding='latin-1'):
        f = line.rstrip('\n').split('\t')
        if hdr is None:
            hdr = f
            continue
        if f and f[0]:
            rows.append(dict(zip(hdr, f)))
    return rows


out = []
fail = []


def check(tag, cond, msg):
    out.append('%s %s %s' % ('OK  ' if cond else 'FAIL', tag, msg))
    if not cond:
        fail.append(tag)


tech = dict((r['type'], r) for r in tsv(os.path.join(D, 'tech_dump.tsv')))
reach = {}
for line in open(os.path.join(D, 'reach.tsv'), encoding='latin-1'):
    a, b = line.rstrip('\n').split('\t')
    reach[a] = int(b)
grid = dict((r['type'], r) for r in tsv(os.path.join(R14, 'weave', 'grid_after.tsv')))
plan = [r for r in tsv(os.path.join(R14, 'TECH_PLAN_R14.tsv')) if r.get('round') == '14']

# 1. every technology's cell = grid_after (x_new, y)
bad = [t for t in grid if t in tech and (int(tech[t]['x']) != int(grid[t]['x_new']) or int(tech[t]['y']) != int(grid[t]['y']))]
miss = [t for t in grid if t not in tech]
check('T-CELL', not bad and not miss, 'engine cells = weave grid_after for %d of %d technologies; differ %d %s; not in engine %d %s' % (
    len(grid) - len(bad) - len(miss), len(grid), len(bad), bad[:5], len(miss), miss[:5]))
# 2. round-14 techs: cell + prerequisites = plan
bc = []
bp = []
for r in plan:
    t = r['type']
    e = tech.get(t)
    if e is None:
        bc.append(t + ' ABSENT')
        continue
    if (int(e['x']), int(e['y'])) != (int(r['x_new']), int(r['y'])):
        bc.append('%s engine %s,%s plan %s,%s' % (t, e['x'], e['y'], r['x_new'], r['y']))
    po = set(r.get('or', '').split())
    pa = set(r.get('and', '').split())
    eo = set(e['or'].split())
    ea = set(e['and'].split())
    if po != eo or pa != ea:
        bp.append('%s OR %s/%s AND %s/%s' % (t, sorted(eo), sorted(po), sorted(ea), sorted(pa)))
check('T-PLAN', not bc and not bp, '112 round-14 technologies: cell = plan for %d, prerequisites = plan for %d; %s %s' % (
    len(plan) - len(bc), len(plan) - len(bp), bc[:4], bp[:4]))
# 3. the required_by edges in the engine's lists
r14t = set(r['type'] for r in plan)
eg = []
n = 0
for r in plan:
    for e in r.get('required_by', '').split():
        tgt, form = (e.split(':', 1) + [''])[:2]
        n += 1
        x = tech.get(tgt)
        if x is None:
            eg.append(tgt + ' ABSENT')
            continue
        lst = x['or'].split() if form.startswith('a=') else x['and'].split()
        if tgt in r14t:
            lst = x['or'].split() + x['and'].split()
        if r['type'] not in lst:
            eg.append('%s lacks %s (%s)' % (tgt, r['type'], form))
        if form.startswith('a='):
            old = form[2:]
            if old in x['or'].split():
                eg.append('%s still has OR %s' % (tgt, old))
check('T-EDGE', not eg, 'required_by edges of the plan in the engine: %d of %d (AND / OR swap as written) %s' % (n - len(eg), n, eg[:5]))
# 4. reachability
en = [t for t, r in tech.items() if r['disabled'] == '0' and t != 'TECH_DUMMY']
un = [t for t in en if reach.get(t, -1) < 0]
un14 = [t for t in r14t if reach.get(t, -1) < 0]
check('T-REACH', not un, 'enabled technologies %d, reached by the info-level fixpoint %d; round-14 reached %d of %d; unreached %s' % (
    len(en), len(en) - len(un), len(r14t) - len(un14), len(r14t), un[:6]))
txtk = [t for t in r14t if t in tech and tech[t]['desc'].startswith('TXT_KEY')]
colon = [t for t in r14t if t in tech and ':' in tech[t]['desc']]
check('T-NAME', not txtk, 'round-14 technologies with a raw TXT_KEY name: %d %s; descriptions with a colon: %d' % (len(txtk), txtk[:4], len(colon)))

# 5. buildings
ref = dict((r['type'], r) for r in tsv(os.path.join(R14, 'bench', 'ref', 'r14_buildings.tsv')))
eng = dict((r['type'], r) for r in tsv(os.path.join(D, 'bld_dump.tsv')))
absent = [t for t in ref if eng.get(t, {}).get('index', '-1') == '-1']
check('B-TYPE', not absent, 'round-14 buildings resolvable by Type: %d of %d %s' % (len(ref) - len(absent), len(ref), absent[:5]))
nobtn = []
btns = Counter()
for t, r in eng.items():
    if r.get('index', '-1') == '-1':
        continue
    b = r['button'].split(',')[0].strip()
    btns[b] += 1
    p = os.path.join(MOD, 'Assets', b.replace('/', os.sep))
    if not b or not os.path.isfile(p):
        nobtn.append('%s %s' % (t, b))
dup = [b for b, c in btns.items() if c > 1]
check('B-BUTTON', not nobtn, 'round-14 buildings whose button file exists under <mod>/Assets: %d of %d; missing %s; shared button paths %d' % (
    len(eng) - len(absent) - len(nobtn), len(eng) - len(absent), nobtn[:5], len(dup)))
bt = [t for t in ref if t in eng and eng[t].get('index') != '-1' and eng[t]['prereq_tech'] != ref[t]['prereq_tech'].replace('-', 'NONE')]
check('B-TECH', not bt, 'prereq tech as written: %d differ %s' % (len(bt), [(t, eng[t]['prereq_tech'], ref[t]['prereq_tech']) for t in bt[:4]]))
# gates
gb = []
ng = 0
for t, r in ref.items():
    if r['gate'] == '-' or t not in eng:
        continue
    ng += 1
    want = dict(x.split('=') for x in r['gate'].split())
    got = dict(x.split('=') for x in eng[t]['gate'].split())
    if any(str(got.get(k)) != v for k, v in want.items()) or got.get('n') not in (str(len(want)), '?'):
        gb.append('%s want %s got %s' % (t, r['gate'], eng[t]['gate']))
check('B-GATE', not gb and ng == 26, 'capstone gates (PrereqAmountBuildings -> getPrereqNumOfBuildings) as written: %d of %d %s' % (ng - len(gb), ng, gb[:3]))
# PrereqOrTerrain
tb = []
nt = 0
for t, r in ref.items():
    if r['or_terrain'] == '-' or t not in eng:
        continue
    nt += 1
    want = sorted(x.split('=')[0] for x in r['or_terrain'].split() if x.split('=')[1] == '1')
    got = sorted(eng[t]['or_terrain'].split()) if eng[t]['or_terrain'] != '-' else []
    if want != got:
        tb.append('%s want %s got %s' % (t, want, got))
jp = [t for t, r in ref.items() if r['batch'] == 'JP' and r['or_terrain'] != '-']
check('B-TERRAIN', not tb, 'PrereqOrTerrain as written: %d of %d buildings (JP: %d: %s) %s' % (nt - len(tb), nt, len(jp),
    ['%s=%s' % (t.replace('BUILDING_HZ_', ''), eng.get(t, {}).get('or_terrain')) for t in jp][:6], tb[:3]))
# ZK -> ZL edge
fa = eng.get('BUILDING_HZ_FILM_ARCHIVE', {})
check('B-ZKZL', fa.get('obsoletes_to') == 'BUILDING_HZ_TELEVISION_ARCHIVE' and 'BUILDING_HZ_TELEVISION_ARCHIVE' in fa.get('replacements', ''),
      'Film Archive -> Television Archive: obsoletes to %s, replacements %s' % (fa.get('obsoletes_to'), fa.get('replacements')))
ob = [t for t, r in ref.items() if t in eng and r['obsoletes_to'] != '-' and eng[t]['obsoletes_to'] != r['obsoletes_to']]
check('B-OBS', not ob, 'ObsoletesToBuilding as written for %d buildings; differ %s' % (sum(1 for r in ref.values() if r['obsoletes_to'] != '-'), ob[:4]))
nm = [t for t in eng if eng[t].get('index') != '-1' and eng[t]['desc'].startswith('TXT_KEY')]
check('B-NAME', not nm, 'round-14 buildings with a raw TXT_KEY name: %d %s' % (len(nm), nm[:4]))
mv = [t for t, r in ref.items() if r['movie'] != '-']
mvok = [t for t in mv if t in eng and eng[t]['movie'] not in ('-', '', '?')]
out.append('INFO movies: %d buildings with a MovieDefineTag; engine getMovie() non-empty for %d (example %s)' % (len(mv), len(mvok),
           [(t, eng[t]['movie']) for t in mvok[:2]]))

# 6. civics
cref = dict((r['type'], r) for r in tsv(os.path.join(R14, 'bench', 'ref', 'r14_civics.tsv')))
ceng = dict((r['type'], r) for r in tsv(os.path.join(D, 'civ_dump.tsv')))
ca = [t for t in cref if t not in ceng]
check('C-TYPE', not ca, 'round-14 civics resolvable: %d of %d %s' % (len(cref) - len(ca), len(cref), ca[:4]))
cb = [t for t in cref if t in ceng and not os.path.isfile(os.path.join(MOD, 'Assets', ceng[t]['button'].split(',')[0].strip().replace('/', os.sep)))]
check('C-BUTTON', not cb, 'round-14 civic button files exist: %d of %d %s' % (len(cref) - len(ca) - len(cb), len(cref) - len(ca), cb[:4]))
co = [t for t in cref if t in ceng and (ceng[t]['option'] != cref[t]['option'] or ceng[t]['tech'] != cref[t]['tech'])]
check('C-PLACE', not co, 'option + tech as written: differ %s' % co[:4])
per = Counter(r['option'] for r in ceng.values())
check('C-21', max(per.values()) <= 21, 'civics per category: max %d; at 21: %s' % (max(per.values()), sorted(k for k, v in per.items() if v == 21)))
# round-14 techs used by buildings / civics: none earlier than live column 40 (r14 grid 46)
low = [(t, eng[t]['prereq_tech'], tech.get(eng[t]['prereq_tech'], {}).get('x')) for t in eng if eng[t].get('index') != '-1'
       and int(tech.get(eng[t]['prereq_tech'], {}).get('x', 999)) < 40]
lowc = [(t, ceng[t]['tech']) for t in cref if t in ceng and int(tech.get(ceng[t]['tech'], {}).get('x', 999)) < 40]
early = sorted(set((eng[t]['prereq_tech'], tech[eng[t]['prereq_tech']]['x']) for t in eng if eng[t].get('index') != '-1' and eng[t]['prereq_tech'] in tech and int(tech[eng[t]['prereq_tech']]['x']) < 46))
out.append('INFO round-14 buildings on technologies at columns 40-45: %s' % early)
out.append('INFO round-14 civics on technologies below column 46: %s' % [(t, ceng[t]['tech'], tech[ceng[t]['tech']]['x']) for t in cref if t in ceng and ceng[t]['tech'] in tech and int(tech[ceng[t]['tech']]['x']) < 46])
check('CUTOFF', not low and not lowc, 'round-14 buildings / civics on a technology before column 40 (decision 7): %d %s / %d %s' % (
    len(low), low[:3], len(lowc), lowc[:3]))
txt = '\n'.join(out) + '\nFAILS: %s\n' % (fail or 'none')
open(os.path.join(R14, 'bench', 'runs', 't3_compare_%s.txt' % RUN), 'w', encoding='ascii', errors='replace').write(txt)
print(txt)
