# -*- coding: utf-8 -*-
"""Round 14 as ONE unit (r14-tools, Stage B preparation; read only): facts the per-batch validator cannot see.

    python -B round_facts_r14.py [refs.json]      (default: _round\\hz_refs_now.json, else hz_refs_r14.json)

1. Types, text keys and art ids defined twice across the 41 batches, or already live in the game as it is now.
2. Building prerequisites in column order: every building a round-14 building requires (PrereqAmountBuildings,
   PrereqInCityBuildings, PrereqBuilding, the cheapest-column option of PrereqOrBuildings) is available at or before
   the column of its own main technology; ObsoletesToBuilding targets are available by the ObsoleteTech; replacers
   (ReplacementBuildings) not earlier than the building they replace; every named building exists.
   Columns are AFTER the weave (x_new of plan\\techs_r14.tsv; live columns shifted by the seven new era-end columns).
3. Totals per kind and era (techs, ordinary buildings, World Wonders, National Wonders, civics) against the plan.
Output: findings + tables on stdout; exit 0.
"""
import collections
import csv
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
T = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(T)
S = os.path.join(R14, 'staging')
P = os.path.join(R14, 'plan')
NEW_COLS_AFTER = [46, 60, 77, 95, 119, 119, 119]     # CONTENT_PLAN_R14: seven new columns after these live columns
ERA_ORDER = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
             'NANOTECH', 'TRANSHUMAN', 'GALACTIC', 'COSMIC', 'TRANSCENDENT', 'FUTURE']
WONDER_BATCH = dict(zip(['W1', 'W2', 'W3', 'W4', 'W5', 'W6'], ['ZP', 'ZQ', 'ZR', 'ZS', 'ZT', 'ZU']))
INFILL_BATCH = dict(zip(['F1', 'F2', 'F3', 'F4', 'F5', 'F6'], ['ZI', 'ZJ', 'ZK', 'ZL', 'ZM', 'ZN']))
CIVIC_BATCH = dict(zip(['V1', 'V2', 'V3'], ['ZV', 'ZW', 'ZX']))
SAMPLE = []


def local(t):
    return t.split('}')[-1]


def tsv(p):
    with io.open(p, encoding='utf-8') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def txt(e):
    return (e.text or '').strip() if e is not None else ''


def child(e, name):
    for c in e:
        if local(c.tag) == name:
            return c
    return None


def era_word(s):
    s = (s or '').upper().replace('C2C_ERA_', '')
    return 'GALACTIC' if s == 'STELLAR' else s


