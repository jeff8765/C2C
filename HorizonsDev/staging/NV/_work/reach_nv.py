# -*- coding: utf-8 -*-
"""READ-ONLY (batch NV): which promotions the units of each civilian / support role can EARN today.

Qualification as CvPromotionInfo::setQualifiedUnitCombatTypes (CvInfos.cpp 4577-4671): the promotion's UnitCombats plus
its line's UnitCombatPrereqTypes, minus NotOnUnitCombatTypes of both; a unit qualifies if its Combat or a sub-combat is in
that set. Filters for "earnable": tech not TECH_DUMMY / not disabled; not bLeader / bStatus / bEquipment / bAffliction;
domain not in NotOnDomainTypes (promotion or line). Game-option promotions are counted apart (OPT).
Usage: python reach_nv.py [detail]   -> prints a table per role; 'detail' also lists the lines per role.
"""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

leaves, _ = M.module_leaf_dirs('listed')


def files(suffix, coredir):
    out = M.files_matching(os.path.join(M.XML, coredir), suffix, recursive=True)
    for d in leaves:
        out += M.files_matching(d, suffix, recursive=True)
    return out


def lst(e, tag):
    el = e.el(tag)
    if el is None:
        return []
    out = []
    for c in M.kids(el):
        if len(c):
            out.append(M.txt(list(M.kids(c))[0]))
        else:
            out.append(M.txt(c))
    return out


tfiles = [os.path.join(M.XML, 'Technologies', 'CIV4TechInfos.xml')] + \
    [f for f in files('_CIV4TechInfos.xml', 'Technologies') if not f.endswith(os.sep + 'CIV4TechInfos.xml')]
tm, _ = M.load_infos(tfiles, 'TechInfo')
dead_tech = set(t for t, e in tm.items() if e.get('bDisable') == '1' or t == 'TECH_DUMMY')
tech_x = dict((t, int(e.get('iGridX') or 0)) for t, e in tm.items())

pm, _ = M.load_infos(files('CIV4PromotionInfos.xml', 'Units'), 'PromotionInfo')
lm, _ = M.load_infos(files('CIV4PromotionLineInfos.xml', 'Units'), 'PromotionLineInfo')
uf = files('CIV4UnitInfos.xml', 'Units')
uf = [f for f in uf if not os.path.basename(f).lower().startswith('zdepend')] + \
     [f for f in uf if os.path.basename(f).lower().startswith('zdepend')]
um, _ = M.load_infos(uf, 'UnitInfo')
text = M.load_gametext()[0]

P = {}
for t, e in pm.items():
    q = set(lst(e, 'UnitCombats'))
    nq = set(lst(e, 'NotOnUnitCombatTypes'))
    nd = set(lst(e, 'NotOnDomainTypes'))
    ln = e.get('PromotionLine')
    if ln and ln in lm:
        q |= set(lst(lm[ln], 'UnitCombatPrereqTypes'))
        nq |= set(lst(lm[ln], 'NotOnUnitCombatTypes'))
        nd |= set(lst(lm[ln], 'NotOnDomainTypes'))
    dead = (e.get('TechPrereq') in dead_tech) or any(e.get(f) == '1' for f in ('bLeader', 'bStatus', 'bEquipment', 'bAffliction'))
    opt = bool(lst(e, 'OnGameOptions'))
    P[t] = dict(q=q - nq, nq=nq, nd=nd, dead=dead, opt=opt, line=ln or '-', tech=e.get('TechPrereq') or '')

ROLE_BY_COMBAT = {
    'UNITCOMBAT_HEALTH_CARE': 'healer', 'UNITCOMBAT_LAW_ENFORCEMENT': 'police', 'UNITCOMBAT_HUNTER': 'hunter',
    'UNITCOMBAT_TRADE': 'trader', 'UNITCOMBAT_RECON': 'explorer_land', 'UNITCOMBAT_WORKER': 'worker',
    'UNITCOMBAT_SEA_WORKER': 'worker_sea', 'UNITCOMBAT_ENTERTAINER': 'entertainer', 'UNITCOMBAT_MISSIONARY': 'missionary',
    'UNITCOMBAT_SETTLER': 'settler', 'UNITCOMBAT_ADMINISTRATOR': 'administrator', 'UNITCOMBAT_CRIMINAL': 'criminal',
}


def role_of(t, e):
    c = e.get('Combat') or ''
    ai = e.get('DefaultUnitAI') or ''
    if ai == 'UNITAI_EXPLORE_SEA':
        return 'explorer_sea' if c != 'UNITCOMBAT_TRADE' else 'trader_sea'
    if ai in ('UNITAI_HEALER', 'UNITAI_HEALER_SEA') and c != 'UNITCOMBAT_HEALTH_CARE':
        return 'healer_military'
    return ROLE_BY_COMBAT.get(c)


def live(t, e):
    f = os.path.basename(e.defined_in).lower()
    if any(k in f for k in ('animal', 'subdued', 'tamed', 'cultures_', 'neanderthal', 'megafauna')):
        return False
    if (e.get('iCost') or '0').strip() == '-1':
        return False
    if e.get('PrereqTech') in dead_tech:
        return False
    return True


roles = collections.defaultdict(list)
for t, e in um.items():
    if not live(t, e):
        continue
    r = role_of(t, e)
    if r:
        roles[r].append(t)


def reach(t):
    e = um[t]
    cs = set([e.get('Combat')] + lst(e, 'SubCombatTypes'))
    dom = e.get('Domain') or 'DOMAIN_LAND'
    out = []
    for p, d in P.items():
        if d['dead'] or not (d['q'] & cs) or (d['nq'] & cs) or dom in d['nd']:
            continue
        out.append(p)
    return out


def main():
    detail = 'detail' in sys.argv[1:]
    print('%-16s %5s  %-28s %s' % ('role', 'units', 'earnable promos min/median/max', 'lines reachable by >= half the units (no option / option)'))
    for r in sorted(roles, key=lambda r: r):
        us = roles[r]
        counts = []
        linecount = collections.Counter()
        optcount = []
        for u in us:
            ps = reach(u)
            noopt = [p for p in ps if not P[p]['opt']]
            counts.append(len(noopt))
            optcount.append(len(ps) - len(noopt))
            for ln in set(P[p]['line'] + ('*' if P[p]['opt'] else '') for p in ps):
                linecount[ln] += 1
        counts.sort()
        med = counts[len(counts) // 2]
        common = [ln for ln, n in linecount.items() if n * 2 >= len(us)]
        print('%-16s %5d  %3d / %3d / %3d   (+opt med %d)   %d lines: %s' % (r, len(us), counts[0], med, counts[-1],
              sorted(optcount)[len(optcount) // 2], len(common), ', '.join(sorted(x.replace('PROMOTIONLINE_', '') for x in common))[:600]))
        if detail:
            for u in sorted(us, key=lambda u: tech_x.get(um[u].get('PrereqTech'), 0)):
                e = um[u]
                ps = [p for p in reach(u) if not P[p]['opt']]
                print('    %-34s %-26s %-22s x%-4s %3d  subs=%s' % (u, (e.get('Combat') or '').replace('UNITCOMBAT_', ''),
                      (e.get('DefaultUnitAI') or '').replace('UNITAI_', ''), tech_x.get(e.get('PrereqTech'), '-'), len(ps),
                      ','.join(x.replace('UNITCOMBAT_', '') for x in lst(e, 'SubCombatTypes'))))


if __name__ == '__main__':
    main()
