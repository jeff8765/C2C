# -*- coding: utf-8 -*-
"""Round 17 value tool (r17-tools, 2026-12-19): every staged building of a folder scored by the balance audit's model AS
IF IT WERE INSTALLED (DECISIONS_R17 4.4 worth, 4.5 production).

    python -B value_r17.py <content\\r17\\staging\\<B>> [more folders]      one line per building + summary; exit 1 if flagged
    python -B value_r17.py --tsv <out.tsv> <folder> ...                     the same rows as a table (path inside content\\r17)
    python -B value_r17.py --proof-zl | --proof ZP                          score HZ\\staging\\ZL (ZP ...) and compare with the audit

The model is IMPORTED, not copied: content\\audit\\balance\\_work\\audit_values.py (+ load.py, refs.py, tools\\
wonder_rebalance.py), run from the audit's caches (_work\\cache\\game.pickle = the game as installed 2026-12-13 after the
building raise; refs.json, cost_cols.json, batch_round.json) READ ONLY - nothing is written outside content\\r17 (if a
cache is missing the tool stops instead of rebuilding it). One run: about 15 s.

Per building: class, era, live column, iCost, value per turn (yield equivalents at the era of its technology), value
per 1,000 iCost, the core peers' p25 / median / p75 / p95 (core buildings of the same class and era, the audit's
baseline: not XR-rewritten, no culture-unit building, on the house cost rule, clones once, eras pooled under 8 peers),
the percentile, production yes / no, and the flags:
  FOR-SHOW        per 1,000 below the peers' p25, or value <= 5 % of one worked tile (audit; with an unmodelled reason
                  it reads FOR-SHOW(UNMODELLED): the model cannot see its worth - it does not COUNT either)
  NET-NEGATIVE    value below 0
  OVERPOWERED     per 1,000 above the peers' p95
  DOMINATED       a live building or another staged round-17 building of the same class is at least as good in every
                  benefit, at the same or an earlier column, no dearer, with no requirement this one lacks (audit test)
  NEAR-DUPLICATE  a live building (core or pack) or another staged round-17 building of the same class, era and
                  requirements has the same value parts, each part and the cost within 10 %
  SHORT-LIVED     fewer than 12 columns until ObsoleteTech / the earliest replacement (decision 4.7; the audit used 4);
                  OBSOLETE-ON-ARRIVAL as the audit
  BELOW-MEDIAN    per 1,000 below the core median of class and era (decision 4.4)
  ABOVE-P75       ordinary and National Wonders: per 1,000 above the core p75 (decision 4.4)
  ABOVE-1.6       World Wonders: per 1,000 above 1.6 x the core median (decision 4.4)
production = a positive production (hammer) entry in any yield tag (YieldChanges, YieldModifiers, PowerYieldModifiers,
YieldPerPopChanges, Bonus / Terrain / Plot / River / Sea / Specialist yield tags, AreaYieldModifiers ...); share =
ordinary buildings with production / ordinary buildings (decision 4.5: at least a third).
Summary (last line): "VALUE: n buildings, f flagged, production share x".
"""
import collections
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r17  # noqa: E402

AUDIT = os.path.join(hz_r17.HZ, 'content', 'audit', 'balance')
AWORK = os.path.join(AUDIT, '_work')
sys.path.insert(0, AWORK)
sys.path.insert(1, hz_r17.TOOLS)
import load as L          # noqa: E402   (audit: merged game state, cache _work\cache\game.pickle)
import refs as AR         # noqa: E402
import audit_values as AV  # noqa: E402

CLS_SHORT = {'ordinary': 'REG', 'national wonder': 'NW', 'world wonder': 'WW'}
WW_CAP = 1.6
LIFE_MIN = hz_r17.LIFE_MIN


def caches_ok():
    need = [L.CACHE, AR.CACHE, os.path.join(AWORK, 'cache', 'cost_cols.json'), os.path.join(AWORK, 'cache', 'batch_round.json')]
    miss = [p for p in need if not os.path.isfile(p)]
    return miss


def ln(tag):
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else None


