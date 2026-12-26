"""Live inventory of the late game (read-only). Writes tsv tables next to this script.
python inv.py
"""
import os, re, sys, json
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cgrep import blank, MOD

SKIP_DIRS = ('p2k_multimaps_test', 'zwip')


def all_files(suffix):
    core, mods = [], []
    for root, dirs, fs in os.walk(MOD):
        low = root.lower()
        if any(('\\' + s) in low or ('/' + s) in low for s in SKIP_DIRS):
            continue
        for f in fs:
            fl = f.lower()
            if not fl.endswith('.xml'):
                continue
            if fl == suffix.lower() or fl.endswith('_' + suffix.lower()):
                p = os.path.join(root, f)
                (mods if '\\modules\\' in p.lower().replace('/', '\\') else core).append(p)
    return sorted(core) + sorted(mods)


def strip_ns(e):
    for el in e.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return e


def parse(p):
    with open(p, 'rb') as fh:
        raw = fh.read()
    try:
        t = raw.decode('utf-8')
    except UnicodeDecodeError:
        t = raw.decode('latin-1')
    t = blank(t)
    t = re.sub(r'^\s*<\?xml[^>]*\?>', '', t)
    return strip_ns(ET.fromstring(t.encode('utf-8')))


def entries(suffix, tag):
    out = []
    for p in all_files(suffix):
        try:
            r = parse(p)
        except Exception as ex:
            print('PARSE FAIL', p, ex)
            continue
        for e in r.iter(tag):
            ty = e.findtext('Type')
            if ty:
                out.append((ty.strip(), e, os.path.relpath(p, MOD)))
    return out


def txt(e, path, default=''):
    v = e.findtext(path)
    return v.strip() if v is not None and v.strip() else default


def lst(e, path):
    return [x.text.strip() for x in e.findall(path) if x.text and x.text.strip()]


def load_texts():
    d = {}
    for root, dirs, fs in os.walk(os.path.join(MOD, 'XML', 'GameText')):
        for f in fs:
            if not f.lower().endswith('.xml'):
                continue
            try:
                r = parse(os.path.join(root, f))
            except Exception:
                continue
            for e in r.iter('TEXT'):
                k = e.findtext('Tag')
                en = e.find('English')
                if k is None or en is None:
                    continue
                s = en.text
                if s is None:
                    s = en.findtext('Text') or ''
                d[k.strip()] = s.strip()
    return d


