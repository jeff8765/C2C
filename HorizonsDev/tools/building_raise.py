# -*- coding: utf-8 -*-
"""Building raise (2026-12-13, user decision after the balance audit: "buff the weak buildings and keep an eye on the
strong ones but not change them absent a compelling reason").  Raises OUR weak buildings (Horizons + FutureBuildings)
to the core C2C era median of their class; strong buildings are not touched (content/balance/raise/WATCHLIST.md).

    python tools/building_raise.py plan [--force [--revert]]
                                                      value model of the audit over the INSTALLED game ->
                                                      content/balance/raise/raise_plan.json / .tsv (frozen: refuses to
                                                      overwrite without --force; --force alone belongs to an un-raised
                                                      game, --force --revert puts the old plan's "before" values back
                                                      in memory first, for a re-plan on the raised game)
    python tools/building_raise.py apply <root> ...   write the plan into the building files under each root
                                                      (staging, final, content/r14/staging,
                                                      Assets/Modules/FutureBuildings); idempotent: a
                                                      value is written only where the file still holds the plan's
                                                      "before" value; every file is backed up first
                                                      (backups/raise_20261213, FILES.txt)
    python tools/building_raise.py check <root> ...   report planned values that differ from the files

Targets: content/balance/raise/targets.tsv (the audit's fix proposals of 2026-12-12 and 2026-12-13) with rule
  RAISE            FOR-SHOW: own effects scaled up to the core era median of the class (value per 1,000 iCost);
  FIX-NEGATIVE     NET-NEGATIVE: positive pollution / crime / disease sources, static flammability and unhealth halved
                   first (toward zero, at least 1 left), then as RAISE;
  RETIRE-OR-MERGE  FOR-SHOW and DOMINATED: raised like RAISE (the user chose to keep them), then made better than its
                   dominator at something.  For EVERY target: after all are raised, none may stay dominated by any
                   building (audit test, against the raised values of the other targets): one flat yield / commerce
                   is set one point above the dominator's (beat_dominators).
Space-only buildings also keep round 9's caps (R9_CAPS, from tools/validate_r9.py): flat commerce / production,
happiness + health, percent modifiers - a raise never goes above max(cap, the building's own value).
Scaling = tools/wonder_rebalance.py scale(): a building's OWN positive effects times one factor (at most x6; percent
values to multiples of 5 and at most 3 x / +10; happiness / health / trade routes +3 / +3 / +2 at most; food kept <= 50,
worker speed <= 100; per-citizen tags never raised; space-only buildings: no food, percent <= 15 local / 3 global,
trade routes <= +1), the remainder filled with the building's main flat yield one point at a time.  Fill choice
(AI audit, content fix 16: the AI's decisive build call only sees production): production when the building already
has production or is an industrial workplace by name (not for culture / religion buildings); otherwise by advisor as
the wonder tool does (growth food, science research, culture / religion culture, economy / military production).
The value model is the audit's (content/audit/balance/_work/audit_values.py), which extends the wonder model.

Loaded state: every target is defined by ONE entry (no module merge entry or bForceOverwrite touches any of them -
checked by plan), so the defining entry is where the values are written.
"""
import collections
import csv
import io
import json
import os
import re
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
OUT = os.path.join(HZ, 'content', 'balance', 'raise')
AUDIT = os.path.join(HZ, 'content', 'audit', 'balance')
BACKUP = os.path.join(HZ, 'backups', 'raise_20261213')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(AUDIT, '_work'))
import wonder_rebalance as WR      # noqa: E402

RULES = ('RAISE', 'FIX-NEGATIVE', 'RETIRE-OR-MERGE')
BAD_SOURCES = ('PROPERTY_CRIME', 'PROPERTY_DISEASE', 'PROPERTY_AIR_POLLUTION', 'PROPERTY_WATER_POLLUTION')
WORKPLACE = re.compile(r'(WORKS|MILL|FACTORY|FORGE|FOUNDRY|PLANT|WORKSHOP|YARD|REFINER|SMELTER|KILN|MINE|QUARRY|FURNACE|'
                       r'MANUFACTOR|FABRICAT|ASSEMBLY|BENCH|_PIT|OVENS|ARSENAL|DOCK|SAWMILL|TANNERY|BREWERY|DISTILLER|'
                       r'LOOM|PRESS|CASTERS|GALLERY|PATIO|HEAP|STOCKYARD|INDUSTR)')


