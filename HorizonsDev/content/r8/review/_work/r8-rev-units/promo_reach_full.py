# -*- coding: utf-8 -*-
"""READ-ONLY: how many promotions each sample unit QUALIFIES for by unit combat (promotion UnitCombats + its line's
UnitCombatPrereqTypes, minus NotOnUnitCombatTypes of promotion and line; CvInfos.cpp setQualified/Disqualified...).
Ignores tech, era, options, domain and prerequisite promotions - an upper bound."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos/HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M
leaves, _ = M.module_leaf_dirs('listed')


def files(suffix, coredir):
    out = M.files_matching(os.path.join(M.XML, coredir), suffix, recursive=True)
    for d in leaves:
        out += M.files_matching(d, suffix, recursive=True)
    return out


pm, _ = M.load_infos(files('CIV4PromotionInfos.xml', 'Units'), 'PromotionInfo')
lm, _ = M.load_infos(files('CIV4PromotionLineInfos.xml', 'Units'), 'PromotionLineInfo')
uf = files('CIV4UnitInfos.xml', 'Units')
um, _ = M.load_infos(uf, 'UnitInfo')


def lst(e, tag, sub=None):
    el = e.el(tag)
    if el is None:
        return []
    out = []
    for c in M.kids(el):
        if len(c):
            first = [x for x in M.kids(c)]
            out.append(M.txt(first[0]))
        else:
            out.append(M.txt(c))
    return out


Q = {}
for t, e in pm.items():
    q = set(lst(e, 'UnitCombats'))
    nq = set(lst(e, 'NotOnUnitCombatTypes'))
    ln = e.get('PromotionLine')
    if ln and ln in lm:
        q |= set(lst(lm[ln], 'UnitCombatPrereqTypes'))
        nq |= set(lst(lm[ln], 'NotOnUnitCombatTypes'))
    Q[t] = (q - nq, nq)
for u in sys.argv[1:] or ['UNIT_ATTACKSHIP', 'UNIT_HZ_PATROL_CORVETTE', 'UNIT_PLANETARY_INFANTRY', 'UNIT_HZ_TITAN_INFANTRY',
                          'UNIT_MODERN_ARMOR', 'UNIT_INFANTRY', 'UNIT_HZ_LONGSHIP', 'UNIT_JET_FIGHTER', 'UNIT_SENTINEL',
                          'UNIT_HITECH_ROBOT', 'UNIT_FUSION_BATTLESHIP', 'UNIT_WORKER', 'UNIT_NANOWORKER']:
    e = um.get(u)
    if e is None:
        print(u, 'missing'); continue
    cs = set([e.get('Combat')] + lst(e, 'SubCombatTypes'))
    n = [t for t, (q, nq) in Q.items() if (q & cs) and not (nq & cs)]
    print(u, len(n), sorted(n))