def staged_entries(folder):
    """[(Type, tags in the audit's plain form, file)] of every BuildingInfo of the folder's module files (no _ folders,
    no zDepend_ merge files)"""
    out = []
    for base, ds, fs in os.walk(folder):
        ds[:] = sorted(d for d in ds if not d.startswith('_'))
        for f in sorted(fs):
            fl = f.lower()
            if not fl.endswith('_civ4buildinginfos.xml') or fl.startswith('zdepend_'):
                continue
            p = os.path.join(base, f)
            try:
                root = ET.parse(p).getroot()
            except (ET.ParseError, OSError) as e:
                print('PARSE ERROR %s: %s' % (p, e))
                continue
            for el in root.iter():
                if ln(el.tag) != 'BuildingInfo':
                    continue
                d = L.entry(el)
                t = d.get('Type')
                if isinstance(t, str) and t:
                    out.append((t, d, p))
    return out


def production(tg):
    """True when any yield tag gives a positive production (index 1) entry"""
    for tag, v in tg.items():
        if 'Yield' not in tag or not isinstance(v, list) or not v:
            continue
        if all(isinstance(x, str) for _t, x in v):                 # plain yield array
            if len(v) > 1 and AV.ival(v[1][1]) > 0:
                return True
            continue
        for _t, ent in v:
            if isinstance(ent, str):
                continue
            ys = [AV.ival(x) for t2, x in AV.leaves(ent) if t2 == 'iYield']
            if len(ys) > 1 and ys[1] > 0:
                return True
    return False


# --------------------------------------------------------------------------------------------- the live model
_LIVE = {}


def live():
    """(g, rows, base) of the installed game, flagged by the audit (about 11 s)"""
    if not _LIVE:
        g, rows = AV.run(False)
        base = AV.flag(rows)
        _LIVE.update(g=g, rows=rows, base=base)
    return _LIVE['g'], _LIVE['rows'], _LIVE['base']


def score(g, t, tg, src):
    """one staged building as a row in the audit's form"""
    techs = AV.tech_reqs(tg)
    best = None
    for x in techs:
        tt = g.techs.get(x)
        if tt and (best is None or tt['x'] > g.techs[best]['x']):
            best = x
    e = g.techs[best]['era'] if best else -1
    x = g.techs[best]['x'] if best else -1
    cls, why = AV.classify(g, t, tg)
    if e < 0 and cls != 'marker-trophy-unbuildable':
        cls, why = 'marker-trophy-unbuildable', ['no technology']
    e = max(e, 0)
    parts = AV.value_parts(tg, e, cls)
    v = sum(parts.values())
    icost = AV.ival(tg.get('iCost'), -1)
    unmod = [u for u in AV.UNMODELLED_TAGS if tg.get(u) not in (None, '', '0', 'NONE', [])]
    if '_CULTURE_' in t:
        unmod.append('culture-unit building')
    if cls == 'marker-trophy-unbuildable':
        unmod.append('marker: ' + '/'.join(why))
    ends = []
    ob = tg.get('ObsoleteTech')
    if ob and ob in g.techs and g.techs[ob]['disabled']:
        ob = None
    if ob and ob in g.techs:
        ends.append(g.techs[ob]['x'])
    for _, rb in tg.get('ReplacementBuildings', []) if isinstance(tg.get('ReplacementBuildings'), list) else []:
        r = g.b.get(rb)
        if r:
            xs = [g.techs[y]['x'] for y in AV.tech_reqs(r['tags']) if y in g.techs]
            if xs:
                ends.append(max(xs))
    life = (min(ends) - x) if ends and x >= 0 else None
    doa = ''
    if ob and ob in g.techs and best:
        if ob == best or ob in g.ancestors(best):
            doa = 'certain'
        elif g.techs[ob]['x'] <= x:
            doa = 'likely'
    return dict(type=t, name=t, origin='Horizons-r17', src=src, mods='', cls=cls, e=e, tech=best or '', x=x, icost=icost,
                house=None, upkeep=0, v=v, parts=parts, per1000=(1000.0 * v / icost) if icost > 0 else None,
                gates=AV.gates(tg), life=life, unmod=unmod, enables=0, doa=doa, xr=False, tg=tg, flags=[],
                prod=production(tg))


