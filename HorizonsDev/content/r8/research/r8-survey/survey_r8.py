# -*- coding: utf-8 -*-
"""Round-8 survey of the LIVE game (core + every loaded module, Horizons pack through round 7).

    python survey_r8.py            writes, into HZ\\content\\r8\\ :
        names_existing_r8.tsv      every display name (build_names_r7 rules + event triggers + tech / class / dead)
        tech_tree_r8.tsv           the tech tree as loaded now
        tech_columns_r8.tsv        per live grid column: era, techs, free rows, cost level, coupling to the next column
        content_by_era_r8.tsv      live content per era and kind, split core / other modules / Horizons pack
        cost_levels_r8.tsv         per live column: median iCost of buildings (REG / NW / WW) and units, house rule
    and into this folder: survey_r8_facts.json (numbers quoted in SURVEY_R8.md), pack_batches_r8.tsv (per batch
    counts + example names), costcol_check_r8.txt.

Read-only for the game.  Loader: tools\\build_names_r7.py's scan() (core files, then module folders in load order,
WoC merge semantics, bForceOverwrite, ReplacementID skipped), with EventTriggerInfo added as kind "eventtrigger".
"""
import collections
import csv
import io
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.dirname(os.path.dirname(HERE))
HZ = os.path.dirname(os.path.dirname(R8))
R7 = os.path.join(HZ, 'content', 'r7')
sys.path.insert(0, os.path.join(HZ, 'tools'))
import build_names_r7 as BN  # noqa: E402
M = BN.M

BN.KIND_OF['EventTriggerInfo'] = 'eventtrigger'
MOD = M.MOD
ROWS = list(range(1, 20, 2))       # the ten rows of the tech screen (ENGINE_FACTS_R7_TECH (e) 8)


def T(r, tag):
    return M.txt(r.tags.get(tag))


def L(r, tag):
    el = r.tags.get(tag)
    if el is None:
        return []
    out = []
    for c in el.iter():
        if c is el:
            continue
        n = M.ln(c)
        if n is None:
            continue
        v = M.txt(c)
        if v and v != 'NONE' and len(list(M.kids(c))) == 0:
            out.append(v)
    return out


def num(v, d=None):
    try:
        return int(v)
    except (TypeError, ValueError):
        return d


def med(xs):
    return int(round(statistics.median(xs))) if xs else ''


def house_rule():
    rule = {}
    with io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8') as f:
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) >= 6 and p[0].isdigit():
                rule[int(p[0])] = (int(p[2]), int(p[3]), int(p[5]))
    return rule


def read_tsv(path):
    with io.open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def write_tsv(path, fields, rows):
    with io.open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(fields) + '\n')
        for r in rows:
            f.write('\t'.join(str(r.get(k, '')).replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
                              for k in fields) + '\n')


