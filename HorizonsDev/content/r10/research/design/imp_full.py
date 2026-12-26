"""Round 10 design helper (read only): full view of the live improvements.

python imp_full.py <mod root> tags                 -> how many live improvements use each schema tag (non-default)
python imp_full.py <mod root> show <regex>         -> every tag of the matching Types, with file and line
python imp_full.py <mod root> totals [regex]       -> yields when built / with every technology / best resource / best route
python imp_full.py <mod root> builds <regex>       -> build infos (time, cost, techs) and the units that carry them
python imp_full.py <mod root> terrains             -> terrain and feature yields (core files)
Merge rule used for a Type that appears in several files (core first, then modules in sorted order): a later entry's
non-empty scalar replaces, lists (tech yields, bonus structs, terrains, features) are united. This follows the census.
"""
import sys, os, re, glob
import xml.etree.ElementTree as ET

root = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else 'tags'
arg = sys.argv[3] if len(sys.argv) > 3 else '.'


def strip(tag):
    return tag.split('}')[-1]


def line_index(path):
    """Type -> line number of its <Type> line, comments blanked."""
    out = {}
    try:
        t = open(path, encoding='latin-1').read()
    except Exception:
        return out
    t = re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), t, flags=re.S)
    for i, ln in enumerate(t.split('\n'), 1):
        m = re.search(r'<Type>([A-Z0-9_]+)</Type>', ln)
        if m and m.group(1) not in out:
            out[m.group(1)] = i
    return out


def files_of(core_rel, pattern):
    fs = [os.path.join(root, core_rel)] + sorted(glob.glob(os.path.join(root, 'Assets/Modules/**/' + pattern), recursive=True))
    return [f for f in fs if os.path.isfile(f) and '/zWIP/' not in f.replace('\\', '/')]


def short(f):
    f = f.replace('\\', '/')
    return f.split('/Assets/')[-1]


def flat(e, pre=''):
    """leaf path -> list of texts"""
    out = []
    for c in e:
        name = pre + strip(c.tag)
        if len(c):
            out.extend(flat(c, name + '/'))
        else:
            out.append((name, (c.text or '').strip()))
    return out


def ints(e, name):
    for c in e:
        if strip(c.tag) == name:
            v = [int((x.text or '0').strip() or 0) for x in c]
            return (v + [0, 0, 0])[:3]
    return [0, 0, 0]


def text(e, name, d=''):
    for c in e:
        if strip(c.tag) == name:
            return (c.text or '').strip()
    return d


imps = {}   # type -> dict
order = []
for f in files_of('Assets/XML/Terrain/CIV4ImprovementInfos.xml', '*CIV4ImprovementInfos.xml'):
    li = line_index(f)
    try:
        tree = ET.parse(f)
    except Exception as ex:
        print('PARSE FAIL', f, ex)
        continue
    for imp in tree.iter():
        if strip(imp.tag) != 'ImprovementInfo':
            continue
        typ = text(imp, 'Type')
        d = imps.get(typ)
        if d is None:
            d = {'type': typ, 'src': [], 'elems': [], 'y': [0, 0, 0], 'river': [0, 0, 0], 'irr': [0, 0, 0], 'tech': [], 'bonus': {}, 'route': {},
                 'scal': {}, 'terr': [], 'feat': [], 'pm': 0, 'mapcat': []}
            imps[typ] = d
            order.append(typ)
        d['src'].append('%s:%s' % (short(f), li.get(typ, '?')))
        d['elems'].append(imp)
        for c in imp:
            n = strip(c.tag)
            if n == 'YieldChanges' and any(ints(imp, n)):
                d['y'] = ints(imp, n)
            elif n == 'RiverSideYieldChange' and any(ints(imp, n)):
                d['river'] = ints(imp, n)
            elif n == 'IrrigatedYieldChange' and any(ints(imp, n)):
                d['irr'] = ints(imp, n)
            elif n == 'TechYieldChanges':
                for ty in c:
                    d['tech'].append((text(ty, 'PrereqTech'), ints(ty, 'TechYields')))
            elif n == 'BonusTypeStructs':
                for b in c:
                    bt = text(b, 'BonusType')
                    d['bonus'][bt] = {'y': ints(b, 'YieldChanges'), 'trade': text(b, 'bBonusTrade', '0'), 'valid': text(b, 'bBonusMakesValid', '0'),
                                      'disc': text(b, 'iDiscoverRand', '0'), 'obs': text(b, 'bObsoleteBonusMakesValid', '0'), 'depl': text(b, 'iDepletionRand', '0')}
            elif n == 'RouteYieldChanges':
                for r in c:
                    d['route'][text(r, 'RouteType')] = ints(r, 'RouteYields')
            elif n == 'TerrainMakesValids':
                for t in c:
                    if text(t, 'bMakesValid', '0') == '1':
                        tt = text(t, 'TerrainType').replace('TERRAIN_', '')
                        if tt not in d['terr']:
                            d['terr'].append(tt)
            elif n == 'FeatureMakesValids':
                for t in c:
                    if text(t, 'bMakesValid', '0') == '1':
                        tt = text(t, 'FeatureType').replace('FEATURE_', '')
                        if tt not in d['feat']:
                            d['feat'].append(tt)
            elif n == 'PropertyManipulators':
                d['pm'] = len(list(c))
            elif n == 'MapCategoryTypes':
                d['mapcat'] = [(x.text or '').strip() for x in c]
            elif not len(c):
                v = (c.text or '').strip()
                if v not in ('', '0', 'NONE') or n in ('iAirBombDefense',):
                    d['scal'][n] = v
            else:
                d['scal'][n] = '(list %d)' % len(list(c))


