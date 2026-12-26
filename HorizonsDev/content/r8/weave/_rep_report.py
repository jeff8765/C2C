# -*- coding: utf-8 -*-
"""_rep_report.py - writes weave\\REPAIR_REPORT_R8.md: the repair pass of the round-8 arrow sources (2026-11-15),
comparing the current plan with the 00:12 plan (_valid_0012). Tables (a) and (b) are computed; (c) is the hand list."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('HZ_WEAVE_PROFILE', 'r8')
import techweave as tw  # noqa: E402
import weave_conf as conf  # noqa: E402
import _rep_edits  # noqa: E402

OLD = os.path.join(HERE, '_valid_0012', 'TECH_PLAN_R8.tsv')
OUTP = os.path.join(HERE, 'REPAIR_REPORT_R8.md')

# (c) rows whose arrow source came LATER than the tech (or only marginally earlier) and that KEEP it: no true
# predecessor reaches a free cell and no honest era move exists (coordinator's bound, 2026-11-15)
LOOSE = [
    ('Fortification', 'Monarchy', 'Jericho\'s wall (c. 8000 BC) is older than kingship; the honest source (Sedentary '
     'Lifestyle) reaches only column 20, which would drop Masonry and 11 columns of cost. Uruk\'s royal wall (c. 2900 BC) '
     'is the link'),
    ('Science Fiction', 'Mechanical Computation', 'marginal: Frankenstein (1818) is four years older than Babbage\'s '
     'engine (1822); Verne and Wells came after'),
    ('Oil Drilling', 'Motorsports', 'Drake 1859 vs. motor racing 1894; Industrial column 80 is full, so a tech at x81-84 '
     'can only take its arrow from x80-83, and none of those came before 1859 and leads to oil'),
    ('Home Appliances', 'Radio', 'electric iron 1882 vs. radio 1895 (the electric home of the 1920s is contemporary); '
     'same reason'),
    ('Psychoanalysis', 'Expressionism', 'Studies on Hysteria 1895 vs. Die Bruecke 1905 (contemporaries in Vienna and '
     'Berlin around 1910); same reason'),
    ('Comparative Religion', 'Psychoanalysis', 'Max Mueller 1873 vs. Freud 1895; same reason'),
    ('Spiritism (leaf)', 'Psychoanalysis', 'Kardec 1857 vs. Freud 1895; same reason'),
    ('Electron Microscopy', 'Composites', 'Ruska 1931 vs. glass-fibre composites from the late 1930s; the Atomic era '
     'ends in full columns: only x97-103 sources reach the free cells, all of them later; an Information move fails too'),
    ('Artificial Intelligence', 'Robotics', 'Dartmouth 1956 vs. Unimate 1961; same Atomic reason'),
    ('Immersive Cinema', 'Urban Culture', 'Cinerama 1952 vs. the urban gang culture of the pedia; same reason'),
    ('Airlines', 'Urban Culture', 'KLM 1919 vs. Urban Culture; same reason (an Industrial move is impossible: Flight is '
     'Atomic)'),
    ('Traffic Control', 'New Urbanism', 'traffic lights 1914-20 vs. New Urbanism (1980s); same reason (moving it would '
     'also cut High-Speed Rail\'s arrow)'),
    ('Civil Defense', 'New Urbanism', 'Air Raid Precautions 1924-37 vs. New Urbanism (1980s); same reason'),
    ('Ethology', 'Astrobiology', 'Lorenz 1935 vs. exobiology 1959; Ecology (the vetted source) reaches no free cell'),
    ('Gene Banks', 'Ethology', 'Vavilov\'s seed collection 1920s vs. Lorenz 1935; Genetics reaches no free cell'),
    ('Atmospheric Chemistry', 'Astrogeology', 'Chapman 1930 vs. astrogeology 1960s; Long-Range Forecasting (the vetted '
     'source) reaches no free cell'),
    ('Upper-Air Soundings', 'Atmospheric Chemistry', 'Teisserenc de Bort 1902 vs. Chapman 1930; same Atomic reason'),
    ('Generative Art', 'Streaming Media', 'computer art 1965 vs. streaming 2000s; no earlier source reaches a free cell '
     'at the Information end (Machine Learning included)'),
    ('Adaptive Optics', 'Metamaterials', 'Babcock 1953 / ESO 1989-90 vs. metamaterials 2000; same reason'),
    ('Home Automation', 'Streaming Media', 'ECHO IV 1966 / X10 1975 vs. streaming 2000s; same reason'),
    ('Reusable Launchers', 'Graphene Alloys', 'Space Shuttle 1981 vs. graphene 2004 (the boosters that land, 2015, '
     'come after); same reason'),
    ('Language Models', 'Brain-Machine Interface', 'marginal: Shannon\'s statistics of English 1951 vs. the first '
     'brain-computer interfaces of the 1970s; the models the tech is about (2013-2018) come after; same reason'),
]


def names():
    g = dict((r['type'], r['name'].lstrip('|')) for r in tw.read_tsv(conf.GRAPH))
    return g


def main():
    nm = names()
    old = dict((r['type'], r) for r in tw.read_tsv(OLD))
    new = dict((r['type'], r) for r in tw.read_tsv(conf.PLAN))
    for r in list(old.values()) + list(new.values()):
        nm.setdefault(r['type'], r['name'])
    L = ['# Round 8 - repair of the arrow sources (2026-11-15, r8-architect-2)', '',
         'Rule (coordinator): the OR (arrow) source of a round-8 technology must have come BEFORE it in real history '
         '(the game\'s own order for future-era rows) and a sentence must honestly connect them; loose but earlier '
         'stays. Compared with the 00:12 plan (`weave\\_valid_0012\\TECH_PLAN_R8.tsv`). Method: no re-placement - '
         'single rows edited by hand (`_rep_edits.py`, `_rep_edits_b.py`, applied by `_rep_apply.py` on top of the '
         '00:12 source; `./_rep_run.sh` = apply + build + layout + check; `_rep_explore.py` lists the cells a row could '
         'take with a given source). `place_r8.py` now refuses to overwrite `weave_src_r8.py`.', '',
         'Proof: `techweave.py check` 0 violations (`check_last.txt`); `regress_r7.py` PASS; `freeze_selftest.py` 17 of '
         '17; 316 techs (141 round 7 unchanged, 175 round 8); pictures and `TECH_WEAVE_REPORT_R8.md` regenerated.', '']
    # (a)
    L += ['## (a) Rows whose ERA or COST_COL changed', '',
          '| tech | era before -> after | cost_col before -> after | cell before -> after | cost before -> after |',
          '|---|---|---|---|---|']
    na = 0
    for t, r in new.items():
        o = old.get(t)
        if not o or r.get('round') != '8':
            continue
        if o['era'] != r['era'] or o['cost_col'] != r['cost_col']:
            na += 1
            L.append('| %s | %s | %s | %s,%s -> %s,%s | %s -> %s |' % (
                r['name'], o['era'] if o['era'] == r['era'] else '%s -> %s' % (o['era'], r['era']),
                '%s -> %s' % (o['cost_col'], r['cost_col']), o['x_new'], o['y'], r['x_new'], r['y'], o['cost'], r['cost']))
    moved = [r['name'] for t, r in new.items() if old.get(t) and r.get('round') == '8'
             and (old[t]['x_new'], old[t]['y']) != (r['x_new'], r['y'])
             and old[t]['era'] == r['era'] and old[t]['cost_col'] == r['cost_col']]
    L += ['', '%d rows. Moved cell without an era or cost-column change: %s. Round-7 rows: unchanged (freeze).'
          % (na, ', '.join(moved) or 'none'), '']
    # (b)
    L += ['## (b) Changed sources (arrow) and other changed prerequisites', '',
          '| tech | arrow before -> after | ANDs after | reason |', '|---|---|---|---|']
    nb = 0
    for t, r in new.items():
        o = old.get(t)
        if not o or r.get('round') != '8':
            continue
        if o['or'] != r['or'] or o['and'] != r['and'] or o['required_by'] != r['required_by']:
            nb += 1
            ed = _rep_edits.EDITS.get(t, {})
            dev = (ed.get('dev') or '').replace(' [repair 2026-11-15]', '')
            m = re.search(r'(?:^|; )arrow from [^(;]*\((.*?)\)(?:;|$| -)', dev)
            why = m.group(1) if m else ''
            if dev.startswith('ERA moved'):
                why = dev.split(';')[0].split(', and no ')[0] + ('; ' + why if why else '')
            if o['or'] == r['or']:
                parts = []
                if o['and'] != r['and']:
                    parts.append('AND icons %s -> %s (no longer implied through a repaired source)' % (
                        ', '.join(nm.get(a, a) for a in o['and'].split()) or '-',
                        ', '.join(nm.get(a, a) for a in r['and'].split()) or '-'))
                why = ('source kept (LOOSE, see c); ' if t in _rep_edits.EDITS else 'side effect, source kept; ') +                     '; '.join(parts)
            elif not why:
                why = "faith authors' new leaf_under (staging FA/FB)" if r.get('leaf') == '1' else dev[:160]
            extra = ''
            if o['required_by'] != r['required_by']:
                extra = ' (dependents: %s -> %s)' % (
                    ', '.join(nm.get(x.split(':')[0], x) for x in o['required_by'].split()) or '-',
                    ', '.join(nm.get(x.split(':')[0], x) for x in r['required_by'].split()) or '-')
            L.append('| %s | %s -> %s | %s | %s%s |' % (
                r['name'], nm.get(o['or'], o['or']), nm.get(r['or'], r['or']),
                ', '.join(nm.get(a, a) for a in r['and'].split()) or '-', why.replace('|', '/'), extra))
    L += ['', '%d rows.' % nb, '']
    # (c)
    L += ['## (c) LOOSE rows: source kept although it came later (or only marginally earlier)', '',
          'Why they could not be repaired: an arrow may not cross a cell, and the era ends are full - in the Industrial '
          'era column 80 is occupied in all ten rows, so every tech in x81-84 must take its arrow from x80-83; in the '
          'Atomic and Information eras the free cells are reachable only from the last two or three columns, whose '
          'technologies are mostly later. The draft `from` stays required in each of them (an AND icon, or implied '
          'through the kept source), so the real requirement stands; only the drawn arrow is loose. Options for the coordinator: accept; drop or merge some of these '
          'technologies; or let the arrow come from the era gateway.', '',
          '| tech | kept source | why |', '|---|---|---|']
    for a, b, c in LOOSE:
        L.append('| %s | %s | %s |' % (a, b, c))
    L += ['', 'Every other non-draft source of the audit (about 100 rows, `_rep_orlist.txt`) came earlier and has an '
          'honest link (loose but earlier: kept). Rows of the Nanotech, Transhuman and Stellar eras were judged by the '
          'game\'s own order.', '']
    with open(OUTP, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('wrote %s: (a) %d rows, (b) %d rows, (c) %d rows' % (OUTP, na, nb, len(LOOSE)))


if __name__ == '__main__':
    main()
