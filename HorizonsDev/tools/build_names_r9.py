# -*- coding: utf-8 -*-
"""Builds HZ\\content\\r9\\names_existing_r9.tsv: every Type and display name of the game as installed TODAY
(core, every loaded module, the Horizons module with rounds 1-8, plus switched-off module folders as NOT LOADED).

    python build_names_r9.py                 writes HZ\\content\\r9\\names_existing_r9.tsv
    python build_names_r9.py --out FILE      another target
    python build_names_r9.py --compare       also prints per kind: rows in names_existing_r8.tsv / here / added / gone

Same columns and rules as round 8's file (content\\r8\\research\\r8-survey\\survey_r8.py, the names part of main();
copied here because survey_r8.main() writes its other outputs into content\\r8):
    kind  type  name  source  hz_batch  tech_era  state  tech  bclass  dead
Loader: tools\\build_names_r7.py scan() (core files, then module folders in load order, WoC merge semantics,
bForceOverwrite, ReplacementID skipped), EventTriggerInfo added as kind "eventtrigger". Read-only for the game and for
HZ\\tools (imported, nothing written there). HZ_EXCLUDE is cleared: the Horizons module IS part of this survey.
"""
import collections
import io
import json
import os
import re
import sys

os.environ['HZ_EXCLUDE'] = ''           # the installed pack belongs in the names file
HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.basename(HERE).lower() == 'tools':       # HZ\tools (2026-11-16)
    HZ = os.path.dirname(HERE)
    R9 = os.path.join(HZ, 'content', 'r9')
else:
    R9 = os.path.dirname(HERE)
    HZ = os.path.dirname(os.path.dirname(R9))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import build_names_r7 as BN  # noqa: E402
M = BN.M
BN.KIND_OF['EventTriggerInfo'] = 'eventtrigger'
OUT = os.path.join(R9, 'names_existing_r9.tsv')
OLD = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')
FIELDS = ['kind', 'type', 'name', 'source', 'hz_batch', 'tech_era', 'state', 'tech', 'bclass', 'dead']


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
        if M.ln(c) is None:
            continue
        v = M.txt(c)
        if v and v != 'NONE' and len(list(M.kids(c))) == 0:
            out.append(v)
    return out


def write_tsv(path, fields, rows):
    tmp = path + '.tmp'
    with io.open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(fields) + '\n')
        for r in rows:
            f.write('\t'.join(str(r.get(k, '')).replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')
                              for k in fields) + '\n')
    os.replace(tmp, path)


def build():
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

    eras = [t for (k, t), r in recs.items() if k == 'era' and r.loaded]
    era_name = dict((t, english(T(recs[('era', t)], 'Description')) or t) for t in eras)
    era_idx = dict((t, i) for i, t in enumerate(eras))
    techs = {}
    for (k, t), r in recs.items():
        if k == 'tech' and r.loaded:
            techs[t] = dict(era=T(r, 'Era'), disabled=(T(r, 'bDisable') == '1' or t == 'TECH_DUMMY'))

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

    def gate(kind, r):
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

    cat = os.path.join(HZ, 'catalog', 'data.json')
    titles = {}
    data = {}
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

    ev_trig = {}
    for (kind, t), r in recs.items():
        if kind == 'eventtrigger' and r.loaded:
            g = gate(kind, r)
            for e in L(r, 'Events'):
                ev_trig.setdefault(e, (t, g))
    rows = []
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
    for s_ in (data.get('epics') or {}).get('sagas', []):
        rows.append({'kind': 'saga-title', 'type': s_['id'], 'name': re.sub(r'<[^>]+>', '', s_['name']).strip(),
                     'source': 'module:Horizons', 'hz_batch': s_.get('batch', ''), 'tech_era': '', 'state': '',
                     'tech': '', 'bclass': '', 'dead': ''})
    rows.sort(key=lambda r: (r['kind'], r['name'].lower(), r['type']))
    return rows


def read_tsv(path):
    import csv
    with io.open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    out = OUT
    if '--out' in argv:
        out = argv[argv.index('--out') + 1]
    rows = build()
    write_tsv(out, FIELDS, rows)
    hz = [r for r in rows if r['source'].startswith('module:Horizons')]
    import hz_r8
    r8b = set(hz_r8.R8_BATCHES)
    r8 = [r for r in hz if r['hz_batch'] in r8b]
    print('wrote %s: %d rows; Horizons module rows %d, of them round-8 batches %d (%s)'
          % (out, len(rows), len(hz), len(r8), ' '.join(sorted(set(r['hz_batch'] for r in r8)))))
    if '--compare' in argv and os.path.exists(OLD):
        old = read_tsv(OLD)
        ok, nk = collections.defaultdict(set), collections.defaultdict(set)
        for r in old:
            ok[r['kind']].add(r['type'])
        for r in rows:
            nk[r['kind']].add(r['type'])
        print('%-30s %7s %7s %7s %7s' % ('kind', 'r8', 'r9', 'added', 'gone'))
        for k in sorted(set(ok) | set(nk)):
            print('%-30s %7d %7d %7d %7d' % (k, len(ok[k]), len(nk[k]), len(nk[k] - ok[k]), len(ok[k] - nk[k])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