def total(d):
    t = list(d['y'])
    for _, y in d['tech']:
        t = [a + b for a, b in zip(t, y)]
    return t


def fmt(y):
    return '%d/%d/%d' % tuple(y)


if mode == 'tags':
    cnt = {}
    ex = {}
    for typ in order:
        d = imps[typ]
        seen = set()
        for e in d['elems']:
            for c in e:
                n = strip(c.tag)
                v = (c.text or '').strip()
                if len(c) or v not in ('', '0', 'NONE'):
                    if len(c) and not any(((x.text or '').strip() not in ('', '0', 'NONE')) or len(x) for x in c):
                        continue
                    seen.add(n)
        for n in seen:
            cnt[n] = cnt.get(n, 0) + 1
            ex.setdefault(n, []).append(typ.replace('IMPROVEMENT_', ''))
    for n in sorted(cnt, key=lambda k: -cnt[k]):
        print('%4d %-36s e.g. %s' % (cnt[n], n, ' '.join(ex[n][:4])))
    print('improvements', len(order))
elif mode == 'show':
    pat = re.compile(arg)
    for typ in order:
        if not pat.search(typ):
            continue
        d = imps[typ]
        print('==', typ, ' | '.join(d['src']))
        print('   yields', fmt(d['y']), 'river', fmt(d['river']), 'irrigated', fmt(d['irr']), 'ALL TECH', fmt(total(d)))
        for t, y in d['tech']:
            print('   tech', t, fmt(y))
        print('   scalars', ' '.join('%s=%s' % kv for kv in sorted(d['scal'].items()) if kv[0] not in ('Type', 'Description', 'Civilopedia', 'ArtDefineTag', 'Help')))
        print('   terrains', ' '.join(d['terr']), '| features', ' '.join(d['feat']), '| mapcat', d['mapcat'], '| propmanip', d['pm'])
        if d['route']:
            print('   routes', ' '.join('%s %s' % (k.replace('ROUTE_', ''), fmt(v)) for k, v in d['route'].items()))
        if d['bonus']:
            bs = sorted(d['bonus'].items(), key=lambda kv: -(kv[1]['y'][0] * 10 + kv[1]['y'][1] * 8 + kv[1]['y'][2] * 6))
            print('   bonuses %d: ' % len(bs) + ' '.join('%s %s%s' % (k.replace('BONUS_', ''), fmt(v['y']), '' if v['trade'] == '1' else '(no trade)') for k, v in bs[:8]))
