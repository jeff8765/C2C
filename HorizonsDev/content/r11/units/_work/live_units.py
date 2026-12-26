# -*- coding: utf-8 -*-
"""Round-11 units planner: load the LIVE unit and tech data the way the game merges it (read-only).

Loader = the census loader of round 11 (tools\\build_names_r7.py file order: core XML, then the MLF-enabled module
leaf folders in listed order; same Type again = sparse merge of the tags it carries, lists of a merge are UNITED
with the earlier list as the DLL's CopyNonDefaultsFromVector does; bForceOverwrite 1 replaces; comments dropped by
the XML parser). Writes:
    live_units.pkl   {'units': {Type: dict}, 'techs': {Type: dict}}
    live_units.tsv   one row per unit
"""
import collections, io, os, pickle, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'tools'))
import build_names_r7 as BN  # noqa
M = BN.M
HERE = os.path.dirname(os.path.abspath(__file__))
LISTS = {'UnitUpgrades', 'SubCombatTypes', 'UnitAIs', 'NotUnitAIs', 'MapCategoryTypes', 'PrereqBonuses',
         'PrereqOrBuildings', 'PrereqAndBuildings', 'TechTypes', 'Builds', 'FreePromotions', 'SupersedingUnits',
         'PrereqOrBonuses', 'HealUnitCombatTypes'}


def ln(e):
    return M.ln(e)


def txt(e):
    return M.txt(e)


def leaves(el):
    if el is None:
        return []
    out = []
    for c in el.iter():
        if c is el or ln(c) is None:
            continue
        if len([x for x in c if ln(x) is not None]) == 0:
            v = txt(c)
            if v:
                out.append(v)
    return out


def scan(files, origin_of, recs, kinds):
    for path in files:
        try:
            root = M.parse_xml(path)
        except Exception:
            continue
        for el in root.iter():
            k = ln(el)
            if k not in kinds:
                continue
            tags = collections.OrderedDict()
            for c in el:
                cn = ln(c)
                if cn is not None and cn not in tags:
                    tags[cn] = c
            t = txt(tags.get('Type'))
            if not t or 'ReplacementID' in tags:
                continue
            key = (k, t)
            if txt(tags.get('bForceDelete')) == '1':
                recs.pop(key, None)
                continue
            if key not in recs or txt(tags.get('bForceOverwrite')) == '1':
                d = {'_origin': origin_of(path), '_file': M.rel(path), '_merges': []}
                for cn, c in tags.items():
                    d[cn] = leaves(c) if cn in LISTS or len([x for x in c if ln(x) is not None]) else txt(c)
                    if cn not in LISTS and len([x for x in c if ln(x) is not None]):
                        d[cn] = ' '.join(leaves(c))
                if key in recs:
                    d['_origin'] = recs[key]['_origin']
                recs[key] = d
            else:
                d = recs[key]
                d['_merges'].append(M.rel(path))
                for cn, c in tags.items():
                    if cn == 'Type':
                        continue
                    if cn in LISTS:
                        old = d.get(cn) or []
                        d[cn] = old + [x for x in leaves(c) if x not in old]
                    elif len([x for x in c if ln(x) is not None]):
                        d[cn] = ' '.join(leaves(c))
                    else:
                        d[cn] = txt(c)


def main():
    text = M.load_gametext()[0]
    leaves_dirs, _ = M.module_leaf_dirs('listed')
    recs = collections.OrderedDict()
    kinds = {'UnitInfo', 'TechInfo', 'UnitArtInfo'}
    scan(BN.core_files(), lambda p: 'core', recs, kinds)
    for d in leaves_dirs:
        scan(BN.module_files(d), lambda p: BN.top_module(p), recs, kinds)
    techs = dict((t, r) for (k, t), r in recs.items() if k == 'TechInfo')
    enabled = set(t for t, r in techs.items() if r.get('bDisable') != '1' and t != 'TECH_DUMMY')
    reach, changed = set(), True
    while changed:
        changed = False
        for t in enabled - reach:
            r = techs[t]
            ands = [x for x in (r.get('AndPreReqs') or '').split() if x in enabled]
            ors_all = (r.get('OrPreReqs') or '').split()
            ors = [x for x in ors_all if x in enabled]
            if all(a in reach for a in ands) and (not ors_all or any(o in reach for o in ors)):
                reach.add(t)
                changed = True
    T = {}
    for t, r in techs.items():
        T[t] = {'col': int(r.get('iGridX') or 0), 'era': r.get('Era', ''), 'live': t in reach,
                'name': M.clean_name(text.get(r.get('Description') or '') or ''), 'origin': r['_origin']}
    arts = dict((t, r) for (k, t), r in recs.items() if k == 'UnitArtInfo')
    U = {}
    for (k, t), r in recs.items():
        if k != 'UnitInfo':
            continue
        tl = [x for x in [r.get('PrereqTech')] + (r.get('TechTypes') or []) if x and x != 'NONE']
        status, tech = 'ok', ''
        for x in tl:
            if x not in T or not T[x]['live']:
                status = 'dead'
        if tl and status == 'ok':
            tech = max(tl, key=lambda x: T[x]['col'])
        if not tl:
            status = 'notech'
        r['_name'] = M.clean_name(text.get(r.get('Description') or '') or '') or ''
        r['_tech'] = tech
        r['_col'] = T[tech]['col'] if tech else None
        r['_era'] = T[tech]['era'] if tech else ''
        r['_status'] = status
        mg = r.get('UnitMeshGroups') or ''
        r['_art'] = [w for w in mg.split() if w.startswith('ART_DEF_UNIT')][:1]
        U[t] = r
    pickle.dump({'units': U, 'techs': T, 'arts': dict((t, {'NIF': a.get('NIF'), 'fScale': a.get('fScale')}) for t, a in arts.items())},
                open(os.path.join(HERE, 'live_units.pkl'), 'wb'))
    cols = ['Type', '_name', '_status', '_origin', 'Combat', 'Domain', 'DefaultUnitAI', '_tech', '_col', '_era',
            'iCost', 'iCombat', 'iAirCombat', 'iMoves', 'UnitUpgrades', 'ObsoleteTech', 'MapCategoryTypes', 'iMaxGlobalInstances',
            'iMaxPlayerInstances', 'BonusType', 'PrereqBonuses', 'PrereqOrBuildings', 'PrereqAndBuildings', '_art', '_file']
    with io.open(os.path.join(HERE, 'live_units.tsv'), 'w', encoding='utf-8') as f:
        f.write('\t'.join(c.strip('_') for c in cols) + '\n')
        for t, r in U.items():
            row = []
            for c in cols:
                v = r.get(c, '')
                if isinstance(v, list):
                    v = ','.join(v)
                row.append(str(v if v is not None else ''))
            f.write('\t'.join(row) + '\n')
    print('units', len(U), collections.Counter(r['_status'] for r in U.values()), 'techs', len(T), 'live', len(reach))


if __name__ == '__main__':
    main()
