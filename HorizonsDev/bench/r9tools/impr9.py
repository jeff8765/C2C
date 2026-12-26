# Round 9 bench (r9-bench, 2026-11-16): what player 0's workers did in a run of the player's save (firmament_save.py
# writes plots_load.tsv / plots_end.tsv of player 0's plots).
#   python impr9.py <run>
# Reports: improvement changes on plots with a BR resource; every change on a plot that held a round-3 habitat
# improvement; the BR improvements standing at the end; all improvement transitions by count.
import collections, io, os, sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')
HABITAT = ('IMPROVEMENT_HZ_HABITAT_OUTPOST', 'IMPROVEMENT_HZ_HABITAT_CLUSTER', 'IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO', 'IMPROVEMENT_HZ_MIRROR_SWARM')
BR_IMP = ('GEOSTATIONARY_PLATFORM', 'LAGRANGE_DEPOT', 'CAPTURE_RIG', 'SALVAGE_TENDER', 'CORRIDOR_BEACON', 'ASTEROID_PROCESSING_RIG',
          'VOLATILE_EXTRACTION_RIG', 'TROJAN_MINING_STATION', 'ICE_DWARF_STATION', 'FOCAL_STATION', 'HELIOPAUSE_STATION')
BR_IMP = tuple('IMPROVEMENT_HZ_' + x for x in BR_IMP)


def read(p):
    lines = io.open(p, encoding='latin-1').read().splitlines()
    head = lines[0].split('\t')
    return dict(((int(d['x']), int(d['y'])), d) for d in (dict(zip(head, l.split('\t'))) for l in lines[1:] if l))


def main():
    run = sys.argv[1]
    a = read(os.path.join(OUT, run, 'plots_load.tsv'))
    b = read(os.path.join(OUT, run, 'plots_end.tsv'))
    both = [k for k in a if k in b]
    trans = collections.Counter()
    for k in both:
        if a[k]['improvement'] != b[k]['improvement']:
            trans[(a[k]['improvement'], b[k]['improvement'])] += 1
    print('player 0 plots: %d at load, %d at the end, %d on both; improvement changes %d' % (len(a), len(b), len(both), sum(trans.values())))
    for (x, y), n in trans.most_common(30):
        print('  %4d  %s -> %s' % (n, x.replace('IMPROVEMENT_', ''), y.replace('IMPROVEMENT_', '')))
    br = [k for k in b if b[k]['bonus'].startswith('BONUS_HZ_') and b[k]['bonus'] in BR_BONUS]
    print('BR resource plots of player 0 at the end: %d' % len(br))
    for k in br:
        print('  %s at %s: %s -> %s (terrain %s)' % (b[k]['bonus'][9:], k, a.get(k, {}).get('improvement', '?'), b[k]['improvement'], b[k]['terrain']))
    hab = [k for k in both if a[k]['improvement'] in HABITAT and b[k]['improvement'] != a[k]['improvement']]
    print('habitat improvements at load: %d; replaced: %d %s' % (len([k for k in a if a[k]['improvement'] in HABITAT]), len(hab),
          [(k, a[k]['improvement'][15:], b[k]['improvement'], b[k]['bonus']) for k in hab][:12]))
    bri = [k for k in b if b[k]['improvement'] in BR_IMP]
    print('BR improvements standing at the end: %d %s; without their resource: %s' % (len(bri), [(k, b[k]['improvement'][15:], b[k]['bonus'][9:]) for k in bri][:12],
          [k for k in bri if not b[k]['bonus'].startswith('BONUS_HZ_')]))


BR_BONUS = set()
if __name__ == '__main__':
    import re
    st = os.path.join(os.path.dirname(OUT), '..', 'staging', 'BR', 'Modules', 'Horizons', 'Horizons_BR_CIV4BonusInfos.xml')
    BR_BONUS.update(re.findall(r'<Type>(BONUS_HZ_[A-Z_]+)</Type>', io.open(st, encoding='utf-8').read()))
    main()