elif mode == 'totals':
    pat = re.compile(arg)
    rows = []
    for typ in order:
        if not pat.search(typ):
            continue
        d = imps[typ]
        if 'bGraphicalOnly' in d['scal']:
            continue
        t = total(d)
        bb = [0, 0, 0]
        bn = '-'
        for k, v in d['bonus'].items():
            if v['y'][0] * 10 + v['y'][1] * 8 + v['y'][2] * 6 > bb[0] * 10 + bb[1] * 8 + bb[2] * 6:
                bb = v['y']
                bn = k.replace('BONUS_', '')
        br = [0, 0, 0]
        for k, v in d['route'].items():
            if sum(v) > sum(br):
                br = v
        ai = t[0] * 10 + t[1] * 8 + t[2] * 6
        rows.append((ai, typ.replace('IMPROVEMENT_', ''), fmt(d['y']), fmt(t), fmt(bb), bn, fmt(br), text(d['elems'][0], 'PrereqTech').replace('TECH_', '')))
    rows.sort(reverse=True)
    print('%-30s %-9s %-9s %-5s %-9s %-18s %-7s %s' % ('type', 'built', 'alltech', 'AIval', 'bestbonus', 'bonus', 'route', 'tech'))
    for ai, n, y, t, bb, bn, br, pt in rows:
        print('%-30s %-9s %-9s %-5d %-9s %-18s %-7s %s' % (n, y, t, ai, bb, bn, br, pt))
elif mode == 'builds':
    pat = re.compile(arg)
    builds = {}
    for f in files_of('Assets/XML/Units/CIV4BuildInfos.xml', '*CIV4BuildInfos.xml'):
        li = line_index(f)
        try:
            tree = ET.parse(f)
        except Exception as ex:
            print('PARSE FAIL', f, ex)
            continue
        for b in tree.iter():
            if strip(b.tag) == 'BuildInfo':
                ty = text(b, 'Type')
                e = builds.setdefault(ty, {'src': [], 'imp': '', 'tech': '', 'obs': '', 'time': '', 'cost': '', 'kill': '', 'feat': []})
                e['src'].append('%s:%s' % (short(f), li.get(ty, '?')))
                for k, tag in (('imp', 'ImprovementType'), ('tech', 'PrereqTech'), ('obs', 'ObsoleteTech'), ('time', 'iTime'), ('cost', 'iCost'), ('kill', 'bKill'), ('route', 'RouteType')):
                    v = text(b, tag)
                    if v and v != 'NONE':
                        e[k] = v
                for c in b:
                    if strip(c.tag) == 'FeatureStructs':
                        for fs in c:
                            e['feat'].append((text(fs, 'FeatureType').replace('FEATURE_', ''), text(fs, 'PrereqFeatureTech').replace('TECH_', ''), text(fs, 'iTime'), text(fs, 'bRemove')))
    units = {}
    ufiles = sorted(glob.glob(os.path.join(root, 'Assets/XML/Units/*CIV4UnitInfos.xml'))) + files_of('Assets/XML/Units/CIV4UnitInfos.xml', '*CIV4UnitInfos.xml')[1:]
    for f in ufiles:
        try:
            tree = ET.parse(f)
        except Exception as ex:
            print('PARSE FAIL', f, ex)
            continue
        for u in tree.iter():
            if strip(u.tag) == 'UnitInfo':
                ut = text(u, 'Type')
                for c in u:
                    if strip(c.tag) == 'Builds':
                        for b in c:
                            bt = text(b, 'BuildType') or (b.text or '').strip()
                            if bt:
                                units.setdefault(bt, [])
                                if ut not in units[bt]:
                                    units[bt].append(ut)
    for ty, e in builds.items():
        if not (pat.search(ty) or pat.search(e['imp'])):
            continue
        print('==', ty, '->', e['imp'], 'tech', e['tech'], 'obsolete', e['obs'], 'iTime', e['time'], 'iCost', e['cost'], 'kill', e['kill'], '|', ' ; '.join(e['src']))
        us = units.get(ty, [])
        print('   units %d: %s' % (len(us), ' '.join(x.replace('UNIT_', '') for x in us)))
        if e['feat']:
            rem = [x for x in e['feat'] if x[3] == '1']
            print('   features removed %d of %d listed: %s' % (len(rem), len(e['feat']), ' '.join('%s(%s,%s)' % x[:3] for x in rem[:30])))
elif mode == 'terrains':
    for rel, tagname, key in (('Assets/XML/Terrain/CIV4TerrainInfos.xml', 'TerrainInfo', 'Yields'), ('Assets/XML/Terrain/CIV4FeatureInfos.xml', 'FeatureInfo', 'YieldChanges')):
        for f in files_of(rel, '*' + os.path.basename(rel)):
            tree = ET.parse(f)
            for t in tree.iter():
                if strip(t.tag) == tagname:
                    print('%-14s %-34s %-9s hills %-9s %s' % (tagname, text(t, 'Type'), fmt(ints(t, key)), fmt(ints(t, 'HillsYieldChange')) if tagname == 'TerrainInfo' else '-', short(f)[-40:]))
