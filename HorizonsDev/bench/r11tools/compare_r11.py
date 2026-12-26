# -*- coding: utf-8 -*-
"""compare_r11.py <run dir with r11_game_dump.tsv> [--lists <r11_lists.tsv>]   (r11-bench, 2026-11-28)

BENCH_BRIEF_R11 B2, offline half: the game's own data (scenarios\\grandeur_data.py's dump) against what the stage
should give (scenarios\\r11_lists.tsv, from staging by make_r11_lists.py):
  K1 every round-11 Type of every kind exists in the game (TYPE rows), and its name is a text (not a TXT_KEY)
  K2 units: PrereqTech, AND techs, ObsoleteTech, UnitUpgrades, FreePromotions, the WN builds = staging; a unit merge
     entry's UnitUpgrades / Builds are in the merged unit (a merge only adds)
  K3 buildings: PrereqTech, ObsoleteTech, World Wonder (iMaxGlobalInstances 1), FreePromoTypes of the 30 capstones
  K4 civics: category and technology; the three new categories; projects, promotions, corporations, resources: tech
  K5 the technology tree: techgraph_r11.py game <dump> --compare (every tech's column / era / prerequisites = the
     weave output; all enabled techs reachable from the save's techs)
Last line "RESULT: n FAILED".
"""
import io, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCN = os.path.join(os.path.dirname(HERE), 'scenarios')
KIND = {'X': 'tech', 'B': 'building', 'U': 'unit', 'UM': 'unit', 'P': 'promotion', 'PL': 'promotionline', 'V': 'civic',
        'O': 'civicoption', 'J': 'project', 'C': 'corporation', 'R': 'bonus', 'I': 'improvement', 'IM': 'improvement',
        'D': 'build', 'T': 'trigger', 'E': 'event', 'K': 'concept'}


def lists(path):
    out = []
    for l in io.open(path, encoding='ascii').read().splitlines():
        f = l.split('\t')
        if len(f) < 3:
            continue
        d = {}
        if len(f) > 3:
            for kv in f[3].split(';'):
                if '=' in kv:
                    k, v = kv.split('=', 1)
                    d[k] = v
        out.append((f[0], f[1], f[2], d))
    return out


def L(d, k):
    return [x for x in d.get(k, '').split(',') if x]