def main():
    TX = load_texts()
    name = lambda k: TX.get(k, k)
    # ---------------- techs
    techs = {}
    order = []
    for ty, e, f in entries('CIV4TechInfos.xml', 'TechInfo'):
        rec = techs.get(ty)
        new = dict(Type=ty, file=f, Era=txt(e, 'Era'), iCost=txt(e, 'iCost', '0'), x=txt(e, 'iGridX', '0'),
                   y=txt(e, 'iGridY', '0'), disable=txt(e, 'bDisable', '0'), Or=lst(e, 'OrPreReqs/PrereqTech'),
                   And=lst(e, 'AndPreReqs/PrereqTech'), desc=name(txt(e, 'Description')))
        if rec is None:
            techs[ty] = new
            order.append(ty)
        else:
            for k, v in new.items():
                if k in ('Or', 'And'):
                    rec[k] = rec[k] + [x for x in v if x not in rec[k]]
                elif v not in ('', '0') and k != 'file':
                    rec[k] = v
            rec['file'] += ' +' + f
    enabled = lambda t: t in techs and techs[t]['disable'] != '1'
    # ---------------- buildings
    blds = {}
    for ty, e, f in entries('CIV4BuildingInfos.xml', 'BuildingInfo'):
        new = dict(Type=ty, file=f, tech=txt(e, 'PrereqTech'), techs=lst(e, 'TechTypes/PrereqTech'),
                   cost=txt(e, 'iCost', ''), maxg=txt(e, 'iMaxGlobalInstances', ''), maxp=txt(e, 'iMaxPlayerInstances', ''),
                   maxt=txt(e, 'iMaxTeamInstances', ''),
                   obs=txt(e, 'ObsoleteTech'), desc=name(txt(e, 'Description')), descKey=txt(e, 'Description'),
                   vt=[(x.findtext('VictoryType'), x.findtext('iThreshold')) for x in e.findall('VictoryThresholds/VictoryThreshold')],
                   vp=txt(e, 'VictoryPrereq'), vote=txt(e, 'DiploVoteType'), proj=lst(e, 'PrereqProjects/PrereqProject/ProjectType'),
                   cats=lst(e, 'MapCategoryTypes/MapCategoryType'), force=txt(e, 'bForceOverwrite', '0'))
        if ty not in blds or new['force'] == '1':
            blds[ty] = new
        else:
            rec = blds[ty]
            for k, v in new.items():
                if v and v != '0' and k not in ('file', 'force'):
                    rec[k] = v
            rec['file'] += ' +' + f
    # ---------------- units / civics / projects
    units = {}
    for ty, e, f in entries('CIV4UnitInfos.xml', 'UnitInfo'):
        rec = units.setdefault(ty, dict(Type=ty, file=f, tech='', techs=[], desc=''))
        if txt(e, 'PrereqTech'):
            rec['tech'] = txt(e, 'PrereqTech')
        rec['techs'] += lst(e, 'TechTypes/PrereqTech')
        if txt(e, 'Description'):
            rec['desc'] = name(txt(e, 'Description'))
    civics = {}
    for ty, e, f in entries('CIV4CivicInfos.xml', 'CivicInfo'):
        rec = civics.setdefault(ty, dict(Type=ty, file=f, tech='', desc=''))
        if txt(e, 'TechPrereq'):
            rec['tech'] = txt(e, 'TechPrereq')
        if txt(e, 'Description'):
            rec['desc'] = name(txt(e, 'Description'))
    projects = {}
    for ty, e, f in entries('CIV4ProjectInfo.xml', 'ProjectInfo'):
        d = dict(Type=ty, file=f, tech=txt(e, 'TechPrereq'), cost=txt(e, 'iCost'), desc=name(txt(e, 'Description')),
                 vp=txt(e, 'VictoryPrereq'), maxg=txt(e, 'iMaxGlobalInstances', ''), maxt=txt(e, 'iMaxTeamInstances', ''),
                 space=txt(e, 'bSpaceship', '0'), anyone=txt(e, 'AnyoneProjectPrereq'),
                 needed=[(x.findtext('ProjectType'), x.findtext('iNeeded')) for x in e.findall('PrereqProjects/PrereqProject')],
                 vt=[(x.findtext('VictoryType'), x.findtext('iThreshold'), x.findtext('iMinThreshold')) for x in e.findall('VictoryThresholds/VictoryThreshold')],
                 vmin=[(x.findtext('VictoryType'), x.findtext('iThreshold')) for x in e.findall('VictoryMinThresholds/VictoryMinThreshold')],
                 delay=txt(e, 'iVictoryDelayPercent', ''), succ=txt(e, 'iSuccessRate', ''),
                 tags=sorted(set(c.tag for c in e)))
        projects[ty] = d
    # ---------------- unlock counts
    def techs_of_building(b):
        s = set([b['tech']] if b['tech'] else []) | set(b['techs'])
        return s
    unl = {}
    for t in techs:
        unl[t] = dict(b=[], u=[], c=[], p=[])
    for b in blds.values():
        for t in techs_of_building(b):
            if t in unl:
                unl[t]['b'].append(b['Type'])
    for u in units.values():
        for t in set(([u['tech']] if u['tech'] else []) + u['techs']):
            if t in unl:
                unl[t]['u'].append(u['Type'])
    for c in civics.values():
        if c['tech'] in unl:
            unl[c['tech']]['c'].append(c['Type'])
    for p in projects.values():
        if p['tech'] in unl:
            unl[p['tech']]['p'].append(p['Type'])
    # ---------------- outputs
    late = [t for t in order if techs[t]['Era'] in ('C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC') and enabled(t)]
    late.sort(key=lambda t: (int(techs[t]['x']), int(techs[t]['y'])))
    with open(os.path.join(HERE, 'late_techs.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('era\tx\ty\tType\tname\tiCost\tOr\tAnd\tnB\tnU\tnC\tnP\tprojects\tcivics\tR7\n')
        for t in late:
            r = techs[t]
            u = unl[t]
            fh.write('\t'.join([r['Era'].replace('C2C_ERA_', ''), r['x'], r['y'], t, r['desc'], r['iCost'],
                                ','.join(x.replace('TECH_', '') for x in r['Or']), ','.join(x.replace('TECH_', '') for x in r['And']),
                                str(len(u['b'])), str(len(u['u'])), str(len(u['c'])), str(len(u['p'])),
                                ','.join(u['p']), ','.join(u['c']), 'R7' if t.startswith('TECH_HZ_') else '']) + '\n')
    with open(os.path.join(HERE, 'projects.tsv'), 'w', encoding='utf-8') as fh:
        for p in projects.values():
            te = p['tech']
            st = 'ENABLED' if enabled(te) else ('DISABLED' if te in techs else 'NO-TECH:' + te)
            if te in techs:
                st += ' %s x%s' % (techs[te]['Era'].replace('C2C_ERA_', ''), techs[te]['x'])
            fh.write('\t'.join(str(x) for x in [p['Type'], p['desc'], p['file'], te, st, p['cost'], p['vp'], 'maxg=' + p['maxg'],
                                                'maxt=' + p['maxt'], 'space=' + p['space'], 'anyone=' + p['anyone'],
                                                'needed=%s' % p['needed'], 'vt=%s' % p['vt'], 'vmin=%s' % p['vmin'],
                                                'delay=' + p['delay'], 'succ=' + p['succ']]) + '\n')
    with open(os.path.join(HERE, 'project_tags.txt'), 'w', encoding='utf-8') as fh:
        allt = {}
        for p in projects.values():
            for t in p['tags']:
                allt[t] = allt.get(t, 0) + 1
        for t in sorted(allt):
            fh.write('%s\t%d\n' % (t, allt[t]))
    with open(os.path.join(HERE, 'buildings_late.tsv'), 'w', encoding='utf-8') as fh:
        for b in blds.values():
            ts = techs_of_building(b)
            if not ts:
                continue
            eras = set(techs[t]['Era'] for t in ts if t in techs)
            if not (eras & set(['C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC'])):
                continue
            dead = [t for t in ts if not enabled(t)]
            fh.write('\t'.join([b['Type'], b['desc'], b['file'], b['tech'], ','.join(b['techs']), b['cost'], 'g' + b['maxg'],
                                'p' + b['maxp'], 'DEAD' if dead else '', ','.join(b['cats']), str(b['vt']), b['vp']]) + '\n')
    with open(os.path.join(HERE, 'capstone.txt'), 'w', encoding='utf-8') as fh:
        u = unl['TECH_KARDASHEV_ASCENSION']
        for k in 'bucp':
            fh.write('%s: %s\n' % (k, ', '.join(u[k])))
        r = techs['TECH_KARDASHEV_ASCENSION']
        fh.write('tech: %s\n' % r)
        # techs that need the capstone
        for t in order:
            if 'TECH_KARDASHEV_ASCENSION' in techs[t]['Or'] + techs[t]['And']:
                fh.write('needed by tech %s disabled=%s\n' % (t, techs[t]['disable']))
    json.dump(dict(techs=techs), open(os.path.join(HERE, 'techs.json'), 'w'), indent=0)
    # column summary
    cols = {}
    for t in order:
        if enabled(t):
            cols.setdefault(int(techs[t]['x']), []).append(t)
    with open(os.path.join(HERE, 'columns.txt'), 'w', encoding='utf-8') as fh:
        for x in sorted(cols):
            if x >= 105:
                fh.write('%d\t%s\t%s\n' % (x, techs[cols[x][0]]['Era'], ' '.join(c.replace('TECH_', '') for c in cols[x])))
    print('techs', len(techs), 'enabled', sum(1 for t in techs if enabled(t)), 'late enabled', len(late))
    print('buildings', len(blds), 'units', len(units), 'civics', len(civics), 'projects', len(projects))


if __name__ == '__main__':
    main()