def judge(row, base, others):
    """flags of a staged row; others = live rows + other staged rows (same Type excluded by the caller)"""
    r = row
    f = r['flags']
    if r['cls'] not in ('ordinary', 'national wonder', 'world wonder') or r['per1000'] is None:
        f.append('NOT-BUILDABLE(%s)' % ', '.join(r['unmod']) if r['unmod'] else 'NOT-BUILDABLE')
        return
    vals, span = AV.peer_list(base, r['cls'], r['e'])
    r['peer_span'] = span
    r['pct'] = AV.pctl(vals, r['per1000'])
    r['p25'], r['p50'], r['p75'], r['p95'] = (AV.q(vals, x) for x in (0.25, 0.5, 0.75, 0.95))
    r['n_peers'] = len(vals)
    weak = r['per1000'] < r['p25'] or r['v'] <= 0.05 * AV.U[r['e']]
    if r['v'] < 0:
        f.append('NET-NEGATIVE')
    if weak:
        f.append('FOR-SHOW(UNMODELLED)' if r['unmod'] else 'FOR-SHOW')
    if r['per1000'] > r['p95']:
        f.append('OVERPOWERED')
    if r.get('doa'):
        f.append('OBSOLETE-ON-ARRIVAL')
    elif r['life'] is not None and r['life'] < LIFE_MIN:
        f.append('SHORT-LIVED(%d)' % r['life'])
    if r['per1000'] < r['p50']:
        f.append('BELOW-MEDIAN')
    if r['cls'] == 'world wonder':
        if r['per1000'] > WW_CAP * r['p50']:
            f.append('ABOVE-1.6')
    elif r['per1000'] > r['p75']:
        f.append('ABOVE-P75')
    # DOMINATED (the audit's test, against live + other staged)
    r['pos'] = AV.fine_benefits(r['tg'], AV.BAD_PROPS_SEEN)
    if r['pos'] and r['icost'] > 0:
        top = max(r['pos'], key=lambda k: r['pos'][k])
        req = set(x for _, x in r['tg'].get('PrereqInCityBuildings', []) or []) | \
            set(x for _, x in r['tg'].get('PrereqOrBuildings', []) or [])
        mine_rep = set(x for _, x in r['tg'].get('ReplacementBuildings', []) or [])
        gs = AV.gate_items(r['tg'])
        space = 'space' in r['gates']
        for o in others:
            if o['cls'] != r['cls'] or o['icost'] <= 0 or '_CULTURE_' in o['type'] or top not in (o.get('pos') or {}):
                continue
            if o['x'] > r['x'] or o['icost'] > r['icost'] or o['x'] < 0 or o['xr']:
                continue
            if ('space' in o['gates']) != space or not (AV.gate_items(o['tg']) <= gs):
                continue
            if o['type'] in mine_rep or o['type'] in req or \
                    r['type'] in set(x for _, x in o['tg'].get('PrereqInCityBuildings', []) or []):
                continue
            if all(o['pos'].get(k, 0.0) >= v - 1e-9 for k, v in r['pos'].items()) and o['v'] >= r['v'] - 1e-6 and \
                    (o['v'] > r['v'] + 1e-6 or o['icost'] < r['icost'] or o['x'] < r['x']):
                f.append('DOMINATED')
                r['dominated_by'] = o['type']
                break
    # NEAR-DUPLICATE (same class, era, requirements, part keys; parts and cost within 10 %)
    if r['parts']:
        key = (r['cls'], r['e'], tuple(sorted(r['parts'])), frozenset(AV.gate_items(r['tg'])))
        for o in others:
            if o['cls'] != r['cls'] or o['e'] != r['e'] or not o['parts'] or '_CULTURE_' in o['type'] or o['icost'] <= 0:
                continue
            if (o['cls'], o['e'], tuple(sorted(o['parts'])), frozenset(AV.gate_items(o['tg']))) != key:
                continue
            if all(abs(r['parts'][p] - o['parts'][p]) <= 0.10 * max(abs(r['parts'][p]), abs(o['parts'][p]))
                   for p in r['parts']) and abs(r['icost'] - o['icost']) <= 0.10 * max(r['icost'], o['icost']):
                if 'NEAR-DUPLICATE' not in f:
                    f.append('NEAR-DUPLICATE')
                r.setdefault('dups', []).append(o['type'])


def evaluate(folders):
    """(scored rows of the folders, g) - the other round-17 staged batches are scored too, as comparison"""
    g, rows, base = live()
    folders = [os.path.abspath(x) for x in folders]
    mine = []
    for fo in folders:
        for t, tg, p in staged_entries(fo):
            mine.append(score(g, t, tg, os.path.basename(os.path.normpath(fo))))
    mine_types = set(r['type'] for r in mine)
    other_staged = []
    if os.path.isdir(hz_r17.STAGING17):
        for d in sorted(os.listdir(hz_r17.STAGING17)):
            fo = os.path.abspath(os.path.join(hz_r17.STAGING17, d))
            if not re.match(r'^[A-Z]{2}$', d) or fo in folders:
                continue
            for t, tg, p in staged_entries(fo):
                if t not in mine_types:
                    r = score(g, t, tg, d)
                    r['pos'] = AV.fine_benefits(tg, AV.BAD_PROPS_SEEN)
                    other_staged.append(r)
    live_rows = [r for r in rows if r['type'] not in mine_types]
    for r in mine:
        others = live_rows + other_staged + [o for o in mine if o is not r]
        for o in mine:
            if 'pos' not in o:
                o['pos'] = AV.fine_benefits(o['tg'], AV.BAD_PROPS_SEEN)
        judge(r, base, others)
    return mine, g