def main():
    a = sys.argv[1:]
    run = a[0]
    lp = a[a.index('--lists') + 1] if '--lists' in a else os.path.join(SCN, 'r11_lists.tsv')
    dump = os.path.join(run, 'r11_game_dump.tsv')
    rows = lists(lp)
    types, units, blds, civics, projs, promos, corps, bonus, opts = {}, {}, {}, {}, {}, {}, {}, {}, {}
    for l in io.open(dump, encoding='utf-8', errors='replace').read().splitlines():
        f = [x.replace('NONE(-1)', 'NONE') for x in l.split('\t')]
        if f[0] == 'TYPE':
            types[(f[1], f[2])] = f[4] == '1'
        elif f[0] == 'UNIT':
            units[f[1]] = {'tech': f[2], 'and': [x for x in f[3].split(',') if x], 'obs': f[4], 'up': [x for x in f[5].split(',') if x],
                           'fp': [x for x in f[6].split(',') if x], 'builds': [x for x in f[7].split(',') if x]}
        elif f[0] == 'BLD':
            blds[f[1]] = {'tech': f[2], 'obs': f[3], 'maxg': f[4], 'maxp': f[5], 'water': f[6], 'fpt': [x for x in f[7].split(',') if x]}
        elif f[0] == 'CIVIC':
            civics[f[1]] = (f[2], f[3])
        elif f[0] == 'OPTION':
            opts[f[1]] = f[2]
        elif f[0] == 'PROJECT':
            projs[f[1]] = f[2]
        elif f[0] == 'PROMO':
            promos[f[1]] = f[2]
        elif f[0] == 'CORP':
            corps[f[1]] = f[2]
        elif f[0] == 'BONUS':
            bonus[f[1]] = (f[2], f[3])
    fails = []
    r11builds = set(r[1] for r in rows if r[0] == 'D')
    nk = {}
    none = lambda s: s if s else 'NONE'
    for k, ty, b, d in rows:
        kind = KIND.get(k)
        if kind is None:
            continue
        nk[k] = nk.get(k, 0) + 1
        if (kind, ty) not in types:
            fails.append('K1 %s %s (%s) is not in the game' % (k, ty, b))
            continue
        if k not in ('UM', 'IM', 'E', 'T', 'D', 'PL', 'X') and not types[(kind, ty)]:
            fails.append('K1 %s %s (%s): its name is not a text' % (k, ty, b))
        if k == 'U':
            g = units.get(ty)
            if g is None:
                fails.append('K2 %s: no UNIT row' % ty)
                continue
            for key in ('tech', 'obs'):
                if none(d.get(key)) != g[key]:
                    fails.append('K2 %s %s: game %s, staging %s' % (ty, key, g[key], none(d.get(key))))
            for key in ('and', 'up', 'fp'):
                if sorted(L(d, key)) != sorted(g[key]):
                    fails.append('K2 %s %s: game %s, staging %s' % (ty, key, g[key], L(d, key)))
            wn = [x for x in L(d, 'builds') if x in r11builds]      # the dump lists only WN's 9 builds
            lack = [x for x in wn if x not in g['builds']]
            if lack:
                fails.append('K2 %s: WN builds missing in the game %s' % (ty, lack))
        elif k == 'UM':
            g = units.get(ty)
            if g is None:
                fails.append('K2 merge %s: no UNIT row' % ty)
                continue
            lack = [x for x in L(d, 'up') if x not in g['up']] + [x for x in L(d, 'builds') if x not in g['builds']]
            if lack:
                fails.append('K2 merge entry %s (%s): not in the merged unit %s' % (ty, b, lack))
        elif k == 'B':
            g = blds.get(ty)
            if g is None:
                fails.append('K3 %s: no BLD row' % ty)
                continue
            for key in ('tech', 'obs'):
                if none(d.get(key)) != g[key]:
                    fails.append('K3 %s %s: game %s, staging %s' % (ty, key, g[key], none(d.get(key))))
            if bool(d.get('ww')) != (g['maxg'] == '1'):
                fails.append('K3 %s: World Wonder in staging %s, game iMaxGlobalInstances %s' % (ty, bool(d.get('ww')), g['maxg']))
            if sorted(L(d, 'fpt')) != sorted(g['fpt']):
                fails.append('K3 %s FreePromoTypes: game %s, staging %s' % (ty, g['fpt'], L(d, 'fpt')))
        elif k == 'V':
            g = civics.get(ty)
            if g is None or g != (d.get('opt'), none(d.get('tech'))):
                fails.append('K4 civic %s: game %s, staging %s' % (ty, g, (d.get('opt'), none(d.get('tech')))))
        elif k == 'J':
            if projs.get(ty) != none(d.get('tech')):
                fails.append('K4 project %s: game tech %s, staging %s' % (ty, projs.get(ty), d.get('tech')))
        elif k == 'P':
            if promos.get(ty) != none(d.get('tech')):
                fails.append('K4 promotion %s: game tech %s, staging %s' % (ty, promos.get(ty), d.get('tech')))
        elif k == 'C':
            if corps.get(ty) != none(d.get('tech')):
                fails.append('K4 corporation %s: game tech %s, staging %s' % (ty, corps.get(ty), d.get('tech')))
        elif k == 'R':
            if bonus.get(ty) != (none(d.get('reveal')), none(d.get('trade'))):
                fails.append('K4 resource %s: game %s, staging %s' % (ty, bonus.get(ty), (d.get('reveal'), d.get('trade'))))
    for oty, want in (('CIVICOPTION_HZ_FAMILY', 'Family'), ('CIVICOPTION_HZ_CITIES', 'Urbanism'), ('CIVICOPTION_HZ_DOCTRINE', 'Doctrine')):
        if opts.get(oty) != want:
            fails.append('K4 %s is displayed %r, want %r' % (oty, opts.get(oty), want))
    print('compared: %s' % ', '.join('%s %d' % kv for kv in sorted(nk.items())))
    print('game dump: %d TYPE rows, %d UNIT, %d BLD, %d CIVIC, %d PROJECT' % (len(types), len(units), len(blds), len(civics), len(projs)))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'techgraph_r11.py'), 'game', dump, '--compare'], capture_output=True, text=True)
    tg = r.stdout.strip().splitlines()
    for l in tg[-12:]:
        print('  techgraph: ' + l)
    if r.returncode != 0:
        fails.append('K5 techgraph_r11.py game --compare: %s' % (tg[-1] if tg else r.stderr.strip()[-200:]))
    for f in fails[:150]:
        print('FAIL ' + f)
    if len(fails) > 150:
        print('... %d more' % (len(fails) - 150))
    print('RESULT: %d FAILED' % len(fails))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
