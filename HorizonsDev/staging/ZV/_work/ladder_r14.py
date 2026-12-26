# -*- coding: ascii -*-
"""Round 14 ladder test for batch ZV (DECISIONS_R11 14 method, reused unchanged).

    python ladder_r14.py            -> prints the summary, writes ladder_ZV.md beside this file

The model (S16 / L160 empires, the engine's upkeep and AI_civicValue terms, the player-value pricing of gold and research)
is content\\r11\\review\\ladder_r11.py, IMPORTED read-only (no bytecode written): value(), s16(), l160(), ai_emp(),
cost_function(), civic_dict(). What is new here: the rungs = every live civic of the four ladder categories (core + every
module civic file, LIVE columns from plan\\_work_b\\out\\techs_b.tsv) + the staged ZV civics; Language values are the
installed ones (decision 22 ladder applied), no re-assignment by position.
A new rung WINS when its player value beats the previous rung in both empires; the NEXT live rung must then beat the new
one (printed as the next row). AI view: 2 / 20 / 100-city AIs, STALL when a rung rates at or below the best earlier one.
"""
import os, io, sys, glob, json
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_r14
sys.path.insert(0, os.path.join(live_r14.HZ, 'content', 'r11', 'review'))
import ladder_r11 as L

STAGE14 = os.path.join(live_r14.R14, 'staging')
CATS = [('Language', 'CIVICOPTION_LANGUAGE'), ('Family', 'CIVICOPTION_HZ_FAMILY'), ('Urbanism', 'CIVICOPTION_HZ_CITIES'),
        ('Doctrine', 'CIVICOPTION_HZ_DOCTRINE')]
PAIRS = [('CIVIC_HZ_MATRILINEAL_CLANS', 'CIVIC_HZ_PATRILINEAL_CLANS'),
         ('CIVIC_HZ_HABITAT_ZONING', 'CIVIC_HZ_ARCOLOGICAL_PLANNING')]
ERA = {'GALACTIC': 'STELLAR'}


def techs():
    out = {}
    for t, r in live_r14.techs().items():
        out[t] = {'col': r['col'], 'era': ERA.get(r['era'], r['era']), 'src': 'live'}
    return out


def all_civics():
    files = [(p, 'live') for p in live_r14.files()]
    for b in ('ZV', 'ZW', 'ZX'):
        p = os.path.join(STAGE14, b, 'Modules', 'Horizons', 'Horizons_%s_CIV4CivicInfos.xml' % b)
        if os.path.exists(p):
            files.append((p, 'NEW ' + b))
    byt, order = {}, []
    for p, src in files:
        for e in L.strip_ns(ET.parse(p).getroot()).iter('CivicInfo'):
            if not e.findtext('CivicOptionType'):
                continue
            d = L.civic_dict(e, src)
            if d['Type'] not in byt:
                order.append(d['Type'])
            byt[d['Type']] = d
    return [byt[t] for t in order]


def bld():
    refs = json.load(io.open(os.path.join(live_r14.R14, 'tools', 'hz_refs_r14.json'), encoding='utf-8'))['buildings']
    return dict((k, (v.get('tech'), v.get('cls'))) for k, v in refs.items())


def rungs(opt, civs, T):
    out = []
    for c in civs:
        if c.get('CivicOptionType') != opt:
            continue
        tech = c.get('TechPrereq') or 'NONE'
        c['_col'] = T.get(tech, {}).get('col') if tech != 'NONE' else 0
        c['_era'] = T.get(tech, {}).get('era', 'PREHISTORIC') if tech != 'NONE' else 'PREHISTORIC'
        out.append(c)
    out.sort(key=lambda c: c['_col'] if c['_col'] is not None else 999)
    return out


def groups(order):
    gl, done = [], set()
    pair_of = {}
    for a, b in PAIRS:
        pair_of[a] = pair_of[b] = (a, b)
    for c in order:
        if c['Type'] in done:
            continue
        mem = [x for x in order if x['Type'] in pair_of.get(c['Type'], (c['Type'],))]
        gl.append(mem)
        done.update(x['Type'] for x in mem)
    return gl