def fmt(x, d=1):
    return '-' if x is None else '%.*f' % (d, x)


def report(mine, g):
    by_folder = collections.OrderedDict()
    for r in mine:
        by_folder.setdefault(r['src'], []).append(r)
    flagged = 0
    for src, rs in by_folder.items():
        print('== %s: %d building(s)' % (src, len(rs)))
        print('%-46s %-3s %-3s %4s %6s %8s %8s  %-30s %4s %-4s %s' % (
            'Type', 'cls', 'era', 'col', 'iCost', 'v/turn', 'per1000', 'peers p25/med/p75/p95 (WW 1.6x)', 'pct',
            'prod', 'flags'))
        for r in sorted(rs, key=lambda r: (r['x'], r['type'])):
            peers = '%s/%s/%s/%s' % (fmt(r.get('p25')), fmt(r.get('p50')), fmt(r.get('p75')), fmt(r.get('p95')))
            if r['cls'] == 'world wonder' and r.get('p50') is not None:
                peers += ' (%s)' % fmt(WW_CAP * r['p50'])
            extra = []
            if r.get('dominated_by'):
                extra.append('dominated by ' + r['dominated_by'])
            if r.get('dups'):
                extra.append('near-dup of ' + ','.join(r['dups'][:3]))
            if r['unmod']:
                extra.append('unmodelled: ' + '; '.join(r['unmod'])[:80])
            print('%-46s %-3s %-3s %4d %6d %8.2f %8s  %-30s %4s %-4s %s%s' % (
                r['type'], CLS_SHORT.get(r['cls'], r['cls'][:3]), AV.ERA_SHORT[r['e']], r['x'], r['icost'], r['v'],
                fmt(r['per1000'], 2), peers, fmt(r.get('pct'), 0), 'yes' if r['prod'] else 'no',
                ','.join(r['flags']) or 'ok', ('   [' + ' | '.join(extra) + ']') if extra else ''))
            if r['flags']:
                flagged += 1
        reg = [r for r in rs if r['cls'] == 'ordinary']
        share = (sum(1 for r in reg if r['prod']) / float(len(reg))) if reg else 0.0
        kinds = collections.Counter(CLS_SHORT.get(r['cls'], 'other') for r in rs)
        wonders = kinds['WW'] + kinds['NW']
        print('   %s: REG %d, NW %d, WW %d (wonders %d of %d%s); production %d of %d ordinary = %.2f%s' % (
            src, kinds['REG'], kinds['NW'], kinds['WW'], wonders, len(rs),
            '' if wonders >= hz_r17.WONDER_SHARE * len(rs) else ' - BELOW A QUARTER (decision 4.3)',
            sum(1 for r in reg if r['prod']), len(reg), share,
            '' if not reg or share >= hz_r17.PRODUCTION_SHARE - 1e-9 else ' - BELOW A THIRD (decision 4.5)'))
    reg = [r for r in mine if r['cls'] == 'ordinary']
    share = (sum(1 for r in reg if r['prod']) / float(len(reg))) if reg else 0.0
    print('VALUE: %d buildings, %d flagged, production share %.2f' % (len(mine), flagged, share))
    return 1 if flagged else 0


