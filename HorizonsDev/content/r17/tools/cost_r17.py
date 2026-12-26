# -*- coding: utf-8 -*-
"""House prices and wonder strength for round 17 (r17-tools 2026-12-19; a copy of content\\r16\\tools\\cost_r16.py).

    python -B cost_r17.py TECH_PHILOSOPHY [TECH_HZ_X ...]      the price table of each technology (live or round-17 plan)
    python -B cost_r17.py <kind> <TECH>                        one price: kind = REG | NW | WW | CAPSTONE | PROJECT (prints iCost)
    python -B cost_r17.py check <batch folder>                 every building and project of a staged batch: iCost against the house
                                                            price, World Wonder / capstone strength against the targets

Where the numbers come from (the rules of rounds 7-13, unchanged):
  * iCost = house cost table at the technology's COST COLUMN (never the live column): base = cost_base[cost_col]
    (HZ\\survey\\house_cost_rule.txt, the mod's own TestCode.py table = rule_REG of content\\r8\\cost_levels_r8.tsv);
    ordinary x1, National Wonder (and capstone) x2, World Wonder x6, project x8 (PRIMER_R11 3 "Costs", 4.2, 4.3, 4.13). The base
    validator checks exactly this for Earth buildings ("iCost ... breaks the mod cost table").
    cost_col of a live technology: content\\r7\\cost_columns.tsv via the refs (content\\r17\\tools\\hz_refs_r17.json, "x");
    of a round-17 planned technology: the cost_col column of content\\r17\\plan\\techs_r17.tsv.
  * World Wonder strength (ROUND14_GUIDE "House numbers", HZ\\tools\\wonder_rebalance.py): model value (yield equivalents per turn,
    wonder_rebalance.value(), era-aware) >= the core median of its era per 1,000 hammers (content\\balance\\
    era_targets.tsv) x iCost / 1000. Costs never rise to meet it - effects do.
  * Capstone strength (HZ\\tools\\capstone_plan.py, FACTOR 1.5): value >= 1.5 x era target x investment / 1000, where
    investment = own iCost + the iCost of every prerequisite wonder (PrereqAmountBuildings x iNumBuildingNeeded,
    PrereqInCityBuildings, the cheapest wonder of PrereqOrBuildings; tools\\capstone_scan.py's definition).
  * Space buildings (off Earth): the same price; caps of ROUND9_GUIDE 5 (validate_r17 runs R11-SPACE / R9-*).
  * Round 17 (all eras, from column 1): every table also prints the LIVE CORE neighbours of the technology's live column
    (content\\audit\\balance\\building_values.tsv, the game as installed 2026-12-13): count and median iCost of the
    core ordinary buildings / National / World Wonders homed on that column and three examples - the scale check the
    author brief asks for in the Prehistoric and Ancient eras (R17_TOOLS.md "Costs": the rule holds there, ratio 1.00).
    World Wonder strength for round 17 is the value tool's (value_r17.py: era core median .. 1.6 x median); the
    wonder_rebalance figure printed here is the older round-14 bar, for reference.
"""
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r17  # noqa: E402
sys.path.insert(1, hz_r17.TOOLS)
import wonder_rebalance as W  # noqa: E402   (read-only: the value model and the era list)
import xml.etree.ElementTree as ET  # noqa: E402

MULT = {'REG': 1, 'NW': 2, 'CAPSTONE': 2, 'WW': 6, 'PROJECT': 8}
CAP_FACTOR = 1.5
ERA_WORD = {'STELLAR': 'C2C_ERA_GALACTIC', 'GALACTIC': 'C2C_ERA_GALACTIC'}
_R = []


def refs():
    if not _R:
        R = json.load(io.open(hz_r17.REFS, encoding='utf-8'))
        R['cost_base'] = dict((int(k), v) for k, v in R['cost_base'].items())
        _R.append(R)
    return _R[0]


def era_type(s):
    s = (s or '').strip().upper()
    if s.startswith('C2C_ERA_'):
        return s
    return ERA_WORD.get(s, 'C2C_ERA_' + s if s else '')


