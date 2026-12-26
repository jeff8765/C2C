"""Round 11: one capstone rule for all thirty threads (DECISIONS_R11 23).

For each BUILDING_HZ_CAPSTONE_<THREAD> of the round's thread batches (read from the STAGED XML):
    investment = own iCost + sum(stated iNumBuildingNeeded x iCost of that building)     (PrereqAmountBuildings)
    target     = 1.5 x investment x the era's core World Wonder value per 1,000 hammers / 1000
    value      = tools\\wonder_rebalance.py value(k, era_index)       (the model capstone_plan.py uses)
The era value per 1,000 hammers is capstone_plan.py's table: content\\balance\\era_targets.tsv column core_median
(read the way capstone_plan.plan() reads it); FACTOR = capstone_plan.FACTOR (1.5).  The capstone's era is its
technology's era: TECH_PLAN_R11.tsv for a round-11 technology (STELLAR = C2C_ERA_GALACTIC), the installed game's
TechInfos (wonder_rebalance.load_game) for a live one.  Both tools are imported read-only.

    python content\\r11\\review\\capstones_r11.py            table + a proposed set of values for each capstone
                                                            whose value is not within 5 percent of its target
    python content\\r11\\review\\capstones_r11.py --tsv      also write content\\r11\\review\\CAPSTONES_R11.tsv

Proposal: the capstone's own STRENGTHENING lines (GlobalBuildingExtraCommerces, cap 5 per commerce per building) are
scaled first, proportionally; only if they cannot reach the target alone are its other effect lines scaled too
(wonder_rebalance's caps); then single steps on the same lines until the value is within 2 percent where possible.
It prints values only - the generator is changed by hand (the generator line is named).
Checks also: bForceNoPrereqScaling 1, no ObsoleteTech, the coastal requirement (bWater / iMinAreaSize) shown.
"""
import glob
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as W  # noqa: E402  (read-only)
import capstone_plan as CP  # noqa: E402  (read-only: FACTOR)

TOL = 0.05


def era_values():
    """capstone_plan.plan()'s table: era -> core World Wonder value per 1,000 hammers"""
    tg = {}
    for l in io.open(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
        p = l.split('\t')
        tg[p[0]] = float(p[2])
    return tg


def threads():
    out = []
    for l in io.open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t')
        if len(c) > 2 and c[1] == 'thread' and not c[3].startswith('dropped'):
            out.append((c[0], c[2].replace('the ', '').strip().upper()))
    return out


def plan_eras():
    d = {}
    for l in io.open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t')
        if len(c) > 4:
            era = 'C2C_ERA_' + ('GALACTIC' if c[3] == 'STELLAR' else c[3])
            d[c[1]] = (era, c[4])
    return d


def strip_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def staged_buildings():
    """Type -> kids of every BuildingInfo in the round-11 staged batches"""
    out = {}
    codes = []
    for l in io.open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]:
        c = l.split('\t')
        if c and c[0]:
            codes.append(c[0])
    for b in codes:
        for p in glob.glob(os.path.join(HZ, 'staging', b, 'Modules', '**', '*BuildingInfos.xml'), recursive=True):
            root = ET.fromstring(strip_comments(io.open(p, encoding='utf-8').read()).encode('utf-8'))
            for e in root.iter():
                if W.local(e.tag) == 'BuildingInfo':
                    k = W.kids(e)
                    t = W.text(k.get('Type'))
                    if t and not os.path.basename(p).startswith('zDepend'):
                        out[t] = (b, p, k)
    return out


def gbec_of(k):
    out = []
    c = k.get('GlobalBuildingExtraCommerces')
    if c is not None:
        for be in c:
            bk = W.kids(be)
            cc = [int(x.text) for x in be.iter() if W.local(x.tag) == 'iCommerce']
            out.append([W.text(bk.get('BuildingType')), cc])
    return out


def with_state(k, gb, sc):
    """a copy of kids k with GBEC list gb and scalar / array state sc"""
    kk = dict(k)
    if gb is not None:
        el = ET.Element('GlobalBuildingExtraCommerces')
        for bt, cc in gb:
            be = ET.SubElement(el, 'BuildingExtraCommerce')
            ET.SubElement(be, 'BuildingType').text = bt
            ch = ET.SubElement(be, 'CommerceChanges')
            for x in cc:
                ET.SubElement(ch, 'iCommerce').text = str(x)
        kk['GlobalBuildingExtraCommerces'] = el
    for tag, x in sc.items():
        el = ET.Element(tag)
        if isinstance(x, list):
            sub = 'iYield' if tag in W.ARRAY_Y else 'iCommerce'
            for y in x:
                ET.SubElement(el, sub).text = str(y)
        else:
            el.text = str(x)
        kk[tag] = el
    return kk


