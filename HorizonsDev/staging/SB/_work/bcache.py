# -*- coding: utf-8 -*-
"""Build (once) and query a compact cache of every LOADED building of the live mod (core + modules incl. the installed
Horizons pack), merged the way the game merges module entries (survey/c2c_model.py).

  python bcache.py build                      -> writes bcache.json next to this file
  python bcache.py q <regex> [<regex> ...]    -> buildings whose Type or English name matches, with tech / obsolete /
                                                 replacements / replaced-by / class
  python bcache.py chain TYPE [TYPE ...]      -> the full replacement closure (forward and backward) of each Type
"""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CACHE = os.path.join(HERE, 'bcache.json')


GATE_TAGS = ('bWater', 'bRiver', 'bFreshWater', 'Bonus', 'PrereqBonuses', 'PrereqAndBonus', 'PrereqOrBonuses',
             'PrereqVicinityBonus', 'PrereqOrVicinityBonuses', 'PrereqRawVicinityBonus', 'PrereqInCityBuildings',
             'PrereqOrBuildings', 'PrereqAmountBuildings', 'PrereqOrTerrain', 'PrereqAndTerrain', 'iPrereqPopulation',
             'bPrereqPower', 'PrereqOrCivics', 'PrereqAndCivics', 'PrereqReligion', 'ReligionType', 'StateReligion',
             'PrereqOrImprovement', 'PrereqOrFeature', 'iMinAreaSize', 'ConstructCondition', 'TechTypes',
             'PrereqOrGameOptions', 'NotGameOptions', 'PrereqGameOption', 'bRequiresActiveCivics', 'iNumPopulationEmployed',
             'PrereqAndGameOptions', 'NotOnGameOptions', 'OnGameOptions', 'bCapital', 'bNoLimit')


def gates(e, cm):
    out = {}
    for k in GATE_TAGS:
        el = e.el(k)
        if el is None:
            continue
        leaves = [cm.txt(x) for x in el.iter() if len(x) == 0 and cm.ln(x) is not None]
        out[k] = [v for v in leaves if v] or [cm.txt(el)]
    return out


def build():
    sys.path.insert(0, os.path.join(HZ, 'survey'))
    import c2c_model as cm
    m = cm.build()
    out = {}
    techx = {}
    for t, e in m.techs.items():
        try:
            techx[t] = (int(e.get('iGridX') or 0), e.get('Era'), e.get('bDisable') == '1')
        except Exception:
            techx[t] = (0, e.get('Era'), e.get('bDisable') == '1')
    for t, e in m.buildings.items():
        cats = e.list('MapCategoryTypes')
        out[t] = dict(
            name=cm.english(m, e.get('Description')) or '',
            tech=e.get('PrereqTech'), obs=e.get('ObsoleteTech'), cost=e.get('iCost'),
            repl=e.list('ReplacementBuildings'),
            cats=cats, wg=e.get('iMaxGlobalInstances'), wp=e.get('iMaxPlayerInstances'),
            auto=e.get('bAutoBuild'), special=e.get('SpecialBuildingType'),
            prereq_in_city=[x for x in e.list('PrereqInCityBuildings')],
            or_bld=[x for x in e.list('PrereqOrBuildings')],
            src=cm.rel(e.defined_in) if e.defined_in else '',
            religion=e.get('PrereqReligion') or e.get('ReligionType'),
            pop=e.get('iPrereqPopulation'),
            gates=gates(e, cm),
        )
    json.dump(dict(buildings=out, techs=techx), open(CACHE, 'w', encoding='utf-8'))
    print('cached %d buildings, %d techs' % (len(out), len(techx)))


def load():
    d = json.load(open(CACHE, encoding='utf-8'))
    return d['buildings'], d['techs']


def fmt(t, b, T, back):
    def tx(x):
        if not x:
            return '-'
        v = T.get(x)
        return '%s(x%s%s)' % (x.replace('TECH_', ''), v[0] if v else '?', ' DISABLED' if v and v[2] else '')
    cls = 'WW' if b['wg'] == '1' else ('NW' if b['wp'] == '1' else 'REG')
    return '%-44s %-34s %-3s tech=%s obs=%s cost=%s cats=%s\n      replaced_by=%s replaces=%s src=%s%s' % (
        t, b['name'][:34], cls, tx(b['tech']), tx(b['obs']), b['cost'], ','.join(c.replace('MAPCATEGORY_', '') for c in b['cats']),
        b['repl'], back.get(t, []), b['src'][-48:], (' religion=%s' % b['religion']) if b['religion'] else '')


def main():
    if sys.argv[1] == 'build':
        build()
        return
    B, T = load()
    back = {}
    for t, b in B.items():
        for r in b['repl']:
            back.setdefault(r, []).append(t)
    if sys.argv[1] == 'q':
        pat = re.compile('|'.join(sys.argv[2:]), re.I)
        for t, b in sorted(B.items(), key=lambda kv: (T.get(kv[1]['tech'] or '', (0,))[0], kv[0])):
            if pat.search(t) or pat.search(b['name']):
                print(fmt(t, b, T, back))
    elif sys.argv[1] == 'fwd':
        # forward closure (every building that can replace the given ones, transitively) - what a goal list must hold
        todo, seen = list(sys.argv[2:]), []
        while todo:
            x = todo.pop(0)
            if x in seen or x not in B:
                if x not in B:
                    print('  !! unknown %s' % x)
                continue
            seen.append(x)
            todo += B[x]['repl']
        print('== forward closure of %s: %d members' % (' '.join(sys.argv[2:]), len(seen)))
        for x in seen:
            b = B[x]
            o = T.get(b['obs'] or '', (999,))[0] if b['obs'] else 999
            print('  %-46s %-30s tech x%-4s obs x%-4s %s %s' % (x, b['name'][:30], T.get(b['tech'] or '', ('-',))[0], o,
                                                          ','.join(c.replace('MAPCATEGORY_', '') for c in b['cats'])[:20],
                                                          'WW' if b['wg'] == '1' else ('NW' if b['wp'] == '1' else '')))
            if b.get('gates'):
                print('        gates: %s' % '; '.join('%s=%s' % (k, ','.join(v)[:150]) for k, v in b['gates'].items()))
    elif sys.argv[1] == 'show':
        for x in sys.argv[2:]:
            b = B.get(x)
            if not b:
                print('!! unknown', x)
                continue
            print(fmt(x, b, T, back))
            print('        gates: %s' % '; '.join('%s=%s' % (k, ','.join(v)[:300]) for k, v in b.get('gates', {}).items()))
    elif sys.argv[1] == 'chain':
        for t0 in sys.argv[2:]:
            seen, todo = set(), [t0]
            while todo:
                x = todo.pop()
                if x in seen or x not in B:
                    continue
                seen.add(x)
                todo += B[x]['repl'] + back.get(x, [])
            print('== chain of %s: %d members' % (t0, len(seen)))
            for x in sorted(seen, key=lambda k: T.get(B[k]['tech'] or '', (0,))[0]):
                print('  ' + fmt(x, B[x], T, back))


if __name__ == '__main__':
    main()
