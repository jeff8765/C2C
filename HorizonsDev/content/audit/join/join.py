# -*- coding: utf-8 -*-
"""Join of the balance audit (balance/building_values.tsv) with the AI audit (ai/ai_tag_coverage.tsv).

For every buildable building of OUR content (Horizons + FutureBuildings; ordinary buildings and national wonders):
  worth  : not FOR-SHOW / NET-NEGATIVE by the balance model (UNMODELLED kept apart)
  ai_sees: the building has positive PRODUCTION in a tag that can score in the AI's dominant production call
           (CvCityAI.cpp line 1649; the 10 'pass1' tags of ai_tag_coverage.tsv) - without it the AI's first
           call scores it 0 whatever else it does (AI_AUDIT.md section 2)
  blind_share: share of the building's modelled value in tags the AI table marks IGNORED or PARTIAL

    python -I join.py      -> join.tsv, JOIN.md (numbers)
"""
import csv, io, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(AUD, 'balance', '_work'))
import load  # noqa: E402

PROD = 1  # yield index: food 0, production 1, commerce 2


def nums(v):
    """A yield array as parsed by load.py: [('iYield','n'), ...] -> [n, ...]"""
    out = []
    if isinstance(v, list):
        for _, x in v:
            if isinstance(x, str):
                try:
                    out.append(int(x))
                except ValueError:
                    out.append(0)
    return out


def walk_prod(v):
    """Positive production anywhere inside a nested yield structure (terrain / plot / river / vicinity lists)."""
    if isinstance(v, list):
        flat = nums(v)
        if flat and len(flat) == len(v) and len(flat) > PROD and flat[PROD] > 0:
            return True
        for _, x in v:
            if isinstance(x, list) and walk_prod(x):
                return True
    return False


def prod_pass1(tags):
    for t in ('YieldChanges', 'YieldModifiers', 'YieldPerPopChanges'):
        n = nums(tags.get(t))
        if len(n) > PROD and n[PROD] > 0:
            return t
    for t in ('TerrainYieldChanges', 'PlotYieldChanges', 'RiverPlotYieldChanges', 'BonusYieldModifiers',
              'VicinityBonusYieldChanges'):
        if walk_prod(tags.get(t)):
            return t
    if tags.get('bPower') == '1':
        return 'bPower'
    try:
        if int(tags.get('iFreeSpecialist', '0')) > 0:
            return 'iFreeSpecialist'
    except ValueError:
        pass
    return ''


def main():
    cov = {}
    with io.open(os.path.join(AUD, 'ai', 'ai_tag_coverage.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            cov[r['tag']] = r['status']
    rows = []
    with io.open(os.path.join(AUD, 'balance', 'building_values.tsv'), encoding='utf-8') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    recs = load.load()['recs']
    out = []
    for r in rows:
        if r['origin'] == 'core' or r['class'] not in ('ordinary', 'national wonder'):
            continue
        rec = recs.get(('building', r['type']))
        tags = rec['tags'] if rec else {}
        flags = set(x for x in r['flags'].split(',') if x)
        vparts = {k[2:]: float(v or 0) for k, v in r.items() if k.startswith('v_') and v not in ('', None)}
        pos = sum(v for v in vparts.values() if v > 0)
        blind = sum(v for k, v in vparts.items() if v > 0 and cov.get(k) in ('IGNORED', 'PARTIAL'))
        p1 = prod_pass1(tags)
        if 'UNMODELLED' in flags and not float(r['value_per_turn'] or 0):
            worth = 'UNMODELLED'
        elif flags & {'FOR-SHOW', 'NET-NEGATIVE'}:
            worth = 'WEAK'
        else:
            worth = 'WORTH'
        out.append(dict(type=r['type'], name=r['name'], origin=r['origin'], cls=r['class'], era=r['era'],
                        pct=r['pct_vs_core_peers'], flags=r['flags'], worth=worth, ai_sees=p1 or '-',
                        blind_share='%.2f' % (blind / pos if pos else 0)))
    with io.open(os.path.join(HERE, 'join.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter='\t')
        w.writeheader()
        w.writerows(out)

    # core comparison for the AI-visibility rate
    core_n = core_p = 0
    for r in rows:
        if r['origin'] == 'core' and r['class'] == 'ordinary':
            rec = recs.get(('building', r['type']))
            if rec:
                core_n += 1
                core_p += bool(prod_pass1(rec['tags']))

    L = []
    L.append('# Join: worth building x visible to the AI (%d buildings of ours: ordinary + national wonders)\n' % len(out))
    grid = collections.Counter((o['worth'], o['ai_sees'] != '-') for o in out)
    L.append('| | AI sees it (production) | AI blind in its first call | total |')
    L.append('|---|---:|---:|---:|')
    for wv in ('WORTH', 'WEAK', 'UNMODELLED'):
        a, b = grid[(wv, True)], grid[(wv, False)]
        L.append('| %s | %d | %d | %d |' % (wv, a, b, a + b))
    L.append('')
    L.append('Core ordinary buildings with production in a first-call tag: %d of %d (%.0f %%); ours: %.0f %%.\n' % (
        core_p, core_n, 100.0 * core_p / max(core_n, 1),
        100.0 * sum(o['ai_sees'] != '-' for o in out) / len(out)))
    L.append('## By round (ordinary + national wonders)\n')
    L.append('| origin group | n | worth | weak | worth but AI-blind | share AI-blind |')
    L.append('|---|---:|---:|---:|---:|---:|')
    by = collections.defaultdict(list)
    for o in out:
        g = o['origin'].rsplit('-', 1)[0] if o['origin'].startswith('Horizons') else o['origin']
        by[g].append(o)
    for g in sorted(by):
        os_ = by[g]
        n = len(os_)
        wn = sum(o['worth'] == 'WORTH' for o in os_)
        wk = sum(o['worth'] == 'WEAK' for o in os_)
        wb = sum(o['worth'] == 'WORTH' and o['ai_sees'] == '-' for o in os_)
        L.append('| %s | %d | %d | %d | %d | %.0f %% |' % (g, n, wn, wk, wb, 100.0 * sum(o['ai_sees'] == '-' for o in os_) / n))
    with io.open(os.path.join(HERE, 'JOIN.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