def main():
    text, _src, _c, _tf, _n = M.load_gametext()
    leaves, disabled = M.module_leaf_dirs('listed')
    recs = collections.OrderedDict()
    BN.scan(BN.core_files(), lambda p: 'core', recs, True)
    for d in leaves:
        BN.scan(BN.module_files(d), lambda p: 'module:' + BN.top_module(p), recs, True)
    for d in disabled:
        if os.path.isdir(d):
            BN.scan(BN.module_files(d), lambda p: 'NOT LOADED: ' + BN.not_loaded_label(p), recs, False)

    def english(key):
        v = text.get(key) if key else None
        return (M.clean_name(v) or '') if v else ''

    # ---------------- eras
    eras = [t for (k, t), r in recs.items() if k == 'era' and r.loaded]
    era_name = dict((t, english(T(recs[('era', t)], 'Description')) or t) for t in eras)
    era_idx = dict((t, i) for i, t in enumerate(eras))

    # ---------------- techs
    plan = dict((r['type'], r) for r in read_tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')))
    techs = collections.OrderedDict()
    for (k, t), r in recs.items():
        if k != 'tech' or not r.loaded:
            continue
        techs[t] = dict(type=t, name=english(T(r, 'Description')), era=T(r, 'Era'), x=num(T(r, 'iGridX'), 0),
                        y=num(T(r, 'iGridY'), 0), cost=num(T(r, 'iCost'), 0),
                        disabled=(T(r, 'bDisable') == '1' or t == 'TECH_DUMMY'),
                        ors=L(r, 'OrPreReqs'), ands=L(r, 'AndPreReqs'), source=r.origin,
                        batch=r.batch if r.origin == 'module:Horizons' else '',
                        thread=plan.get(t, {}).get('thread', ''))
    live_tech = dict((t, not v['disabled']) for t, v in techs.items())

    def tech_state(t):
        if not t:
            return ''
        if t not in techs:
            return 'gated:unknown-tech(%s)' % t
        if t == 'TECH_DUMMY':
            return 'gated:TECH_DUMMY'
        if techs[t]['disabled']:
            return 'gated:tech-disabled(%s)' % t
        return ''

    def era_of_tech(t):
        return techs[t]['era'] if t in techs else ''

    # ---------------- per-item tech, era, dead
    def gate(kind, r):
        """-> (tech string, era Type, state)"""
        if kind == 'tech':
            v = techs.get(r.type)
            return '', v['era'] if v else '', ('disabled' if v and v['disabled'] else '')
        if kind == 'eventtrigger':
            ors, ands = L(r, 'OrPreReqs'), L(r, 'AndPreReqs')
            st = ''
            for t in ands:
                if tech_state(t):
                    st = tech_state(t)
            if ors and all(tech_state(t) for t in ors):
                st = tech_state(ors[0])
            ei = -1
            if ands:
                ei = max(era_idx.get(era_of_tech(t), -1) for t in ands)
            if ors:
                live_ors = [t for t in ors if not tech_state(t)] or ors
                ei = max(ei, min(era_idx.get(era_of_tech(t), 99) for t in live_ors))
            era = eras[ei] if 0 <= ei < len(eras) else ''
            if not st and (T(r, 'iWeight') == '0' or T(r, 'iPercentGamesActive') == '0'):
                st = 'inactive:iWeight0' if T(r, 'iWeight') == '0' else 'inactive:iPercentGamesActive0'
            tech = ' '.join(['or:' + t for t in ors] + ['and:' + t for t in ands])
            return tech, era, st
        tags = ('TechReveal', 'TechCityTrade') if kind == 'bonus' else BN.TECH_TAGS
        tech = ''
        for tg in tags:
            v = T(r, tg)
            if v and v != 'NONE':
                tech = v
                break
        st = tech_state(tech)
        if not st and kind in ('building', 'unit'):
            for t in L(r, 'TechTypes'):
                if tech_state(t):
                    st = 'gated:and-tech-disabled(%s)' % t
                    break
        return tech, era_of_tech(tech), st

    def bclass(r):
        if T(r, 'iMaxGlobalInstances') == '1':
            return 'WW'
        if T(r, 'iMaxPlayerInstances') == '1':
            return 'NW'
        return 'REG'

    # ---------------- names file
    cat = os.path.join(HZ, 'catalog', 'data.json')
    titles = {}
    if os.path.exists(cat):
        data = json.load(io.open(cat, encoding='utf-8'))

        def plain(s):
            return re.sub(r'<[^>]+>', '', s or '').strip()
        for e in data.get('events', []):
            titles[e['id']] = plain(e['title'])
        ep = data.get('epics') or {}
        for r_ in ep.get('races', []):
            titles[r_['id']] = plain(r_['title'])
        for s_ in ep.get('sagas', []):
            for ch in s_.get('chapters', []):
                titles[ch['id']] = plain(ch['title'])

    def source_of(r):
        s = r.origin
        if r.merges:
            s += ' (+merge %s)' % ','.join(sorted(set(r.merges)))
        return s

    # an event takes the era / state of the (first) trigger that lists it
    ev_trig = {}
    for (kind, t), r in recs.items():
        if kind == 'eventtrigger' and r.loaded:
            g = gate(kind, r)
            for e in L(r, 'Events'):
                ev_trig.setdefault(e, (t, g))
    rows = []
    items = []      # (kind, Type, r, tech, era, state)
    for (kind, t), r in recs.items():
        if r.loaded and kind == 'event':
            if t in ev_trig:
                tg, (tech, era, state) = ev_trig[t]
                tech = 'trigger:' + tg
            else:
                tech, era, state = '', '', ''
        elif r.loaded:
            tech, era, state = gate(kind, r)
        else:
            tech, era, state = '', '', ''
        items.append((kind, t, r, tech, era, state))
        batch = r.batch if r.origin == 'module:Horizons' else ''
        cls = bclass(r) if kind == 'building' else ''
        names = [(kind, 'Description')]
        if kind == 'civilization':
            names += [('civilization-shortdescription', 'ShortDescription'), ('civilization-adjective', 'Adjective')]
        for k2, tag in names:
            if kind == 'eventtrigger':
                nm = titles.get(t, '')
                if not nm:
                    nm = english(L(r, 'TriggerTexts')[0]) if L(r, 'TriggerTexts') else ''
                    nm = (nm[:70] + '...') if len(nm) > 70 else nm
                if not nm:
                    nm = t
            else:
                nm = english(T(r, tag))
            if not nm:
                continue
            if kind == 'event' and len(nm) > BN.EVENT_MAX:
                continue
            dead = 'dead' if (not r.loaded or state.startswith('gated') or state == 'disabled') else ''
            if not r.loaded:
                dead = 'not-loaded'
            rows.append({'kind': k2, 'type': t, 'name': nm, 'source': source_of(r), 'hz_batch': batch,
                         'tech_era': era_name.get(era, '') if r.loaded else '', 'state': state,
                         'tech': tech, 'bclass': cls, 'dead': dead})
    # great-people names and saga titles (as build_names_r7)
    seen_gp = set()

    def gp_scan(files, origin_of):
        for path in files:
            if 'unitinfos' not in os.path.basename(path).lower():
                continue
            root = M.parse_xml(path)
            for el in root.iter():
                if M.ln(el) != 'UniqueName':
                    continue
                key = M.txt(el)
                if not key or key in seen_gp:
                    continue
                seen_gp.add(key)
                nm = english(key)
                if not nm:
                    continue
                o = origin_of(path)
                rows.append({'kind': 'greatperson-name', 'type': key, 'name': nm, 'source': o,
                             'hz_batch': BN.hz_batch_of(path) if o == 'module:Horizons' else '', 'tech_era': '',
                             'state': '', 'tech': '', 'bclass': '', 'dead': ''})
    gp_scan(BN.core_files(), lambda p: 'core')
    for d in leaves:
        gp_scan(BN.module_files(d), lambda p: 'module:' + BN.top_module(p))
    if os.path.exists(cat):
        for s_ in (data.get('epics') or {}).get('sagas', []):
            rows.append({'kind': 'saga-title', 'type': s_['id'], 'name': re.sub(r'<[^>]+>', '', s_['name']).strip(),
                         'source': 'module:Horizons', 'hz_batch': s_.get('batch', ''), 'tech_era': '', 'state': '',
                         'tech': '', 'bclass': '', 'dead': ''})
    rows.sort(key=lambda r: (r['kind'], r['name'].lower(), r['type']))
    write_tsv(os.path.join(R8, 'names_existing_r8.tsv'),
              ['kind', 'type', 'name', 'source', 'hz_batch', 'tech_era', 'state', 'tech', 'bclass', 'dead'], rows)

    # ---------------- tech tree
    tt = []
    for t, v in techs.items():
        tt.append({'type': t, 'name': v['name'], 'era': era_name.get(v['era'], v['era']), 'iGridX': v['x'],
                   'iGridY': v['y'], 'iCost': v['cost'], 'and_prereqs': ' '.join(v['ands']),
                   'or_prereqs': ' '.join(v['ors']), 'enabled': 'no' if v['disabled'] else 'yes',
                   'source': v['source'] + ((' ' + v['batch']) if v['batch'] else ''), 'r7_thread': v['thread']})
    tt.sort(key=lambda r: (r['enabled'] != 'yes', r['iGridX'], r['iGridY']))
    write_tsv(os.path.join(R8, 'tech_tree_r8.tsv'),
              ['type', 'name', 'era', 'iGridX', 'iGridY', 'iCost', 'and_prereqs', 'or_prereqs', 'enabled', 'source',
               'r7_thread'], tt)

    # ---------------- cost columns (frozen, round 7)
    cc = dict((r['type'], r) for r in read_tsv(os.path.join(R7, 'cost_columns.tsv')))
    graph = dict((r['type'], r) for r in read_tsv(os.path.join(R7, 'tech_graph.tsv')))
    ins = [int(r['after_old_col']) for r in read_tsv(os.path.join(R7, 'weave', 'columns.tsv'))]
    ins_x = [int(r['x_new']) for r in read_tsv(os.path.join(R7, 'weave', 'columns.tsv'))]
    chk = []
    n_ok = n_bad = n_missing = 0
    for t, v in techs.items():
        if v['disabled']:
            continue
        if t not in cc:
            n_missing += 1
            chk.append('NO ROW  %s (x %d)' % (t, v['x']))
            continue
        c = int(cc[t]['cost_col'])
        if t in graph:
            exp = int(graph[t]['x']) + sum(1 for a in ins if a < int(graph[t]['x']))
            if exp == v['x'] and c == int(graph[t]['x']):
                n_ok += 1
            else:
                n_bad += 1
                chk.append('MOVED   %s old x %s cost_col %d, live x %d (expected %d)' % (t, graph[t]['x'], c, v['x'], exp))
        else:
            # new tech: in an inserted column its cost_col is the column it was inserted after; else its old column
            if v['x'] in ins_x:
                exp_c = ins[ins_x.index(v['x'])]
            else:
                exp_c = v['x'] - sum(1 for xx in ins_x if xx < v['x'])
            if exp_c == c:
                n_ok += 1
            else:
                n_bad += 1
                chk.append('NEWTECH %s live x %d cost_col %d (expected %d)' % (t, v['x'], c, exp_c))
    rule = house_rule()

    # ---------------- columns
    en = [v for v in techs.values() if not v['disabled']]
    maxx = max(v['x'] for v in en)
    bycol = collections.defaultdict(list)
    for v in en:
        bycol[v['x']].append(v)
    xof = dict((v['type'], v['x']) for v in en)
    links_adj = collections.Counter()
    links_cross = collections.Counter()
    long_or = collections.Counter()    # OR arrows already 3+ columns long that cross the edge x|x+1
    for v in en:
        for p in v['ors'] + v['ands']:
            if p in xof:
                a, b = xof[p], v['x']
                if b == a + 1:
                    links_adj[a] += 1
                for bd in range(a, b):
                    links_cross[bd] += 1
                    if p in v['ors'] and b - a >= 3:
                        long_or[bd] += 1
    items_live = [i for i in items if i[2].loaded and not i[5].startswith('gated') and i[5] != 'disabled']

    # buildings / units per column
    bcol = collections.defaultdict(lambda: collections.defaultdict(list))
    for kind, t, r, tech, era, st in items_live:
        if kind not in ('building', 'unit') or tech not in xof:
            continue
        c = num(T(r, 'iCost'), 0)
        if c <= 0:
            continue
        key = bclass(r) if kind == 'building' else 'UNIT'
        bcol[xof[tech]][key].append(c)
        bcol[xof[tech]][key + '_src_' + ('pack' if r.origin == 'module:Horizons' else 'mod')].append(c)
    colrows = []
    costrows = []
    for x in range(1, maxx + 1):
        vs = bycol.get(x, [])
        eracount = collections.Counter(v['era'] for v in vs)
        era = era_name.get(eracount.most_common(1)[0][0], '') if vs else ''
        used = sorted(v['y'] for v in vs)
        free = [y for y in ROWS if y not in used]
        ccs = sorted(set(int(cc[v['type']]['cost_col']) for v in vs if v['type'] in cc))
        colrows.append({'iGridX': x, 'era': era, 'n_enabled': len(vs), 'free_rows': len(free),
                        'free_row_list': ' '.join(map(str, free)), 'inserted_r7': 'yes' if x in ins_x else '',
                        'n_hz_techs': sum(1 for v in vs if v['type'].startswith('TECH_HZ_')),
                        'median_tech_cost': med([v['cost'] for v in vs]),
                        'cost_col': '-'.join(map(str, [ccs[0], ccs[-1]])) if len(ccs) > 1 else (ccs[0] if ccs else ''),
                        'links_to_next': links_adj.get(x, 0), 'arrows_crossing_right_edge': links_cross.get(x, 0),
                        'or_arrows_3plus_crossing': long_or.get(x, 0)})
        b = bcol.get(x, {})
        c0 = ccs[0] if ccs else None
        costrows.append({'iGridX': x, 'era': era, 'cost_col': colrows[-1]['cost_col'],
                         'rule_REG': rule[c0][0] if c0 in rule else '', 'rule_NW': rule[c0][1] if c0 in rule else '',
                         'rule_WW': rule[c0][2] if c0 in rule else '',
                         'n_REG': len(b.get('REG', [])), 'median_REG': med(b.get('REG', [])),
                         'n_NW': len(b.get('NW', [])), 'median_NW': med(b.get('NW', [])),
                         'n_WW': len(b.get('WW', [])), 'median_WW': med(b.get('WW', [])),
                         'n_units': len(b.get('UNIT', [])), 'median_unit': med(b.get('UNIT', [])),
                         'min_unit': min(b.get('UNIT', [0])) if b.get('UNIT') else '',
                         'max_unit': max(b.get('UNIT', [0])) if b.get('UNIT') else '',
                         'median_REG_pack': med(b.get('REG_src_pack', [])),
                         'median_WW_pack': med(b.get('WW_src_pack', []))})
    write_tsv(os.path.join(R8, 'tech_columns_r8.tsv'),
              ['iGridX', 'era', 'n_enabled', 'free_rows', 'free_row_list', 'inserted_r7', 'n_hz_techs',
               'median_tech_cost', 'cost_col', 'links_to_next', 'arrows_crossing_right_edge',
               'or_arrows_3plus_crossing'], colrows)
    write_tsv(os.path.join(R8, 'cost_levels_r8.tsv'),
              ['iGridX', 'era', 'cost_col', 'rule_REG', 'rule_NW', 'rule_WW', 'n_REG', 'median_REG', 'n_NW',
               'median_NW', 'n_WW', 'median_WW', 'n_units', 'median_unit', 'min_unit', 'max_unit', 'median_REG_pack',
               'median_WW_pack'], costrows)

    # how well live building costs follow the rule by frozen cost_col vs by live iGridX
    fit = collections.Counter()
    for kind, t, r, tech, era, st in items_live:
        if kind != 'building' or tech not in xof or tech not in cc:
            continue
        c = num(T(r, 'iCost'), 0)
        if c <= 0:
            continue
        k = {'REG': 0, 'NW': 1, 'WW': 2}[bclass(r)]
        side = 'pack' if r.origin == 'module:Horizons' else 'mod'
        ccol = int(cc[tech]['cost_col'])
        fit[side + '_n'] += 1
        if ccol in rule and rule[ccol][k] == c:
            fit[side + '_eq_costcol'] += 1
        if xof[tech] in rule and rule[xof[tech]][k] == c:
            fit[side + '_eq_liveX'] += 1
        if ccol in rule and abs(c - rule[ccol][k]) <= 0.15 * rule[ccol][k]:
            fit[side + '_within15_costcol'] += 1
    with io.open(os.path.join(HERE, 'costcol_check_r8.txt'), 'w', encoding='utf-8') as f:
        f.write('enabled techs: rows ok %d, moved/wrong %d, missing %d\n' % (n_ok, n_bad, n_missing))
        f.write('building cost fit: %s\n' % json.dumps(fit, sort_keys=True))
        for line in chk:
            f.write(line + '\n')

    # ---------------- content by era
    def side(r):
        if r.origin == 'core':
            return 'core'
        if r.origin == 'module:Horizons':
            return 'pack'
        return 'modules'
    KINDS = [('tech', 'tech'), ('building', 'building_REG'), ('building', 'building_NW'), ('building', 'building_WW'),
             ('unit', 'unit'), ('civic', 'civic'), ('project', 'project'), ('eventtrigger', 'eventtrigger'),
             ('event', 'event'), ('bonus', 'bonus')]
    cnt = collections.Counter()
    cnt_buildable = collections.Counter()
    dead_cnt = collections.Counter()
    for kind, t, r, tech, era, st in items:
        if not r.loaded:
            continue
        if kind == 'building':
            k2 = 'building_' + bclass(r)
        elif kind in ('tech', 'unit', 'civic', 'project', 'eventtrigger', 'event', 'bonus'):
            k2 = kind
        else:
            continue
        if kind == 'tech' and t == 'TECH_DUMMY':
            st = 'disabled'
        if st.startswith('gated') or st == 'disabled':
            dead_cnt[(k2, side(r))] += 1
            continue
        if kind == 'eventtrigger' and st.startswith('inactive'):
            k2 = 'eventtrigger_inactive'
        e = era_name.get(era, '') if era else '(no tech)'
        cnt[(e, k2, side(r))] += 1
        if kind in ('building', 'unit') and num(T(r, 'iCost'), 0) > 0:
            cnt_buildable[(e, k2, side(r))] += 1
    era_order = [era_name[e] for e in eras] + ['(no tech)']
    kinds2 = [k for _, k in KINDS] + ['eventtrigger_inactive']
    cbe = []
    for e in era_order:
        for k in kinds2:
            row = {'era': e, 'kind': k}
            for s in ('core', 'modules', 'pack'):
                row[s] = cnt[(e, k, s)]
            row['total'] = row['core'] + row['modules'] + row['pack']
            if k.startswith('building') or k == 'unit':
                for s in ('core', 'modules', 'pack'):
                    row['buildable_' + s] = cnt_buildable[(e, k, s)]
            if row['total']:
                cbe.append(row)
    write_tsv(os.path.join(R8, 'content_by_era_r8.tsv'),
              ['era', 'kind', 'core', 'modules', 'pack', 'total', 'buildable_core', 'buildable_modules',
               'buildable_pack'], cbe)

    # ---------------- pack counts and batches
    pack = collections.Counter()
    pack_live = collections.Counter()
    pb = collections.defaultdict(lambda: collections.Counter())
    pbx = collections.defaultdict(list)
    for kind, t, r, tech, era, st in items:
        if not r.loaded or r.origin != 'module:Horizons':
            continue
        k2 = 'building_' + bclass(r) if kind == 'building' else kind
        pack[k2] += 1
        if not (st.startswith('gated') or st == 'disabled'):
            pack_live[k2] += 1
        pb[r.batch][k2] += 1
        if kind in ('building', 'unit', 'tech', 'civic', 'project', 'bonus', 'feature', 'leader', 'civilization',
                    'improvement', 'promotion', 'specialist'):
            nm = english(T(r, 'Description'))
            if nm:
                pbx[r.batch].append(nm)
        elif kind == 'eventtrigger' and titles.get(t):
            pbx[r.batch].append(titles[t])
    merges = collections.Counter()
    for (kind, t), r in recs.items():
        if r.loaded and r.origin != 'module:Horizons':
            for m_ in r.merges:
                if re.match(r'^[A-Z]{2}$', m_ or ''):
                    merges[(kind, m_)] += 1
    batrows = []
    for b in sorted(pb):
        ex = pbx[b]
        step = max(1, len(ex) // 16)
        batrows.append({'batch': b, 'counts': ', '.join('%s %d' % kv for kv in sorted(pb[b].items())),
                        'examples': '; '.join(ex[::step][:16])})
    write_tsv(os.path.join(HERE, 'pack_batches_r8.tsv'), ['batch', 'counts', 'examples'], batrows)

    # text keys and art files of the pack
    gt = os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')
    n_keys = 0
    for f in os.listdir(gt):
        if f.lower().endswith('.xml'):
            root = M.parse_xml(os.path.join(gt, f))
            n_keys += sum(1 for e in M.descend(root, 'TEXT'))
    art = {}
    for base in [r'art\Event_Images\Horizons', r'art\Interface\Buttons\Horizons', r'art\Interface\TeamColor\Horizons',
                 r'art\LeaderHeads\Horizons', r'art\movies\Horizons', r'art\Terrain\Horizons']:
        p = os.path.join(MOD, 'Assets', base)
        ext = collections.Counter()
        for b_, ds, fs in os.walk(p):
            for f in fs:
                ext[os.path.splitext(f)[1].lower()] += 1
        art[base] = dict(ext)
    modfiles = collections.Counter(os.path.splitext(f)[1].lower()
                                   for f in os.listdir(os.path.join(MOD, 'Assets', 'Modules', 'Horizons')))

    facts = {'pack_all': pack, 'pack_live': pack_live, 'pack_merges_into_others': dict(('%s/%s' % k, v) for k, v in merges.items()),
             'text_keys': n_keys, 'art': art, 'module_files': dict(modfiles),
             'dead': dict(('%s/%s' % k, v) for k, v in dead_cnt.items()),
             'tech_enabled': len(en), 'tech_all': len(techs), 'max_live_x': maxx,
             'costcol': {'ok': n_ok, 'bad': n_bad, 'missing': n_missing}, 'cost_fit': fit,
             'eras': [(e, era_name[e]) for e in eras],
             'names_rows': len(rows), 'names_kinds': collections.Counter(r['kind'] for r in rows)}
    with io.open(os.path.join(HERE, 'survey_r8_facts.json'), 'w', encoding='utf-8') as f:
        json.dump(facts, f, indent=1, sort_keys=True, default=dict)
    print('names rows %d; techs %d enabled of %d; max x %d; costcol ok %d bad %d missing %d'
          % (len(rows), len(en), len(techs), maxx, n_ok, n_bad, n_missing))
    print('pack: %s' % dict(pack))


if __name__ == '__main__':
    main()
