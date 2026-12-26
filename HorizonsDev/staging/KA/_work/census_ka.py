# -*- coding: utf-8 -*-
"""Read-only census for batch KA: every live worker / sea-worker unit, merged over core + module entries.

    python census_ka.py            -> _work/workers_live.tsv (+ a short summary on stdout)

A unit is a WORKER when its merged <Builds> list is not empty. Columns: type, domain, tech, col, era, cost, rate,
moves, mapcats, upgrades, n_builds, farm (carries BUILD_FARM), boat (carries BUILD_FISHING_BOATS or BUILD_HZ_FISH_WEIR),
dead (why), files.  Merge rule as the loader: later entries add list items (Builds, UnitUpgrades unite) and override
scalars that are set.  Module folders not loaded by MLF (zWIP, P2K_Multimaps_Test, Bad_Karma ...) are read from the
MLF control file.
"""
import io, os, re, sys, glob, collections

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def mlf_enabled(folder=None):
    """sub folders the MLF control file of a folder loads (None = the folder has no control file)"""
    p = os.path.join(folder or os.path.join(A, 'Modules'), 'MLF_CIV4ModularLoadingControls.xml')
    if not os.path.isfile(p):
        return None
    s = blank(io.open(p, encoding='latin-1').read())
    on = set()
    for m in re.finditer(r'<Module>\s*<Directory>([^<]+)</Directory>\s*<bLoad>(\d)</bLoad>', s):
        if m.group(2) == '1':
            on.add(m.group(1).strip())
    return on


def loaded_dirs(folder):
    """the folder and every sub folder the nested MLF control files load"""
    out = [folder]
    on = mlf_enabled(folder)
    for d in sorted(os.listdir(folder)):
        p = os.path.join(folder, d)
        if not os.path.isdir(p):
            continue
        if on is not None and d not in on:
            continue
        out += loaded_dirs(p)
    return out


def module_files(kind):
    out = []
    root = os.path.join(A, 'Modules')
    for base in loaded_dirs(root):
        if base == root:
            continue
        for f in os.listdir(base):
            if f.lower().endswith(kind.lower()) and os.path.isfile(os.path.join(base, f)):
                out.append(os.path.join(base, f))
    # loader order: non-zDepend first, zDepend after (by name)
    out.sort(key=lambda p: (os.path.basename(p).lower().startswith('zdepend'), p.lower()))
    return out


def entries(path, info):
    s = blank(io.open(path, encoding='latin-1').read())
    for m in re.finditer(r'<%s>\s*<Type>\s*(\w+)\s*</Type>(.*?)</%s>' % (info, info), s, re.S):
        yield m.group(1), m.group(2)


def tag(body, t):
    m = re.search(r'<%s>\s*([^<]*?)\s*</%s>' % (t, t), body)
    return m.group(1) if m else None


def listof(body, outer, inner):
    m = re.search(r'<%s>(.*?)</%s>' % (outer, outer), body, re.S)
    return re.findall(r'<%s>\s*(\w+)\s*</%s>' % (inner, inner), m.group(1)) if m else []


def techs():
    out = {}
    fs = [os.path.join(A, 'XML', 'Technologies', 'CIV4TechInfos.xml')] + module_files('_CIV4TechInfos.xml')
    for f in fs:
        for t, b in entries(f, 'TechInfo'):
            d = out.setdefault(t, {})
            for k in ('iGridX', 'Era', 'bDisable'):
                v = tag(b, k)
                if v is not None:
                    d[k] = v
    return out


def units():
    fs = sorted(glob.glob(os.path.join(A, 'XML', 'Units', '*CIV4UnitInfos.xml'))) + module_files('_CIV4UnitInfos.xml')
    U = collections.OrderedDict()
    for f in fs:
        rel = os.path.relpath(f, A)
        for t, b in entries(f, 'UnitInfo'):
            d = U.setdefault(t, dict(builds=[], upgrades=[], files=[], mapcats=[]))
            d['files'].append(rel)
            for k in ('Domain', 'PrereqTech', 'iCost', 'iWorkRate', 'iMoves', 'FormationType', 'Description'):
                v = tag(b, k)
                if v:
                    d[k] = v
            for x in listof(b, 'Builds', 'BuildType'):
                if x not in d['builds']:
                    d['builds'].append(x)
            for x in listof(b, 'UnitUpgrades', 'UnitType'):
                if x not in d['upgrades']:
                    d['upgrades'].append(x)
            for x in listof(b, 'MapCategoryTypes', 'MapCategoryType'):
                if x not in d['mapcats']:
                    d['mapcats'].append(x)
            for k in ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier'):
                if re.search(r'<%s>' % k, b):
                    d.setdefault('lossy', set()).add(k)
    return U


def main():
    T = techs()
    U = units()
    rows = []
    for t, d in U.items():
        if not d['builds']:
            continue
        tech = d.get('PrereqTech', '')
        ti = T.get(tech, {})
        dead = []
        if tech == 'TECH_DUMMY':
            dead.append('TECH_DUMMY')
        if ti.get('bDisable') == '1':
            dead.append('tech disabled')
        if d.get('iCost') == '-1':
            dead.append('cost -1')
        rows.append([t, d.get('Domain', ''), tech, ti.get('iGridX', ''), ti.get('Era', ''), d.get('iCost', ''),
                     d.get('iWorkRate', ''), d.get('iMoves', ''), ' '.join(d['mapcats']), ' '.join(d['upgrades']),
                     str(len(d['builds'])), '1' if 'BUILD_FARM' in d['builds'] else '',
                     '1' if ('BUILD_FISHING_BOATS' in d['builds'] or 'BUILD_HZ_FISH_WEIR' in d['builds']) else '',
                     ';'.join(dead), d.get('FormationType', ''), ' '.join(sorted(d.get('lossy', ()))),
                     ' '.join(sorted(set(x for x in d['builds'] if x.startswith('BUILD_HZ_') and False))),
                     ' | '.join(d['files'])])
    hdr = ['type', 'domain', 'tech', 'col', 'era', 'cost', 'rate', 'moves', 'mapcats', 'upgrades', 'n_builds', 'farm',
           'boat', 'dead', 'formation', 'lossy_tags', '-', 'files']
    out = os.path.join(HERE, 'workers_live.tsv')
    with io.open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(hdr) + '\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    print('%d worker units -> %s' % (len(rows), out))


if __name__ == '__main__':
    main()