def run():
    T = techs()
    civs = all_civics()
    B = bld()
    cost_at = L.cost_function()
    md, summary = [], []
    for title, opt in CATS:
        gl = groups(rungs(opt, civs, T))
        md += ['## %s' % title, '']
        for empname, empf in (('S16', L.s16), ('L160', L.l160)):
            md += ['### %s - %s' % (title, empname), '',
                   '| rung | col | era | upkeep | gold/turn | player value | d player | AI value | d AI | verdict | lines |',
                   '|---|---|---|---|---|---|---|---|---|---|---|']
            for k, grp in enumerate(gl):
                for c in grp:
                    era, col = c['_era'], c['_col']
                    emp = empf(era, col, cost_at)
                    pv, up, _ = L.value(c, era, emp, True, B, T)
                    av, _, _ = L.value(c, era, emp, False, B, T)
                    dp = da = None
                    verdict = 'start'
                    if k:
                        prev = gl[k - 1]
                        dp = pv - max(L.value(p, era, emp, True, B, T)[0] for p in prev)
                        da = av - max(L.value(p, era, emp, False, B, T)[0] for p in prev)
                        new_here = c['src'].startswith('NEW') or any(p['src'].startswith('NEW') for p in prev)
                        if dp > 0:
                            verdict = 'WIN'
                        elif k == 1 and empname == 'L160':
                            verdict = 'n/a (vs default)'
                        else:
                            verdict = 'LOSES'
                        if verdict == 'LOSES' and new_here:
                            summary.append('LOSES %s %s (prev %s): d player %s' % (empname, c['Type'], prev[0]['Type'], L.fmt(dp)))
                        if new_here and verdict == 'WIN':
                            summary.append('win   %-4s %-40s over %-36s d player %12s  (%s)' % (
                                empname, c['Type'].replace('CIVIC_', ''), prev[0]['Type'].replace('CIVIC_', ''), L.fmt(dp),
                                'new rung' if c['src'].startswith('NEW') else 'next live rung over the new one'))
                    md.append('| %s%s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                        '**NEW** ' if c['src'].startswith('NEW') else '', c['Type'].replace('CIVIC_', ''), col, era[:4],
                        L.SHORT.get(c.get('Upkeep') or None, c.get('Upkeep')), L.fmt(up), L.fmt(pv),
                        '' if dp is None else L.fmt(dp), L.fmt(av), '' if da is None else L.fmt(da), verdict, L.lines_text(c)))
            md.append('')
        md += ['### %s - AI view: 2 / 20 / 100-city AIs of the rung\'s era' % title, '', '| rung | 2 | 20 | 100 |', '|---|---|---|---|']
        for k, grp in enumerate(gl):
            for c in grp:
                cells = []
                for C in (2, 20, 100):
                    emp = L.ai_emp(C)(c['_era'], c['_col'], cost_at)
                    v = L.value(c, c['_era'], emp, False, B, T)[0]
                    earlier = [p for g2 in gl[:k] for p in g2]
                    mark = ''
                    if earlier:
                        bestc = max(earlier, key=lambda p: L.value(p, c['_era'], emp, False, B, T)[0])
                        best = L.value(bestc, c['_era'], emp, False, B, T)[0]
                        if v <= best:
                            mark = ' STALL (< %s)' % bestc['Type'].replace('CIVIC_', '')
                            if c['src'].startswith('NEW') or bestc['src'].startswith('NEW'):
                                summary.append('AI stall %s %s at %d cities (best earlier %s)' % (
                                    title, c['Type'].replace('CIVIC_', ''), C, bestc['Type'].replace('CIVIC_', '')))
                    cells.append(L.fmt(v) + mark)
                md.append('| %s%s | %s |' % ('**NEW** ' if c['src'].startswith('NEW') else '', c['Type'].replace('CIVIC_', ''),
                                             ' | '.join(cells)))
        md.append('')
    return md, summary


def main():
    md, summary = run()
    head = ['# Batch ZV ladder test (round-11 method, `ladder_r14.py`)', '',
            'Model: `content\\r11\\review\\ladder_r11.py` docstring (imported unchanged). Player value = gold-per-turn units, '
            'gold / research priced at the empire\'s output, upkeep in real gold at Chieftain. d = against the best rung '
            'of the previous group, both rated by the empire at this rung\'s column. Live columns (techs_b.tsv).', '',
            '## Summary (rows that involve a new rung)', '']
    head += ['- ' + s for s in summary]
    out = os.path.join(HERE, 'ladder_ZV.md')
    with io.open(out, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(head + [''] + md) + '\n')
    print('\n'.join(summary))
    print('written', out)


if __name__ == '__main__':
    main()