def targets():
    out = {}
    for l in io.open(os.path.join(hz_r17.HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
        p = l.split('\t')
        out[p[0]] = float(p[2])
    return out


def tech_info(t):
    """(live column, cost_col, era Type, source) of a live or round-17 planned technology, or None"""
    R = refs()
    rec = R['techs'].get(t)
    if rec is not None:
        return rec.get('gx', rec.get('x')), rec.get('x'), rec.get('era'), 'live' + ('' if rec.get('enabled', True)
                                                                               else ' DISABLED - no home here')
    p = hz_r17.load_tech_plan()[0].get(t)
    if p is not None:
        return p['x'], p['cost_col'], era_type(p['era']), 'round-17 plan'
    return None


def price(kind, t):
    info = tech_info(t)
    if info is None or info[1] is None:
        return None
    base = refs()['cost_base'].get(info[1])
    return base * MULT[kind] if base else None


def table(t):
    info = tech_info(t)
    if info is None:
        print('%s: unknown (neither live nor in plan\\techs_r17.tsv)' % t)
        return 1
    col, cc, era, src = info
    if cc is None:
        print('%s (%s, live column %s, %s): no cost_col yet - no price' % (t, src, col, era))
        return 1
    base = refs()['cost_base'].get(cc)
    tg = targets().get(era)
    print('%s (%s, %s): live column %s, cost_col %s, base %s' % (t, src, era, col, cc, base))
    print('  ordinary iCost %d | National Wonder %d | World Wonder %d | capstone (national) %d | project %d'
          % (base, 2 * base, 6 * base, 2 * base, 8 * base))
    if tg is not None:
        print('  World Wonder strength: model value >= %.2f per 1,000 hammers x %d / 1000 = %.1f (era median)'
              % (tg, 6 * base, tg * 6 * base / 1000.0))
        print('  capstone strength: value >= 1.5 x %.2f x (own %d + prerequisite wonders\' iCost) / 1000' % (tg, 2 * base))
    nb = neighbours(col)
    for cls, lab, mult in (('ordinary', 'ordinary', 1), ('national wonder', 'National Wonder', 2), ('world wonder', 'World Wonder', 6)):
        lst = nb.get(cls, [])
        if not lst:
            continue
        med = sorted(x[1] for x in lst)[len(lst) // 2]
        ex = sorted(lst, key=lambda x: abs(x[1] - base * mult))[:3]
        print('  live core %s at live column %s: %d, median iCost %d (house %d, ratio %.2f); e.g. %s' % (
            lab, col, len(lst), med, base * mult, med / float(base * mult) if base else 0,
            '; '.join('%s %d' % (n, c) for n, c, _t in ex)))
    p = hz_r17.plan().get(t)
    if p is not None:
        print('  round-17 plan row: batch %s, need %d (%s)' % (p['batch'], p['need'], p.get('name', '')))
    return 0


_NB = {}


def neighbours(col):
    """{class: [(name, iCost, Type)]} of the live CORE buildings (not XR-rewritten, no culture-unit building) homed on
    live column col, from the balance audit's building_values.tsv (read only)"""
    if not _NB:
        p = os.path.join(hz_r17.HZ, 'content', 'audit', 'balance', 'building_values.tsv')
        for r in hz_r17.read_tsv(p) or []:
            if r.get('origin') != 'core' or '_CULTURE_' in r.get('type', '') or 'XR' in (r.get('modified_by') or ''):
                continue
            try:
                c, ic = int(r.get('tech_col') or -1), int(r.get('icost') or -1)
            except ValueError:
                continue
            if ic > 0:
                _NB.setdefault(c, {}).setdefault(r.get('class'), []).append((r.get('name'), ic, r.get('type')))
    return _NB.get(col, {})


# ---------------------------------------------------------------------------------------------------- check
def local(tag):
    return tag.split('}')[-1]


def staged_buildings(dirs):
    """Type -> (kids dict, file) of every BuildingInfo (non-merge) under the folders"""
    out = {}
    for d in dirs:
        for base, ds, fs in os.walk(d):
            ds[:] = [x for x in ds if not x.startswith('_')]
            for f in fs:
                if f.lower().endswith('_civ4buildinginfos.xml') and not f.lower().startswith('zdepend_'):
                    p = os.path.join(base, f)
                    try:
                        root = ET.parse(p).getroot()
                    except ET.ParseError as e:
                        print('PARSE ERROR %s: %s' % (p, e))
                        continue
                    for b in root.iter():
                        if local(b.tag) == 'BuildingInfo':
                            k = W.kids(b)
                            t = W.text(k.get('Type'))
                            if t:
                                out.setdefault(t, (k, p))
    return out


def staged_projects(dirs):
    """Type -> (kids dict, file) of every ProjectInfo under the folders"""
    out = {}
    for d in dirs:
        for base, ds, fs in os.walk(d):
            ds[:] = [x for x in ds if not x.startswith('_')]
            for f in fs:
                if f.lower().endswith('_civ4projectinfo.xml') or f.lower().endswith('_civ4projectinfos.xml'):
                    try:
                        root = ET.parse(os.path.join(base, f)).getroot()
                    except ET.ParseError as e:
                        print('PARSE ERROR %s: %s' % (f, e))
                        continue
                    for b in root.iter():
                        if local(b.tag) == 'ProjectInfo':
                            k = W.kids(b)
                            t = W.text(k.get('Type'))
                            if t:
                                out.setdefault(t, (k, os.path.join(base, f)))
    return out


def check(folder):
    folder = os.path.abspath(folder)
    mine = staged_buildings([folder])
    others = staged_buildings([os.path.join(hz_r17.STAGING17, d) for d in os.listdir(hz_r17.STAGING17)
                               if re.match(r'^[A-Z]{2}$', d)] if os.path.isdir(hz_r17.STAGING17) else [])
    R, tg = refs(), targets()

    def cls(k):
        return 'WW' if W.text(k.get('iMaxGlobalInstances')) == '1' else (
            'NW' if W.text(k.get('iMaxPlayerInstances')) == '1' else 'REG')

    def info_of(b):
        if b in mine:
            return cls(mine[b][0]), W.num(mine[b][0], 'iCost')
        if b in others:
            return cls(others[b][0]), W.num(others[b][0], 'iCost')
        r = R['buildings'].get(b)
        if r:
            try:
                return r.get('cls'), int(r.get('cost') or 0)
            except ValueError:
                return r.get('cls'), 0
        return None, 0
    bad = warn = 0
    for t, (k, p) in sorted(mine.items()):
        c = cls(k)
        tech = W.text(k.get('PrereqTech'))
        techs = [tech] + ([W.text(x) for x in k.get('TechTypes')] if k.get('TechTypes') is not None else [])
        infos = [(x, tech_info(x)) for x in techs if x]
        known = [(x, i) for x, i in infos if i is not None and i[1] is not None]
        cost = W.num(k, 'iCost')
        if not known:
            print('?     %-44s %s: technology %s has no cost_col (unknown or plan without cost_col)' % (t, c, tech or '-'))
            continue
        x, (col, cc, era, src) = max(known, key=lambda xi: xi[1][1])
        want = refs()['cost_base'].get(cc, 0) * MULT[c]
        ok = cost == want or cost == -1
        line = '%s %-44s %-3s %-28s col %-4s cost_col %-4s iCost %-6d house %-6d' % (
            'ok   ' if ok else 'PRICE', t, c, x, col, cc, cost, want)
        if not ok:
            bad += 1
        # strength
        req = []
        pa = k.get('PrereqAmountBuildings')
        if pa is not None:
            for pb in pa:
                kk = {local(y.tag): y for y in pb}
                try:
                    n = int(W.text(kk.get('iNumBuildingNeeded')) or 1)
                except ValueError:
                    n = 1
                req.append((W.text(kk.get('BuildingType')), n))
        pi = k.get('PrereqInCityBuildings')
        if pi is not None:
            req += [(W.text(y), 1) for y in pi]
        po = k.get('PrereqOrBuildings')
        if po is not None:
            opts = [W.text(y) for y in po if info_of(W.text(y))[0] in ('WW', 'NW')]
            if opts:
                req.append((min(opts, key=lambda b: info_of(b)[1]), 1))
        wreq = [(b, n) for b, n in req if info_of(b)[0] in ('WW', 'NW')]
        e = W.era_index(era)
        capstone = len(wreq) >= 2 or t.startswith('BUILDING_HZ_CAPSTONE_')
        if e >= 0 and era in tg and (c == 'WW' or capstone) and cost > 0:
            v = W.value(k, e)[0]
            if capstone:
                inv = cost + sum(max(info_of(b)[1], 0) * n for b, n in wreq)
                need = CAP_FACTOR * tg[era] * inv / 1000.0
                what = 'capstone: 1.5 x %.2f x investment %d / 1000' % (tg[era], inv)
            else:
                need = tg[era] * cost / 1000.0
                what = 'World Wonder: %.2f x %d / 1000' % (tg[era], cost)
            weak = v < need * 0.97
            if weak:
                bad += 1
            line += ' | value %.1f %s %.1f (%s)%s' % (v, '<' if weak else '>=', need, what, '  WEAK' if weak else '')
        print(line)
        # DECISIONS_R14 23 + 25: the INCLUSIVE bar of a thread capstone (a National Wonder gated by
        # PrereqAmountBuildings) = 1.5 x era target x (own iCost + sum of gate iCost x copies needed) / 1000;
        # the "counting copies" ratio must end between 1.00 and 1.15 and is the one the flags judge (decision 25).
        # The distinct-building figure of decision 23's first wording is still printed for reference.
        gate = []
        if pa is not None:
            for pb in pa:
                bt = W.text({local(y.tag): y for y in pb}.get('BuildingType'))
                if bt and bt not in gate:
                    gate.append(bt)
        if c == 'NW' and gate and cost > 0 and e >= 0 and era in tg:
            inv = cost + sum(max(info_of(b)[1], 0) for b in gate)
            need = CAP_FACTOR * tg[era] * inv / 1000.0
            v = W.value(k, e)[0]
            r = v / need if need else 0.0
            # iNumBuildingNeeded copies of each gate building (decision 25: 1160 + 2x380 + 2x580 for JD)
            nmax = {}
            for b, n in req:
                if b in gate:
                    nmax[b] = max(nmax.get(b, 1), n)
            invn = cost + sum(max(info_of(b)[1], 0) * nmax.get(b, 1) for b in gate)
            needn = CAP_FACTOR * tg[era] * invn / 1000.0
            rn = v / needn if needn else 0.0
            flag = 'CAPSTONE-LOW ' if rn < 1.0 else ('CAPSTONE-HIGH' if rn > 1.15 else 'capstone-ok  ')
            if rn < 1.0 or rn > 1.15:
                warn += 1
            print('%s %-44s counting copies: 1.5 x %.2f x (own %d + gate %s = %d) / 1000 = bar %.1f; value %.1f; '
                  'ratio %.2f (wanted 1.00-1.15, DECISIONS_R14 25) | distinct only: inv %d, bar %.1f, ratio %.2f'
                  % (flag, t, tg[era], cost, ' + '.join('%dx%d' % (nmax.get(b, 1), max(info_of(b)[1], 0))
                                                         for b in gate), invn, needn, v, rn, inv, need, r))
    for t, (k, p) in sorted(staged_projects([folder]).items()):
        tech = W.text(k.get('TechPrereq'))
        info = tech_info(tech) if tech else None
        cost = W.num(k, 'iCost')
        if info is None or info[1] is None:
            print('?     %-44s PRJ: technology %s has no cost_col' % (t, tech or '-'))
            continue
        want = refs()['cost_base'].get(info[1], 0) * MULT['PROJECT']
        ok = cost == want
        if not ok:
            bad += 1
        print('%s %-44s PRJ %-28s col %-4s cost_col %-4s iCost %-6d house %-6d (project x8)' % (
            'ok   ' if ok else 'PRICE', t, tech, info[0], info[1], cost, want))
    if warn:
        print('%d CAPSTONE-LOW / CAPSTONE-HIGH warning(s) (not errors; judged on the counting-copies ratio)' % warn)
    print('%d building(s), %d project(s) in %s; %d PRICE / WEAK line(s)' % (len(mine), len(staged_projects([folder])), folder, bad))
    return 1 if bad else 0


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    if not os.path.isfile(hz_r17.REFS):
        print('%s is missing: python -B build_refs_r17.py' % hz_r17.REFS)
        return 2
    if argv[0] == 'check' and len(argv) == 2:
        return check(argv[1])
    if argv[0].upper() in MULT and len(argv) == 2:
        p = price(argv[0].upper(), argv[1])
        if p is None:
            print('no price: %s has no cost column (python -B cost_r17.py %s for details)' % (argv[1], argv[1]))
            return 1
        print(p)
        return 0
    rc = 0
    for t in argv:
        rc |= table(t)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
