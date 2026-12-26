# -*- coding: ascii -*-
"""Design-time explorer for batch VA: every live civic (core + installed modules, rounds 1-7) of the seven VA
categories, in tree order (columns of content\\r8\\tech_tree_r8.tsv), with upkeep, anarchy, AI weight, effect lines
and the rough AI estimate of verify_va.ai_estimate. Read-only; writes live_VA.txt here.

    python explore_va.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_va as L
import verify_va as V

OPTIONS = ['CIVICOPTION_GOVERNMENT', 'CIVICOPTION_RULE', 'CIVICOPTION_POWER', 'CIVICOPTION_MILITARY', 'CIVICOPTION_RELIGION',
           'CIVICOPTION_SOCIETY', 'CIVICOPTION_HZ_JUSTICE']


def main():
    live = L.Live()
    tree = L.tree_r8()
    tx = live.texts()
    out = []
    w = out.append
    for opt in OPTIONS:
        rows = []
        for t, (e, f) in live.infos('civic').items():
            if L.kidtxt(e, 'CivicOptionType') != opt:
                continue
            d, dup = V.civic_dict(e)
            tech = L.kidtxt(e, 'TechPrereq', 'NONE') or 'NONE'
            td = tree.get(tech)
            if tech != 'NONE' and (td is None or not td['enabled']):
                continue
            x = td['x'] if td else -1
            era = td['era'] if td else '-'
            src = 'core' if os.sep + 'Modules' + os.sep not in f else os.path.basename(f).split('_CIV4')[0]
            rows.append((x, t, tx.get(L.kidtxt(e, 'Description', ''), t), tech, era, src, d))
        rows.sort()
        w('')
        w('=' * 160)
        w(opt)
        w('=' * 160)
        for x, t, name, tech, era, src, d in rows:
            up = (d['Upkeep'].text or '').strip().replace('UPKEEP_', '') if 'Upkeep' in d else '-'
            an = (d['iAnarchyLength'].text or '0').strip() if 'iAnarchyLength' in d else '0'
            aw = (d['iAIWeight'].text or '0').strip() if 'iAIWeight' in d else '0'
            est = []
            for label, C, pop, era_i in V.SCEN:
                a, fl = V.ai_estimate(d, C, pop, era_i, False)
                est.append('%6d' % round(a))
            w('x%-4s %-26s %-12s %-36s %-14s up %-7s an %s aiw %-3s AI %s fl %d' % (
                x if x >= 0 else '-', name[:26], era[:12], tech, src[:14], up, an, aw, ' '.join(est), fl))
            line = '        '
            for s in V.effect_text(d):
                if len(line) + len(s) > 156:
                    w(line.rstrip())
                    line = '        '
                line += s + '; '
            if line.strip():
                w(line.rstrip().rstrip(';'))
    p = os.path.join(HERE, 'live_VA.txt')
    open(p, 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(out) + '\n')
    print('written %s (%d lines)' % (p, len(out)))


if __name__ == '__main__':
    main()