def other_state(k):
    st = {}
    for tag in W.ARRAY_Y + W.ARRAY_C:
        if k.get(tag) is not None and tag not in W.NO_SCALE and any(v > 0 for v in W.ints_of(k.get(tag))):
            st[tag] = W.ints_of(k.get(tag))
    for tag in W.SCALAR:
        if W.num(k, tag) > 0:
            st[tag] = W.num(k, tag)
    return st


def propose(k, e, target):
    """(gbec, other, value, note) close to target"""
    space = W.is_space(k)
    gb0 = gbec_of(k)
    sc0 = other_state(k)

    def val(gb, sc):
        return W.value(with_state(k, gb, sc), e)[0]

    def scale_gb(f):
        return [[bt, [min(5, max(1, int(round(v * f)))) if v > 0 else v for v in cc]] for bt, cc in gb0]

    def scale_sc(f):
        st = {}
        for tag, x in sc0.items():
            if isinstance(x, list):
                y = []
                for v in x:
                    if v > 0:
                        nv = v * f
                        nv = W.round_pct(nv) if tag in W.PERCENT else int(round(nv))
                        nv = max(1, nv)
                        if f > 1 and tag in W.PERCENT:
                            nv = min(nv, max(3 * v, v + 10))
                        if space and tag in W.PERCENT:
                            nv = min(nv, max(v if f <= 1 else v, 3 if tag in W.GLOBAL_PCT else 15))
                        y.append(nv)
                    else:
                        y.append(v)
                st[tag] = y
            else:
                nv = x * f
                nv = W.round_pct(nv) if tag in W.PERCENT else int(round(nv))
                nv = max(1, nv)
                if f > 1:
                    if tag in W.COARSE_CAP:
                        nv = min(nv, x + W.COARSE_CAP[tag])
                    if tag in W.PERCENT:
                        nv = min(nv, max(3 * x, x + 10))
                    if tag in W.HARD_CAP:
                        nv = min(nv, max(x, W.HARD_CAP[tag]))
                    if space and tag in ('iTradeRoutes', 'iGlobalTradeRoutes', 'iFoodKept'):
                        nv = x
                st[tag] = nv
        return st

    v0 = val(gb0, sc0)
    note = []

    def bisect(fun):
        lo, hi = 0.05, W.MAX_K
        for _ in range(40):
            mid = (lo + hi) / 2.0
            if fun(mid) >= target:
                hi = mid
            else:
                lo = mid
        return hi

    if gb0:
        f = bisect(lambda f: val(scale_gb(f), sc0))
        gb, sc = scale_gb(f), dict(sc0)
        if val(gb, sc) < target * (1 - TOL) and v0 < target:
            f2 = bisect(lambda f: val(gb, scale_sc(f)))
            sc = scale_sc(f2)
            note.append('GBEC at its cap; other lines x%.2f' % f2)
        else:
            note.append('GBEC x%.2f' % f)
    else:
        f = bisect(lambda f: val(gb0, scale_sc(f)))
        gb, sc = gb0, scale_sc(f)
        note.append('no GBEC; lines x%.2f' % f)

    # single steps on the same lines toward the target
    def moves(gb, sc):
        for i, (bt, cc) in enumerate(gb):
            for j, v in enumerate(cc):
                if gb0[i][1][j] > 0 or (v > 0):
                    for d in (1, -1):
                        nv = v + d
                        if 1 <= nv <= 5:
                            g2 = [[b, list(c)] for b, c in gb]
                            g2[i][1][j] = nv
                            yield g2, sc
        for tag, x in sc.items():
            if isinstance(x, list):
                for j, v in enumerate(x):
                    if v > 0:
                        step = 5 if tag in W.PERCENT else 1
                        for d in (step, -step):
                            if v + d >= 1:
                                s2 = dict(sc)
                                s2[tag] = list(x)
                                s2[tag][j] = v + d
                                yield gb, s2
            else:
                step = 5 if tag in W.PERCENT else 1
                for d in (step, -step):
                    if x + d >= 1:
                        if d > 0 and tag in W.COARSE_CAP and x + d > sc0.get(tag, 0) + W.COARSE_CAP[tag]:
                            continue
                        s2 = dict(sc)
                        s2[tag] = x + d
                        yield gb, s2

    cur = val(gb, sc)
    for _ in range(60):
        if abs(cur - target) <= 0.02 * target:
            break
        best = None
        for g2, s2 in moves(gb, sc):
            v2 = val(g2, s2)
            if best is None or abs(v2 - target) < abs(best[0] - target):
                best = (v2, g2, s2)
        if best is None or abs(best[0] - target) >= abs(cur - target):
            break
        cur, gb, sc = best
    return gb, sc, cur, '; '.join(note)