def main(argv):
    refs_p = argv[0] if argv else os.path.join(T, '_round', 'hz_refs_now.json')
    if not os.path.isfile(refs_p):
        refs_p = os.path.join(T, 'hz_refs_r14.json')
    R = json.load(io.open(refs_p, encoding='utf-8'))
    live_types, live_keys = set(R['types']), set(R['text_keys'])
    plan = {r['type']: r for r in tsv(os.path.join(P, 'techs_r14.tsv'))}
    find = []

    def shift(gx):
        return gx + sum(1 for p in NEW_COLS_AFTER if p < gx)

    def tcol(t):
        if t in plan:
            return int(plan[t]['x_new'])
        r = R['techs'].get(t)
        if r is None or r.get('gx') is None:
            return None
        return shift(int(r['gx']))

    def tera(t):
        if t in plan:
            return era_word(plan[t]['era'])
        r = R['techs'].get(t)
        return era_word(r.get('era')) if r else '?'

    batches = sorted(d for d in os.listdir(S) if re.match(r'^[A-Z]{2}$', d))
    bld, civ, keys, types = {}, {}, collections.defaultdict(list), collections.defaultdict(list)
    for b in batches:
        for base, ds, fs in os.walk(os.path.join(S, b)):
            ds[:] = [d for d in ds if not d.startswith('_')]
            for f in fs:
                if not f.lower().endswith('.xml'):
                    continue
                p = os.path.join(base, f)
                root = ET.parse(p).getroot()
                for e in root.iter():
                    n = local(e.tag)
                    if n in ('BuildingInfo', 'CivicInfo'):
                        t = txt(child(e, 'Type'))
                        types[t].append(b)
                        (bld if n == 'BuildingInfo' else civ)[t] = (b, e)
                    elif n == 'TEXT':
                        k = txt(child(e, 'Tag'))
                        keys[k].append(b)
    # 1. defined twice / live
    for t, bs in sorted(types.items()):
        if len(bs) > 1:
            find.append('TYPE-TWICE %s in %s' % (t, ' '.join(bs)))
        if t in live_types:
            find.append('TYPE-LIVE %s (%s) is already a live Type in the game as it is now' % (t, bs[0]))
    for k, bs in sorted(keys.items()):
        if len(bs) > 1:
            find.append('TEXT-TWICE %s in %s' % (k, ' '.join(bs)))
        if k in live_keys:
            find.append('TEXT-LIVE %s (%s) is already a live text key' % (k, bs[0]))
    art = collections.defaultdict(list)
    art_rows = 0
    for b in batches:
        for p in (os.path.join(S, b, '_work', 'art_%s.tsv' % b), os.path.join(S, b, 'art_%s.tsv' % b)):
            if os.path.isfile(p):
                for r in tsv(p):
                    art[(r['id'], r['kind'])].append(b)
                    art_rows += 1
                break
        else:
            find.append('ART-TABLE %s has no art table' % b)
    for (i, k), bs in sorted(art.items()):
        if len(bs) > 1:
            find.append('ART-TWICE %s (%s) in %s' % (i, k, ' '.join(bs)))
    # buttons: every staged item's Button names an icon id of its own batch's table
    icon_ids = {}
    for (i, k), bs in art.items():
        if k == 'icon':
            icon_ids.setdefault(i, bs[0])
    for t, (b, e) in sorted(list(bld.items()) + list(civ.items())):
        btn = txt(child(e, 'Button'))
        aid = os.path.splitext(os.path.basename(btn))[0].lower() if btn else ''
        if not btn:
            art_def = txt(child(e, 'ArtDefineTag'))
            aid = ('hz_' + art_def.split('ART_DEF_BUILDING_HZ_', 1)[1].lower()) if 'ART_DEF_BUILDING_HZ_' in art_def else ''
        if aid and txt(child(e, 'iMaxGlobalInstances')) == '1' and (aid, 'splash') not in art:
            find.append('ART-NO-SPLASH %s (%s): a World Wonder without a splash row for %s' % (t, b, aid))
        if aid and aid not in icon_ids:
            find.append('ART-NO-ROW %s (%s): picture id %s is in no art table' % (t, b, aid))
        elif aid and icon_ids[aid] != b:
            find.append('ART-OTHER %s (%s): picture id %s is in %s\'s art table' % (t, b, aid, icon_ids[aid]))
    # 2. columns
    def bcol(x):
        if x in bld:
            return tcol(txt(child(bld[x][1], 'PrereqTech')))
        r = R['buildings'].get(x)
        if r is None:
            return 'missing'
        return tcol(r.get('tech')) if r.get('tech') not in (None, '', 'NONE') else 0

    n_req = 0
    for t, (b, e) in sorted(bld.items()):
        me = tcol(txt(child(e, 'PrereqTech')))
        if me is None:
            find.append('COL-UNKNOWN %s (%s): main technology %s has no column' % (t, b, txt(child(e, 'PrereqTech'))))
            continue
        reqs = []
        pa = child(e, 'PrereqAmountBuildings')
        if pa is not None:
            reqs += [('PrereqAmountBuildings', txt(child(x, 'BuildingType'))) for x in pa]
        for tag in ('PrereqInCityBuildings',):
            c = child(e, tag)
            if c is not None:
                reqs += [(tag, txt(x)) for x in c]
        pb = txt(child(e, 'PrereqBuilding'))
        if pb and pb != 'NONE':
            reqs.append(('PrereqBuilding', pb))
        for tag, x in reqs:
            n_req += 1
            c = bcol(x)
            SAMPLE.append('%s col %s <%s> %s col %s' % (t, me, tag, x, c))
            if c is None:
                find.append('REQ-NOCOL %s (%s) <%s> %s: its technology has no column' % (t, b, tag, x))
            if c == 'missing':
                find.append('REQ-MISSING %s (%s) <%s> %s: no such building (round 14 or live)' % (t, b, tag, x))
            elif c is not None and c > me:
                find.append('REQ-LATER %s (%s, column %d) <%s> %s comes at column %d' % (t, b, me, tag, x, c))
        po = child(e, 'PrereqOrBuildings')
        if po is not None:
            opts = [txt(x) for x in po]
            n_req += 1
            cs = [(bcol(x), x) for x in opts]
            for c, x in cs:
                if c == 'missing':
                    find.append('REQ-MISSING %s (%s) <PrereqOrBuildings> %s: no such building' % (t, b, x))
            ok = [c for c, x in cs if isinstance(c, int)]
            if ok and min(ok) > me:
                find.append('REQ-LATER %s (%s, column %d) <PrereqOrBuildings> the earliest option comes at column %d (%s)'
                            % (t, b, me, min(ok), ' '.join(opts)))
        ot = txt(child(e, 'ObsoleteTech'))
        ob = txt(child(e, 'ObsoletesToBuilding'))
        if ot and ot != 'NONE':
            oc = tcol(ot)
            if oc is not None and oc <= me:
                find.append('OBS-EARLY %s (%s, column %d) obsoletes at %s column %d' % (t, b, me, ot, oc))
            if ob and ob != 'NONE':
                c = bcol(ob)
                if c == 'missing':
                    find.append('OBS-MISSING %s (%s) ObsoletesToBuilding %s: no such building' % (t, b, ob))
                elif isinstance(c, int) and oc is not None and c > oc:
                    find.append('OBS-GAP %s (%s) obsoletes at %s (column %d) into %s, available only at column %d'
                                % (t, b, ot, oc, ob, c))
        elif ob and ob != 'NONE':
            find.append('OBS-NOTECH %s (%s) has ObsoletesToBuilding %s but no ObsoleteTech' % (t, b, ob))
        rb = child(e, 'ReplacementBuildings')
        if rb is not None:
            for x in rb:
                x = txt(x)
                c = bcol(x)
                if c == 'missing':
                    find.append('REPL-MISSING %s (%s) ReplacementBuildings %s: no such building' % (t, b, x))
                elif isinstance(c, int) and c < me:
                    find.append('REPL-EARLY %s (%s, column %d) is replaced by %s from column %d (built dead where the '
                                'replacer stands)' % (t, b, me, x, c))
    # civic: main tech column (cut-off is the validator's); civic building effects are not prerequisites
    # 3. totals
    def bkind(e):
        if txt(child(e, 'iMaxGlobalInstances')) == '1':
            return 'WW'
        if txt(child(e, 'iMaxPlayerInstances')) == '1':
            return 'NW'
        return 'REG'

    stag = collections.Counter()
    for t, (b, e) in bld.items():
        grp = 'thread' if b[0] in 'JN' else ('wonders' if b in WONDER_BATCH.values() else 'infill')
        stag[(grp, bkind(e), tera(txt(child(e, 'PrereqTech'))))] += 1
    for t, (b, e) in civ.items():
        stag[('civics', 'CIVIC', tera(txt(child(e, 'TechPrereq'))))] += 1
    staged_techs = {}
    for b in batches:
        p = os.path.join(S, b, 'techs_%s.tsv' % b)
        if os.path.isfile(p):
            for r in tsv(p):
                staged_techs[r['type']] = b
    for t, b in staged_techs.items():
        stag[('thread', 'TECH', tera(t))] += 1
    for t in plan:
        if t not in staged_techs:
            find.append('TECH-NOT-STAGED %s (plan thread %s) has no row in any techs_<B>.tsv' % (t, plan[t]['thread']))
        elif staged_techs[t] != plan[t]['thread']:
            find.append('TECH-OTHER-BATCH %s: plan thread %s, staged in %s' % (t, plan[t]['thread'], staged_techs[t]))
    for t in staged_techs:
        if t not in plan:
            find.append('TECH-NOT-PLANNED %s staged in %s' % (t, staged_techs[t]))
    pl = collections.Counter()
    for t, r in plan.items():
        pl[('thread', 'TECH', era_word(r['era']))] += 1
    for r in tsv(os.path.join(P, 'thread_buildings_r14.tsv')):
        pl[('thread', r['kind'], tera(r['tech']))] += 1
    for r in tsv(os.path.join(P, 'wonders_r14.tsv')):
        if r['slot'] == 'main':
            pl[('wonders', 'WW', tera(r['tech']))] += 1
    for r in tsv(os.path.join(P, 'infill_r14.tsv')):
        pl[('infill', 'REG', tera(r['tech']))] += 1
    for r in tsv(os.path.join(P, 'civics_r14.tsv')):
        pl[('civics', 'CIVIC', tera(r['tech']))] += 1
    print('== round 14 as one unit: %d batches, %d buildings, %d civics, %d techs staged, %d text keys, %d art rows; '
          'refs %s' % (len(batches), len(bld), len(civ), len(staged_techs), len(keys), art_rows, os.path.basename(refs_p)))
    print('   %d building requirements checked in column order (columns after the weave); e.g. %s'
          % (n_req, ' | '.join(SAMPLE[::40][:6])))
    print('\n== findings (%d)' % len(find))
    for f in find:
        print(f)
    print('\n== totals: staged / plan per group, kind and era (era of the main technology)')
    groups = sorted(set(k[:2] for k in list(stag) + list(pl)))
    eras = [e for e in ERA_ORDER if any(k[2] == e for k in list(stag) + list(pl))] + \
        sorted(set(k[2] for k in list(stag) + list(pl)) - set(ERA_ORDER))
    print('%-16s' % 'group kind' + ''.join('%13s' % e[:11] for e in eras) + '%13s' % 'ALL')
    for g in groups:
        row = '%-16s' % ('%s %s' % g)
        for e in eras:
            a, p_ = stag.get(g + (e,), 0), pl.get(g + (e,), 0)
            row += '%13s' % ('%d/%d' % (a, p_) if a or p_ else '.')
        row += '%13s' % ('%d/%d' % (sum(v for k, v in stag.items() if k[:2] == g),
                                     sum(v for k, v in pl.items() if k[:2] == g)))
        print(row)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