# ------------------------------------------------------------------------------------------------ plan
def plain_array(tag, vals):
    sub = 'iYield' if tag in WR.ARRAY_Y else 'iCommerce'
    return [(sub, str(v)) for v in vals]


def arr(v):
    if not isinstance(v, list):
        return []
    out = []
    for t, x in v:
        try:
            out.append(int(x))
        except (TypeError, ValueError):
            out.append(0)
    return out


def ival(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def with_state(tg, st):
    t2 = dict(tg)
    for tag, x in st.items():
        t2[tag] = plain_array(tag, x) if isinstance(x, list) else str(x)
    return t2


def fill_choice(t, tg, space):
    adv = tg.get('Advisor', '')
    fill = {'ADVISOR_ECONOMY': ('YieldChanges', 1), 'ADVISOR_GROWTH': ('YieldChanges', 0),
            'ADVISOR_MILITARY': ('YieldChanges', 1), 'ADVISOR_CULTURE': ('CommerceChanges', 2),
            'ADVISOR_RELIGION': ('CommerceChanges', 2), 'ADVISOR_SCIENCE': ('CommerceChanges', 1)}.get(adv, ('CommerceChanges', 0))
    has_prod = (len(arr(tg.get('YieldChanges'))) > 1 and arr(tg.get('YieldChanges'))[1] > 0) or \
        (len(arr(tg.get('YieldModifiers'))) > 1 and arr(tg.get('YieldModifiers'))[1] > 0)
    why = 'advisor'
    if has_prod:
        fill, why = ('YieldChanges', 1), 'has production'
    elif WORKPLACE.search(t) and adv not in ('ADVISOR_CULTURE', 'ADVISOR_RELIGION'):
        fill, why = ('YieldChanges', 1), 'workplace'
    if space and fill == ('YieldChanges', 0):
        fill, why = ('CommerceChanges', 0), 'no food in space'
    return fill, why


# round 9's effect caps for space-only buildings (tools/validate_r9.py CAPS / MULT, R9-E1 / E2 / E3 / E6; applied by
# validate_r11+ as R11-SPACE): era -> (flat commerce, flat production, happiness + health); a raise never pushes a value
# above max(cap, what the building already has)
R9_CAPS = {'Nanotech': (40, 10, 4), 'Transhuman': (60, 15, 5), 'Stellar': (90, 25, 5)}
R9_PCT = {'ordinary': 3, 'national wonder': 8, 'world wonder': 15}
HH_TAGS = ('iHappiness', 'iHealth', 'iAreaHappiness', 'iAreaHealth', 'iGlobalHappiness', 'iGlobalHealth')


def r9_caps(e, cls):
    era = 'Nanotech' if e <= 8 else ('Transhuman' if e == 9 else 'Stellar')
    c, p, hh = R9_CAPS[era]
    if cls == 'world wonder':
        return c * 12, p * 12, hh * 4, era          # the wonder rebalance's 12 x (validate_r9.py effects())
    m = 2 if cls == 'national wonder' else 1
    return c * m, p * m, hh * m, era


def r9_totals(tg, st):
    def get(tag):
        return st[tag] if tag in st else (arr(tg.get(tag)) if tag in WR.ARRAY_Y + WR.ARRAY_C else ival(tg.get(tag)))
    ys = list(get('YieldChanges')) + [0, 0, 0]
    com = sum(x for x in get('CommerceChanges') if x > 0) + max(ys[2], 0)
    prod = max(ys[1], 0)
    hh = sum(max(get(x), 0) for x in HH_TAGS)
    return com, prod, hh


def r9_clamp(tg, st, base, e, cls):
    """bring a scaled state back under round 9's caps (never below the building's own values)"""
    cap_c, cap_p, cap_hh, era = r9_caps(e, cls)
    com0, prod0, hh0 = r9_totals(tg, {})
    for tag in list(st):
        if tag in WR.PERCENT and tag not in WR.GLOBAL_PCT:
            lim = R9_PCT.get(cls, 3)
            if isinstance(st[tag], list):
                st[tag] = [min(v, max(b, lim)) if v > b else v for v, b in zip(st[tag], base.get(tag, st[tag]))]
            elif st[tag] > base.get(tag, 0):
                st[tag] = min(st[tag], max(base.get(tag, 0), lim))
    for _ in range(500):
        com, prod, hh = r9_totals(tg, st)
        moved = False
        if prod > max(cap_p, prod0) and 'YieldChanges' in st and len(st['YieldChanges']) > 1:
            st['YieldChanges'][1] -= 1
            moved = True
        if com > max(cap_c, com0) and 'CommerceChanges' in st:
            cc = st['CommerceChanges']
            b = base.get('CommerceChanges', [])
            k = max(range(len(cc)), key=lambda i: cc[i] - (b[i] if i < len(b) else 0))
            if cc[k] > (b[k] if k < len(b) else 0):
                cc[k] -= 1
                moved = True
        if hh > max(cap_hh, hh0):
            cand = [x for x in HH_TAGS if x in st and st[x] > base.get(x, 0)]
            if cand:
                x = max(cand, key=lambda x: st[x] - base.get(x, 0))
                st[x] -= 1
                moved = True
        if not moved:
            break
    return st


def scale(A, t, tg, e, cls, target):
    """WR.scale() with the audit's value model; returns (state, value, note)"""
    space = 'space' in A.gates(tg)

    def val(st):
        return sum(A.value_parts(with_state(tg, st), e, cls).values())
    base = {}
    for tag in WR.ARRAY_Y + WR.ARRAY_C:
        if tag in tg and tag not in WR.NO_SCALE and isinstance(tg[tag], list):
            base[tag] = arr(tg[tag])
    for tag in WR.SCALAR:
        if ival(tg.get(tag)):
            base[tag] = ival(tg.get(tag))

    def build(f):
        st = {}
        for tag, x in base.items():
            if isinstance(x, list):
                y = []
                for v in x:
                    if v > 0:
                        nv = v * f
                        nv = WR.round_pct(nv) if tag in WR.PERCENT else int(round(nv))
                        nv = max(v, nv)
                        if tag in WR.PERCENT:
                            nv = min(nv, max(3 * v, v + 10))
                        if space and tag in WR.PERCENT:
                            nv = min(nv, max(v, 3 if tag in WR.GLOBAL_PCT else 15))
                        if space and tag == 'YieldChanges' and len(y) == 0:
                            nv = v
                        y.append(nv)
                    else:
                        y.append(v)
                st[tag] = y
            else:
                if x > 0:
                    nv = x * f
                    nv = WR.round_pct(nv) if tag in WR.PERCENT else int(round(nv))
                    nv = max(x, nv)
                    if tag in WR.COARSE_CAP:
                        nv = min(nv, x + WR.COARSE_CAP[tag])
                    if tag in WR.PERCENT:
                        nv = min(nv, max(3 * x, x + 10))
                    if tag in WR.HARD_CAP:
                        nv = min(nv, max(x, WR.HARD_CAP[tag]))
                    if space:
                        if tag in WR.PERCENT:
                            nv = min(nv, max(x, 3 if tag in WR.GLOBAL_PCT else 15))
                        if tag == 'iTradeRoutes':
                            nv = min(nv, max(x, 1))
                        if tag in ('iGlobalTradeRoutes', 'iFoodKept'):
                            nv = x
                    st[tag] = nv
                else:
                    st[tag] = x
        if space:
            st = r9_clamp(tg, json.loads(json.dumps(st)), base, e, cls)
        return st
    note = []
    if any((v > 0) if not isinstance(v, list) else any(y > 0 for y in v) for v in base.values()):
        lo, hi = 1.0, WR.MAX_K
        for _ in range(24):
            mid = (lo + hi) / 2.0
            if val(build(mid)) >= target:
                hi = mid
            else:
                lo = mid
        st = build(hi)
        if val(st) < target:
            note.append('own effects capped at x%.0f' % WR.MAX_K)
    else:
        st = {}
        note.append('no scalable effect')
    fill, why = fill_choice(t, tg, space)
    order = [fill]
    if space:               # under round 9's caps: production, then research / gold
        adv_c = ('CommerceChanges', 1) if tg.get('Advisor') == 'ADVISOR_SCIENCE' else ('CommerceChanges', 0)
        for f in (('YieldChanges', 1), adv_c, ('CommerceChanges', 0), ('CommerceChanges', 1)):
            if f not in order:
                order.append(f)
    used = collections.Counter()
    v = val(st)
    step = 1
    n = 0
    capped = False
    while v < target and n < 2000:
        placed = False
        for tag, i in order:
            a = list(st.get(tag, base.get(tag, arr(tg.get(tag)))))
            while len(a) <= i:
                a.append(0)
            a[i] += step
            st2 = dict(st)
            st2[tag] = a
            if space:
                cap_c, cap_p, cap_hh, era = r9_caps(e, cls)
                com0, prod0, hh0 = r9_totals(tg, {})
                com, prod, hh = r9_totals(tg, st2)
                if (tag, i) == ('YieldChanges', 1) and prod > max(cap_p, prod0):
                    continue
                if tag == 'CommerceChanges' and com > max(cap_c, com0):
                    continue
            st = st2
            used[(tag, i)] += step
            placed = True
            break
        if not placed:
            if step > 1:
                step = 1
                continue
            capped = True
            break
        n += step
        v = val(st)
        if n >= 20:              # late eras: bigger steps once 20 points did not reach the target
            step = max(1, n // 10)
    if used:
        note.append('filled ' + ', '.join('+%d %s[%d]' % (k, tag, i) for (tag, i), k in used.items()) + ' (%s)' % why)
    if capped:
        note.append('at round 9 caps (%s): %.0f %% of the target' % (r9_caps(e, cls)[3], 100.0 * v / max(target, 1e-9)))
    return st, v, '; '.join(note), fill


def fix_negative(tg):
    """halve the bad sources (toward zero, at least 1 left): returns (new tags, prop edits, scalar edits)"""
    t2 = dict(tg)
    pedits = []
    pm = tg.get('PropertyManipulators')
    if isinstance(pm, list):
        new = []
        for typ, body in pm:
            if typ == 'PropertySource' and isinstance(body, list):
                dd = dict((a, b) for a, b in body)
                p, a = dd.get('PropertyType'), dd.get('iAmountPerTurn')
                if p in BAD_SOURCES and isinstance(a, str) and ival(a) > 1 and \
                        dd.get('PropertySourceType') == 'PROPERTYSOURCE_CONSTANT':
                    na = (ival(a) + 1) // 2
                    pedits.append(dict(tag='PropertyManipulators', prop=p, old=ival(a), new=na))
                    body = [(k, (str(na) if k == 'iAmountPerTurn' else v)) for k, v in body]
            new.append((typ, body))
        t2['PropertyManipulators'] = new
    pr = tg.get('Properties')
    if isinstance(pr, list):
        new = []
        for typ, body in pr:
            dd = dict(body) if isinstance(body, list) else {}
            if dd.get('PropertyType') == 'PROPERTY_FLAMMABILITY' and ival(dd.get('iPropertyValue')) > 1:
                na = (ival(dd['iPropertyValue']) + 1) // 2
                pedits.append(dict(tag='Properties', prop='PROPERTY_FLAMMABILITY', old=ival(dd['iPropertyValue']), new=na))
                body = [(k, (str(na) if k == 'iPropertyValue' else v)) for k, v in body]
            new.append((typ, body))
        t2['Properties'] = new
    sedits = []
    h = ival(tg.get('iHealth'))
    if h < -1:
        nh = -((-h + 1) // 2)
        t2['iHealth'] = str(nh)
        sedits.append(dict(tag='iHealth', old=h, new=nh))
    return t2, pedits, sedits


def edits_of(tg0, st):
    out = []
    for tag, x in st.items():
        old = arr(tg0.get(tag)) if tag in WR.ARRAY_Y + WR.ARRAY_C else ival(tg0.get(tag))
        if x != old:
            out.append(dict(tag=tag, old=old, new=x))
    return out


def dominated(A, r, rows_by_cls):
    """the audit's DOMINATED test for one (edited) row against every building of its class; the dominator or None"""
    pos = A.fine_benefits(r['tg'], A.BAD_PROPS_SEEN)
    req = set(x for _, x in r['tg'].get('PrereqInCityBuildings', []) or []) | \
        set(x for _, x in r['tg'].get('PrereqOrBuildings', []) or [])
    mine_rep = set(x for _, x in r['tg'].get('ReplacementBuildings', []) or [])
    gs = A.gate_items(r['tg'])
    space = 'space' in r['gates']
    for o in rows_by_cls[r['cls']]:
        if o is r or o['type'] == r['type'] or o['x'] > r['x'] or o['icost'] > r['icost'] or o['x'] < 0 or o['xr']:
            continue
        if 'gi' not in o:
            o['gi'] = A.gate_items(o['tg'])
        if ('space' in o['gates']) != space or not (o['gi'] <= gs):
            continue
        if o['type'] in mine_rep or o['type'] in req or \
                r['type'] in set(x for _, x in o['tg'].get('PrereqInCityBuildings', []) or []):
            continue
        if all(o['pos'].get(k, 0.0) >= v - 1e-9 for k, v in pos.items()) and o['v'] >= r['v'] - 1e-6 and \
                (o['v'] > r['v'] + 1e-6 or o['icost'] < r['icost'] or o['x'] < r['x']):
            return o
    return None


def revert_in_memory(A, g, rows, old_plans):
    """put a plan's "before" values back into the loaded entries (the installed game may already hold the raised
    values), so that a re-plan starts from the original buildings"""
    by = {r['type']: r for r in rows}
    for p in old_plans:
        tg = g.b[p['type']]['tags']
        for ed in p['edits']:
            if 'prop' in ed:
                outer, num = (('PropertyManipulators', 'iAmountPerTurn') if ed['tag'] == 'PropertyManipulators'
                              else ('Properties', 'iPropertyValue'))
                new = []
                done = False
                for typ, body in tg.get(outer, []):
                    dd = dict((k, v) for k, v in body) if isinstance(body, list) else {}
                    if not done and dd.get('PropertyType') == ed['prop'] and ival(dd.get(num)) == ed['new']:
                        body = [(k, (str(ed['old']) if k == num else v)) for k, v in body]
                        done = True
                    new.append((typ, body))
                tg[outer] = new
            elif isinstance(ed['old'], list):
                if any(ed['old']):
                    tg[ed['tag']] = plain_array(ed['tag'], ed['old'])
                else:
                    tg.pop(ed['tag'], None)
            elif ed['old']:
                tg[ed['tag']] = str(ed['old'])
            else:
                tg.pop(ed['tag'], None)
        r = by[p['type']]
        r['tg'] = tg
        r['parts'] = A.value_parts(tg, r['e'], r['cls'])
        r['v'] = sum(r['parts'].values())
        r['per1000'] = 1000.0 * r['v'] / r['icost']


def beat_dominators(A, r, tg, st, e, cls, fill, target, rows_by_cls):
    """raise one flat yield / commerce until no building dominates the raised building (the audit's test); a note"""
    dom_note = ''
    for _ in range(40):
        r2 = dict(r)
        r2['tg'] = with_state(tg, st)
        r2['parts'] = A.value_parts(r2['tg'], e, cls)
        r2['v'] = sum(r2['parts'].values())
        o = dominated(A, r2, rows_by_cls)
        if o is None:
            return dom_note
        # one point above the dominator at one flat yield / commerce, the cheapest such step in value: first the
        # yields / commerce the building already has (and its fill yield), a new one only when that costs more than
        # 30 % of the target value; never a new espionage; round 9's caps for space-only buildings
        best = None
        for own_only in (True, False):
            for tag, n_ in (('YieldChanges', 3), ('CommerceChanges', 4)):
                for i in range(n_):
                    if 'space' in A.gates(tg) and tag == 'YieldChanges' and i == 0:
                        continue
                    a = list(st.get(tag, arr(tg.get(tag))))
                    while len(a) <= i:
                        a.append(0)
                    own = a[i] > 0 or (tag, i) == fill
                    if own_only and not own:
                        continue
                    need = int(o['pos'].get('%s[%d]' % (tag, i), 0)) + 1
                    if need <= a[i] or (not own and (tag, i) == ('CommerceChanges', 3)):
                        continue
                    a[i] = need
                    st2 = dict(st)
                    st2[tag] = a
                    if 'space' in A.gates(tg):
                        cap_c, cap_p, cap_hh, era = r9_caps(e, cls)
                        c0, p0, h0 = r9_totals(tg, {})
                        c1, p1, h1 = r9_totals(tg, st2)
                        if c1 > max(cap_c, c0) or p1 > max(cap_p, p0):
                            continue
                    dv = sum(A.value_parts(with_state(tg, st2), e, cls).values()) - r2['v']
                    if best is None or dv < best[0]:
                        best = (dv, tag, i, a)
            if best is not None and best[0] <= 0.3 * max(target, 1e-6):
                break
        if best is None:
            return 'STILL DOMINATED by %s' % o['type']
        st[best[1]] = best[3]
        dom_note = 'beats %s at %s[%d]' % (o['type'], best[1], best[2])
    return 'STILL DOMINATED'


def plan(force=False, revert=False):
    pj = os.path.join(OUT, 'raise_plan.json')
    if os.path.isfile(pj) and not force:
        print('content/balance/raise/raise_plan.json exists (frozen plan); plan --force only against an un-raised game, '
              'or plan --force --revert (the old plan\'s "before" values are put back in memory first)')
        return 1
    import audit_values as A
    targets = collections.OrderedDict()
    with io.open(os.path.join(OUT, 'targets.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            if row['rule'] in RULES:
                targets[row['type']] = row
    g, rows = A.run()
    if revert:
        revert_in_memory(A, g, rows, json.load(io.open(pj, encoding='utf-8')))
    A.flag(rows)
    by = {r['type']: r for r in rows}
    for t in targets:
        rec = g.b[t]
        if rec['merges'] or rec['force']:
            raise SystemExit('%s has module merge entries - the plan would have to write there' % t)
    rows_by_cls = collections.defaultdict(list)
    for r in rows:
        if r['cls'] in ('ordinary', 'national wonder', 'world wonder') and r['icost'] > 0 and '_CULTURE_' not in r['type']:
            rows_by_cls[r['cls']].append(r)
            if 'pos' not in r:
                r['pos'] = A.fine_benefits(r['tg'], A.BAD_PROPS_SEEN)
    t0 = time.time()
    work = collections.OrderedDict()
    # phase 1: every target raised on its own
    for t, prow in targets.items():
        r = by[t]
        tg0 = dict(r['tg'])
        e, cls = r['e'], r['cls']
        target = r['p50'] * r['icost'] / 1000.0
        tg = tg0
        pedits, sedits = [], []
        if prow['rule'] == 'FIX-NEGATIVE':
            tg, pedits, sedits = fix_negative(tg0)
        st, v, note, fill = scale(A, t, tg, e, cls, target)
        work[t] = dict(r=r, rule=prow['rule'], tg0=tg0, tg=tg, st=st, note=note, fill=fill, target=target, e=e, cls=cls,
                       pedits=pedits, sedits=sedits, v0=r['v'], per0=r['per1000'], p50=r['p50'],
                       dom0=r.get('dominated_by', ''), dom_note='')
    # phase 2: no raised building may stay dominated - compared with the RAISED versions of the other targets, until
    # nothing moves (at most 4 rounds)
    for _ in range(4):
        for w in work.values():
            r = w['r']
            r['tg'] = with_state(w['tg'], w['st'])
            r['parts'] = A.value_parts(r['tg'], w['e'], w['cls'])
            r['v'] = sum(r['parts'].values())
            r['pos'] = A.fine_benefits(r['tg'], A.BAD_PROPS_SEEN)
        moved = False
        for t, w in work.items():
            before = json.dumps(w['st'], sort_keys=True)
            note = beat_dominators(A, w['r'], w['tg'], w['st'], w['e'], w['cls'], w['fill'], w['target'], rows_by_cls)
            if note:
                w['dom_note'] = note
            if json.dumps(w['st'], sort_keys=True) != before:
                moved = True
        if not moved:
            break
    plans = []
    for t, w in work.items():
        r, tg0, st = w['r'], w['tg0'], w['st']
        v = sum(A.value_parts(with_state(w['tg'], st), w['e'], w['cls']).values())
        edits = w['pedits'] + [x for x in w['sedits'] if not any(y['tag'] == x['tag'] for y in edits_of(tg0, st))] + \
            edits_of(tg0, st)
        seen = set()
        uniq = []
        for ed in edits:            # an iHealth both halved and scaled: one edit from the original value
            k = (ed['tag'], ed.get('prop'))
            if k in seen:
                continue
            seen.add(k)
            uniq.append(ed)
        rel = os.path.relpath(g.b[t]['file'], os.path.join(MOD, 'Assets')).replace('\\', '/')
        plans.append(dict(type=t, name=r['name'], rule=w['rule'], origin=r['origin'], file=rel, cls=w['cls'],
                          era=A.ERA_SHORT[w['e']], icost=r['icost'], v_before=round(w['v0'], 2),
                          target=round(w['target'], 2), v_after=round(v, 2), per1000_before=round(w['per0'], 2),
                          per1000_after=round(1000.0 * v / r['icost'], 2), peer_median=round(w['p50'], 2),
                          dominated_before=w['dom0'], note='; '.join(x for x in (w['note'], w['dom_note']) if x),
                          edits=uniq))
    os.makedirs(OUT, exist_ok=True)
    json.dump(plans, io.open(pj, 'w', encoding='utf-8'), indent=1)
    lines = ['type\tname\trule\torigin\tclass\tera\ticost\tvalue_before\ttarget\tvalue_after\tper1000_before\t'
             'per1000_after\tpeer_median\tdominated_before\tnote\tedits']
    for p in plans:
        lines.append('\t'.join(str(x) for x in (
            p['type'], p['name'], p['rule'], p['origin'], p['cls'], p['era'], p['icost'], p['v_before'], p['target'],
            p['v_after'], p['per1000_before'], p['per1000_after'], p['peer_median'], p['dominated_before'], p['note'],
            '; '.join(('%s(%s) %s->%s' % (x['tag'], x['prop'], x['old'], x['new'])) if 'prop' in x else
                      ('%s %s->%s' % (x['tag'], x['old'], x['new'])) for x in p['edits']))))
    io.open(os.path.join(OUT, 'raise_plan.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    c = collections.Counter(p['rule'] for p in plans)
    print('plan: %d buildings (%s), %d values, %.0f s' % (len(plans), dict(c), sum(len(p['edits']) for p in plans),
                                                         time.time() - t0))
    still = [p['type'] for p in plans if 'STILL DOMINATED' in p['note']]
    if still:
        print('still dominated: %s' % still)
    return 0


# ------------------------------------------------------------------------------------------------ writing
def prop_edit(block, ed, mode):
    """one PropertySource amount (PropertyManipulators) or one static Property value (Properties) inside a block"""
    if ed['tag'] == 'PropertyManipulators':
        outer, inner, num = 'PropertyManipulators', 'PropertySource', 'iAmountPerTurn'
    else:
        outer, inner, num = 'Properties', 'Property', 'iPropertyValue'
    m = re.search(r'<%s>(.*?)</%s>' % (outer, outer), block, re.S)
    if not m:
        return block, 'missing %s' % outer
    for s in re.finditer(r'<%s>(.*?)</%s>' % (inner, inner), m.group(1), re.S):
        body = s.group(1)
        if not re.search(r'<PropertyType>\s*%s\s*</PropertyType>' % ed['prop'], body):
            continue
        n = re.search(r'<%s>\s*(-?\d+)\s*</%s>' % (num, num), body)
        if not n:
            continue
        cur = int(n.group(1))
        if cur == ed['new']:
            return block, None
        if cur != ed['old']:
            continue
        if mode != 'apply':
            return block, '%s(%s): %s (plan %s)' % (ed['tag'], ed['prop'], cur, ed['new'])
        a = m.start(1) + s.start(1) + n.start(1)
        b = m.start(1) + s.start(1) + n.end(1)
        return block[:a] + str(ed['new']) + block[b:], 'changed'
    return block, '%s(%s): plan expects %s, not found' % (ed['tag'], ed['prop'], ed['old'])


def apply_file(path, by_type, order, mode):
    s = io.open(path, encoding='utf-8', newline='').read()
    changed = 0
    problems = []
    pos = 0
    out = []
    for m in re.finditer(r'<BuildingInfo>(.*?)</BuildingInfo>', s, re.S):
        tm = re.search(r'<Type>(.*?)</Type>', m.group(1))
        t = tm.group(1).strip() if tm else ''
        p = by_type.get(t)
        if p is None or '<iCost>' not in m.group(1):
            continue
        block = m.group(1)
        rest = []
        for ed in p['edits']:
            if 'prop' in ed:
                block, res = prop_edit(block, ed, mode)
                if res == 'changed':
                    changed += 1
                elif res:
                    problems.append('%s %s' % (t, res))
            else:
                rest.append(ed)
        if rest:
            # the wonder tool's writer (schema order, indentation, "before" check) on this one block
            fake = '<BuildingInfo>' + block + '</BuildingInfo>'
            tmp = path + '.raise_tmp'
            io.open(tmp, 'w', encoding='utf-8', newline='').write(fake)
            n, pr = WR.apply_file(tmp, {t: dict(edits=rest)}, order, mode)
            block2 = io.open(tmp, encoding='utf-8', newline='').read()
            os.remove(tmp)
            if mode == 'apply' and n:
                block = block2[len('<BuildingInfo>'):-len('</BuildingInfo>')]
                changed += n
            problems += pr
        out.append(s[pos:m.start(1)])
        out.append(block)
        pos = m.end(1)
    out.append(s[pos:])
    new = ''.join(out)
    if mode == 'apply' and new != s:
        backup(path)
        io.open(path, 'w', encoding='utf-8', newline='').write(new)
    return changed, problems


def backup(path):
    rel = os.path.relpath(path, MOD).replace('\\', '/')
    dst = os.path.join(BACKUP, *rel.split('/'))
    if os.path.exists(dst):
        return                       # the first backup is the original
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(path, dst)
    with io.open(os.path.join(BACKUP, 'FILES.txt'), 'a', encoding='utf-8') as f:
        f.write('%s\t%s\n' % (rel, time.strftime('%Y-%m-%d %H:%M:%S')))


def run_apply(roots, mode):
    plans = json.load(io.open(os.path.join(OUT, 'raise_plan.json'), encoding='utf-8'))
    by = {p['type']: p for p in plans}
    order = WR.schema_order()
    total = 0
    probs = []
    seen = set()
    for root in roots:
        root = os.path.abspath(root)
        for f in WR.building_files(root):
            s = io.open(f, encoding='utf-8', errors='replace').read()
            here = [t for t in by if ('<Type>%s</Type>' % t) in s]
            if not here:
                continue
            n, pr = apply_file(f, by, order, mode)
            total += n
            probs += ['%s: %s' % (os.path.relpath(f, root), x) for x in pr]
            seen.update(here)
    print('%s: %d values written; %d of %d planned buildings found under the roots' % (mode, total, len(seen), len(by)))
    for x in probs[:80]:
        print('  ' + x)
    if len(probs) > 80:
        print('  ... %d more' % (len(probs) - 80))
    bad = [x for x in probs if 'plan expects' in x or 'schema' in x or 'anchor' in x or 'missing' in x]
    return 1 if (bad if mode == 'apply' else probs) else 0


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'plan':
        sys.exit(plan('--force' in sys.argv, '--revert' in sys.argv))
    elif cmd in ('apply', 'check'):
        sys.exit(run_apply(sys.argv[2:], cmd))
    else:
        print(__doc__)