def gen_line(b, w):
    g = os.path.join(HZ, 'staging', b, '_work', 'gen_%s.py' % b.lower())
    try:
        for i, l in enumerate(io.open(g, encoding='utf-8'), 1):
            if 'HZ_CAPSTONE_%s' % w in l and ('key' in l or 'B(' in l or "'" in l):
                return '%s:%d' % (os.path.relpath(g, HZ), i)
    except IOError:
        pass
    return os.path.relpath(g, HZ) + ':?'


def main(argv):
    tg = era_values()
    pe = plan_eras()
    tech_era, entries = W.load_game()
    sb = staged_buildings()

    def cost_of(t):
        if t in sb:
            return W.num(sb[t][2], 'iCost'), sb[t][0]
        if t in entries:
            (rel, k), _ = W.effective(entries[t])
            return W.num(k, 'iCost'), 'live'
        return None, '?'

    rows = []
    print('%-30s %-4s %-40s %-12s %6s %6s %7s %7s %6s  %s' % ('capstone', 'B', 'tech', 'era', 'own', 'inv', 'value',
                                                             'target', 'ratio', 'checks'))
    for b, w in threads():
        t = 'BUILDING_HZ_CAPSTONE_%s' % w
        if t not in sb:
            print('%-30s %-4s NOT STAGED' % (t, b))
            rows.append([t, b, 'NOT STAGED'])
            continue
        _, path, k = sb[t]
        tech = W.text(k.get('PrereqTech'))
        era = pe[tech][0] if tech in pe else tech_era.get(tech, '')
        e = W.era_index(era)
        own = W.num(k, 'iCost')
        inv = own
        parts = []
        c = k.get('PrereqAmountBuildings')
        if c is not None:
            for pb in c:
                pk = W.kids(pb)
                bt, n = W.text(pk.get('BuildingType')), W.num(pk, 'iNumBuildingNeeded')
                cst, where = cost_of(bt)
                parts.append('%dx%s(%s %s)' % (n, bt.replace('BUILDING_HZ_', ''), cst, where))
                inv += n * (cst or 0)
        target = CP.FACTOR * inv * tg.get(era, 0) / 1000.0
        v0 = W.value(k, e)[0]
        chk = []
        if W.text(k.get('bForceNoPrereqScaling')) != '1':
            chk.append('NO bForceNoPrereqScaling')
        if W.text(k.get('ObsoleteTech')) not in ('', 'NONE'):
            chk.append('OBSOLETES ' + W.text(k.get('ObsoleteTech')))
        if W.text(k.get('bWater')) == '1':
            chk.append('coastal')
        if W.is_space(k):
            chk.append('SPACE')
        ratio = v0 / target if target else 0
        print('%-30s %-4s %-40s %-12s %6d %6d %7.1f %7.1f %6.2f  %s' % (t.replace('BUILDING_HZ_', ''), b, tech, era[8:],
                                                                         own, inv, v0, target, ratio, ' '.join(chk)))
        print('      prereq: %s' % ' + '.join(parts))
        prop = ''
        if abs(ratio - 1) > TOL:
            gb, sc, v1, note = propose(k, e, target)
            prop = 'value %.1f (%.2f) %s | GBEC %s | %s' % (v1, v1 / target, note,
                                                           ' '.join('%s=%s' % (bt.replace('BUILDING_HZ_', ''),
                                                                               '/'.join(map(str, cc))) for bt, cc in gb),
                                                           ' '.join('%s=%s' % (a, x) for a, x in sc.items()))
            print('      PROPOSE %s   [%s]' % (prop, gen_line(b, w)))
        else:
            print('      within 5 percent')
        rows.append([t, b, tech, era[8:], str(own), str(inv), '%.1f' % v0, '%.1f' % target, '%.2f' % ratio,
                     ' '.join(chk), ' + '.join(parts), prop])
    if '--tsv' in argv:
        with io.open(os.path.join(HERE, 'CAPSTONES_R11.tsv'), 'w', encoding='utf-8') as f:
            f.write('type\tbatch\ttech\tera\town_cost\tinvestment\tvalue\ttarget\tratio\tchecks\tprereqs\tproposal\n')
            for r in rows:
                f.write('\t'.join(r) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
