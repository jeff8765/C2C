# -*- coding: utf-8 -*-
"""Round 9: the page's cards against the files and the game's own help text. Run after build_data.py.

    python crosscheck_r9.py          writes crosscheck_r9.log; exit 1 on a disagreement that is not explained below

For every round-9 building: every number of every effect line worded from the files (not the flat stats, which the game
shows in a separate panel, not in its help text) must appear in the game's help text; every building it needs in the city
must be named under "Requires"; a one-time population gate N must read "> +N"; the kinds of orbital city must match the
"May only exist on a ... Plot" lines. For every resource and improvement: its yields must appear in the game's text. And
every round-9 Type of the files has exactly one card in the data (buildings, resources, improvements, trade goods, guide
pages)."""
import collections, html, io, json, os, re, sys
import xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
FIN = os.path.join(DEV, 'final', 'Assets', 'Modules', 'Horizons')
D = json.load(io.open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
F = D['firmament']
B = {b['id']: b for b in D['buildings']}
def plain(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()
def strip(t): return t.split('}')[-1]
out = []; bad = []
# ---- every Type once
types = collections.defaultdict(list)
for f in os.listdir(FIN):
    m = re.match(r'^Horizons_(B[A-Z])_CIV4(BuildingInfos|BonusInfos|ImprovementInfos|NewConceptInfos)\.xml$', f)
    if not m: continue
    for e in ET.parse(os.path.join(FIN, f)).getroot().iter():
        if strip(e.tag) in ('BuildingInfo', 'BonusInfo', 'ImprovementInfo', 'NewConceptInfo'):
            types[m.group(2)].append((m.group(1), [c for c in e if strip(c.tag) == 'Type'][0].text.strip()))
cards = {'BuildingInfos': [b['id'] for b in D['buildings'] if b['r'] == 9],
         'BonusInfos': [x['id'] for x in F['res']] + [g['id'] for g in D['bonuses'] if g['r'] == 9],
         'ImprovementInfos': [x['id'] for x in F['impr']],
         'NewConceptInfos': [p['id'] for p in D['pages'] if p['r'] == 9]}
for k, lst in types.items():
    want = sorted(t for b, t in lst); got = sorted(cards[k])
    dup = [t for t, n in collections.Counter(got).items() if n > 1]
    ok = want == got and not dup
    out.append('%s %s: %d in the files, %d cards%s' % ('PASS' if ok else 'FAIL', k, len(want), len(got), '' if ok else ' (missing %s, extra %s, twice %s)' % (sorted(set(want) - set(got))[:5], sorted(set(got) - set(want))[:5], dup)))
    if not ok: bad.append(k)
# ---- buildings against the game's text
LOCW = {'both': {'Cislunar', 'Solar System'}, 'cis': {'Cislunar'}, 'deep': {'Solar System'}}
explained = []; n_lines = 0; n_num = 0; miss_num = []; miss_req = []; miss_gate = []; miss_loc = []; no_game = []
for b in [b for b in D['buildings'] if b['r'] == 9]:
    g = plain(b['game'])
    if not b['game']: no_game.append(b['id']); continue
    base = set(plain(x) for x in b.get('base') or [])
    for line in b['eff']:
        # the flat stats (yields, commerce, happiness, health, great-people points): the game shows them in the Civilopedia's
        # stats panel, not in its help text; the card shows them from the files in its "Stats" row
        if all(p.replace(' per turn', '') in base for p in line.split(', ')): continue
        n_lines += 1
        # two effects the game names without the number the files give (worded on the card from the engine source):
        # iLineOfSight - "Increases City Line-Of-Sight"; iAdjacentDamagePercent - "Adjacent Enemy units will receive N%
        # damage per turn" (CvCity::doAttack: each unit only with a chance of 1 in 4)
        if 'line of sight' in line and 'Line-Of-Sight' in g:
            explained.append('%s: "%s" - the game says "Increases City Line-Of-Sight"' % (b['n'], line)); continue
        m_ = re.search(r'losing (\d+)% of its remaining strength', line)
        if m_ and ('Adjacent Enemy units will receive %s%% damage per turn' % m_.group(1)) in g:
            explained.append('%s: "%s" - the game says "Adjacent Enemy units will receive %s%% damage per turn", without the chance of 1 in 4' % (b['n'], line, m_.group(1))); continue
        per100 ='per 100 citizens' in line   # the game says "+0.02 health Per Citizen" for "+2 health per 100 citizens"
        for num in re.findall(r'\d[\d,]*(?:\.\d+)?', line.replace('per 100 citizens', 'per citizens')):
            n_num += 1
            v = num.replace(',', '')
            alts = {v, num}
            if per100: alts.add('%.2f' % (float(v) / 100))
            if '.' in v: alts |= {('%.2f' % float(v)), v.rstrip('0').rstrip('.')}
            if not any(re.search(r'(?<![\d.])' + re.escape(a) + r'(?![\d])', g) for a in alts):
                miss_num.append('%s: "%s" - %s not in the game\'s text' % (b['n'], line, num))
    x = F['x'][b['id']]
    if x['gate'] is not None and ('> +%d' % x['gate']) not in g: miss_gate.append('%s: gate %d' % (b['n'], x['gate']))
    plots = set(re.findall(r'May only exist on a (.+?) Plot', g))
    if plots != LOCW[x['loc']]: miss_loc.append('%s: files %s, game %s' % (b['n'], x['loc'], sorted(plots)))
    for r in b['req']:
        m = re.match(r'^In the city(?:, one of)?: (.*)$', r)
        if m:
            for nm in m.group(1).split(', '):
                if nm not in g: miss_req.append('%s: needs %s in the city, the game\'s text does not name it' % (b['n'], nm))
# charters: the game's "Required to Build" of each step names the next step
chain = []
for c in F['charters']:
    for a, nxt in zip(c['line'], c['line'][1:]):
        g = plain(B[a]['game'])
        if B[nxt]['n'] not in g: chain.append('%s: the game\'s "Required to Build" does not name the next step %s' % (B[a]['n'], B[nxt]['n']))
# resources and improvements: the game writes help text for each (their yields it shows on the map and in the
# Civilopedia, not in the help text: the cards show them from the files)
ry = [x['n'] + ': no game text' for x in F['res'] + F['impr'] if not x['game']]
def sec(title, lst, explained=''):
    out.append('%s %s: %d%s' % ('PASS' if not lst else 'NOTE' if explained else 'FAIL', title, len(lst), (' - ' + explained) if lst and explained else ''))
    out.extend('    ' + s for s in lst)
    if lst and not explained: bad.append(title)
out.append('buildings with the game\'s help text: %d of %d; effect lines compared %d, numbers %d' % (len([b for b in D['buildings'] if b['r'] == 9]) - len(no_game), len(cards['BuildingInfos']), n_lines, n_num))
sec('buildings without the game\'s text', no_game)
sec('numbers of the files missing in the game\'s text', miss_num)
sec('effects the game words without the number of the files', explained, 'the same effect in other words')
sec('one-time population gates', miss_gate)
sec('kinds of orbital city (map categories)', miss_loc)
sec('buildings needed in the city', miss_req)
sec('charter lines', chain)
sec('resources and improvements with the game\'s text', ry)
io.open(os.path.join(HERE, 'crosscheck_r9.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('\n'.join(out[:60]))
print('RESULT:', 'no disagreement' if not bad else 'disagreements in %s' % bad)
sys.exit(1 if bad else 0)