def write_tsv(path, mine):
    path = os.path.abspath(path)
    if not os.path.normcase(path).startswith(os.path.normcase(hz_r17.R17) + os.sep):
        print('--tsv: %s is outside content\\r17 - not written' % path)
        return
    head = ['type', 'batch', 'class', 'era', 'tech', 'col', 'icost', 'value_per_turn', 'value_per_1000', 'peer_p25',
            'peer_median', 'peer_p75', 'peer_p95', 'pct', 'production', 'flags', 'related', 'parts']
    lines = ['\t'.join(head)]
    for r in mine:
        rel = []
        if r.get('dominated_by'):
            rel.append('dominated by ' + r['dominated_by'])
        if r.get('dups'):
            rel.append('near-dup of ' + ','.join(r['dups'][:3]))
        lines.append('\t'.join([r['type'], r['src'], CLS_SHORT.get(r['cls'], r['cls']), AV.ERA_SHORT[r['e']], r['tech'],
                                str(r['x']), str(r['icost']), '%.2f' % r['v'], fmt(r['per1000'], 2), fmt(r.get('p25'), 2),
                                fmt(r.get('p50'), 2), fmt(r.get('p75'), 2), fmt(r.get('p95'), 2), fmt(r.get('pct'), 0),
                                'yes' if r['prod'] else 'no', ','.join(r['flags']), '; '.join(rel),
                                '; '.join('%s %.2f' % kv for kv in sorted(r['parts'].items(), key=lambda kv: -abs(kv[1])))]))
    io.open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('wrote %s' % path)


def proof_zl(code='ZL'):
    """score an installed batch (HZ\\staging\\ZL, or another code) through this tool and compare with the audit's
    building_values.tsv"""
    zl = os.path.join(hz_r17.STAGING_OLD, code)
    mine, g = evaluate([zl])
    audit = dict((r['type'], r) for r in hz_r17.read_tsv(os.path.join(AUDIT, 'building_values.tsv')) or [])
    same_v = same_flags = same_pct = 0
    diffs = []
    for r in sorted(mine, key=lambda r: r['type']):
        a = audit.get(r['type'])
        if a is None:
            diffs.append('%s: not in building_values.tsv' % r['type'])
            continue
        av = float(a['value_per_turn'] or 0)
        dv = r['v'] - av
        if abs(dv) <= 0.01:
            same_v += 1
        base_flags = set(x for x in (a['flags'] or '').split(',') if x)
        my_audit_flags = set(x.split('(')[0] for x in r['flags'] if x.split('(')[0] in (
            'FOR-SHOW', 'NET-NEGATIVE', 'OVERPOWERED', 'DOMINATED', 'NEAR-DUPLICATE', 'OBSOLETE-ON-ARRIVAL'))
        base_cmp = set(x for x in base_flags if x in ('FOR-SHOW', 'NET-NEGATIVE', 'OVERPOWERED', 'DOMINATED',
                                                      'NEAR-DUPLICATE', 'OBSOLETE-ON-ARRIVAL'))
        if my_audit_flags == base_cmp:
            same_flags += 1
        if fmt(r.get('pct'), 0) == (a['pct_vs_core_peers'] or '-') and fmt(r['per1000'], 2) == a['value_per_1000h']:
            same_pct += 1
        if abs(dv) > 0.01 or my_audit_flags != base_cmp:
            diffs.append('%-44s v %.2f audit %.2f (diff %+.2f) | per1000 %s audit %s | pct %s audit %s | flags %s audit %s | '
                         'modified_by %s' % (r['type'], r['v'], av, dv, fmt(r['per1000'], 2), a['value_per_1000h'],
                                             fmt(r.get('pct'), 0), a['pct_vs_core_peers'],
                                             ','.join(sorted(my_audit_flags)) or '-', ','.join(sorted(base_cmp)) or '-',
                                             a['modified_by'] or '-'))
    print('%s proof: %d buildings scored; value per turn equal (within 0.01) for %d; value per 1,000 and percentile '
          'equal for %d; audit flags equal for %d' % (code, len(mine), same_v, same_pct, same_flags))
    for d in diffs:
        print('  ' + d)
    return mine


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    miss = caches_ok()
    if miss:
        print('the balance audit\'s caches are missing (%s): this tool never rebuilds them (that would write outside '
              'content\\r17) - ask the coordinator' % ', '.join(miss))
        return 2
    if '--proof-zl' in argv:
        proof_zl()
        return 0
    if '--proof' in argv:
        proof_zl(argv[argv.index('--proof') + 1].upper())
        return 0
    tsv = None
    if '--tsv' in argv:
        i = argv.index('--tsv')
        tsv = argv[i + 1] if i + 1 < len(argv) else None
        argv = argv[:i] + argv[i + 2:]
    folders = [a for a in argv if not a.startswith('--')]
    if not folders:
        print(__doc__)
        return 2
    for fo in folders:
        if not os.path.isdir(fo):
            print('no folder %s' % fo)
            return 2
    mine, g = evaluate(folders)
    rc = report(mine, g)
    if tsv:
        write_tsv(tsv, mine)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
