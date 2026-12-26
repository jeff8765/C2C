# -*- coding: utf-8 -*-
"""survey_sa.py - survey helper for batch SA (round 5 "Epics", Sagas I).

Builds the merged live model of the mod (core + every MLF-enabled module, INCLUDING the installed Horizons module) with
HorizonsDev/survey/c2c_model.py and writes, into this _work folder:
    sa_techs.tsv      every tech: Type, English, era, gridX, gridY, enabled, Or / And prerequisites
    sa_buildings.tsv  every live building: Type, English, class, cost, tech (+x, era), obsolete tech (+x),
                      ReplacementBuildings (forward), replaced-by (reverse), ObsoletesToBuilding, map categories,
                      in-city / or prerequisites, population prerequisite, bonus, special building, file
    sa_model.pickle   the same data as plain dicts for the generator's self-checks and the verifier
Run once (about a minute); the files are inputs for design work and for verify_sa.py.
"""
import os, sys, pickle, collections

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M


def main():
    m = M.build()
    techs = collections.OrderedDict()
    for t, e in m.techs.items():
        techs[t] = dict(name=M.english(m, e.get('Description')) or '', era=e.get('Era') or '',
                        x=int(e.get('iGridX') or 0), y=int(e.get('iGridY') or 0),
                        enabled=(e.get('bDisable') != '1' and t != 'TECH_DUMMY'),
                        orp=e.list('OrPreReqs'), andp=e.list('AndPreReqs'), cost=e.get('iCost'))
    rev = collections.defaultdict(list)
    bl = collections.OrderedDict()
    for t, e in m.buildings.items():
        repl = []
        if e.el('ReplacementBuildings') is not None:
            repl = [M.txt(x) for x in e.el('ReplacementBuildings').iter() if M.ln(x) == 'BuildingType']
        for r in repl:
            rev[r].append(t)
        cats = e.list('MapCategoryTypes')
        cls = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
        pin = []
        if e.el('PrereqInCityBuildings') is not None:
            pin = [M.txt(x) for x in e.el('PrereqInCityBuildings').iter() if M.ln(x) == 'BuildingType']
        por = []
        if e.el('PrereqOrBuildings') is not None:
            por = [M.txt(x) for x in e.el('PrereqOrBuildings').iter() if M.ln(x) == 'BuildingType']
        pt = e.get('PrereqTech')
        ot = e.get('ObsoleteTech')
        bl[t] = dict(name=M.english(m, e.get('Description')) or '', cls=cls, cost=e.get('iCost'), tech=pt or '',
                     tx=techs[pt]['x'] if pt in techs else -1, era=techs[pt]['era'] if pt in techs else '',
                     tech_on=(pt is None or (pt in techs and techs[pt]['enabled'])),
                     obs=ot or '', ox=techs[ot]['x'] if ot in techs else -1,
                     repl=repl, obs_to=e.get('ObsoletesToBuilding') or '', cats=cats, pin=pin, por=por,
                     pop=e.get('iPrereqPopulation') or '', bonus=e.get('Bonus') or '',
                     special=e.get('SpecialBuildingType') or '', auto=e.get('bAutoBuild') == '1',
                     never_capture=e.get('bNeverCapture') == '1', conquest=e.get('iConquestProb') or '',
                     file=M.rel(e.defined_in), techtypes=e.list('TechTypes'))
    for t in bl:
        bl[t]['replaced_by_rev'] = rev.get(t, [])
    with open(os.path.join(HERE, 'sa_techs.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('Type\tname\tera\tx\ty\tenabled\tOrPreReqs\tAndPreReqs\tiCost\n')
        for t, d in sorted(techs.items(), key=lambda kv: (kv[1]['x'], kv[1]['y'])):
            f.write('%s\t%s\t%s\t%d\t%d\t%d\t%s\t%s\t%s\n' % (t, d['name'], d['era'], d['x'], d['y'], d['enabled'],
                                                         ','.join(d['orp']), ','.join(d['andp']), d['cost']))
    with open(os.path.join(HERE, 'sa_buildings.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        cols = ['name', 'cls', 'cost', 'tech', 'tx', 'era', 'tech_on', 'obs', 'ox', 'repl', 'replaced_by_rev', 'obs_to',
                'cats', 'pin', 'por', 'pop', 'bonus', 'special', 'auto', 'never_capture', 'conquest', 'techtypes', 'file']
        f.write('Type\t' + '\t'.join(cols) + '\n')
        for t, d in bl.items():
            row = []
            for c in cols:
                v = d[c]
                if isinstance(v, list):
                    v = ','.join(v)
                row.append(str(v))
            f.write(t + '\t' + '\t'.join(row) + '\n')
    text = dict((k, v) for k, v in m.text.items())
    with open(os.path.join(HERE, 'sa_model.pickle'), 'wb') as f:
        pickle.dump(dict(techs=techs, buildings=bl, eras=m.eras, text_keys=set(text.keys()),
                         names=dict((k, M.clean_name(v)) for k, v in text.items() if v)), f, protocol=2)
    print('techs %d, buildings %d, text keys %d, leaves %d' % (len(techs), len(bl), len(text), len(m.leaves)))
    print('leaves:', [M.rel(d) for d in m.leaves])
    print('parse notes:', m.parse_notes[:5])


if __name__ == '__main__':
    main()
