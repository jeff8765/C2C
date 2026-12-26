# Polar capitals and the smallest capital distance per size, before and after the start rule (emulator output).
import re, sys
NAMES = ['Duel', 'Tiny', 'Small', 'Standard', 'Large', 'Huge', 'Giant', 'Gigantic']


def read(path):
    res, blk = {}, None
    for l in open(path).read().splitlines():
        if l.startswith('RUN '):
            m = re.search(r'size=(\d+) option=(\d+) seed=\d+ climate=\d+ sealevel=(\d+)', l)
            blk = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
            res[blk] = {'bad': 0}
        elif blk is not None:
            if l.startswith('starts.polar='):
                res[blk]['polar'] = int(l.split('=')[1].split()[0])
            elif l.startswith('starts.minStepDistance='):
                res[blk]['min'] = int(l.split('=')[1])
            elif l.startswith('starts.plots='):
                res[blk]['n'] = len([x for x in l.split('=')[1].split(',') if x])
            elif l.startswith('check.') and not (l.endswith('=0') or l.endswith('=')):
                res[blk]['bad'] += 1
            elif l.startswith('EXCEPTION'):
                res[blk]['bad'] += 1
    return res


a, b = read(sys.argv[1]), read(sys.argv[2])
print('| size (runs) | polar capitals before / after | smallest capital distance before / after (min over the 12 runs) | runs with a failed check after |')
print('|---|---|---|---|')
for s in range(8):
    ka = [k for k in a if k[0] == s]
    print('| %s (%d) | %d / %d | %d / %d | %d |' % (NAMES[s], len(ka), sum(a[k]['polar'] for k in ka), sum(b[k]['polar'] for k in ka),
          min(a[k]['min'] for k in ka), min(b[k]['min'] for k in ka), sum(1 for k in ka if b[k]['bad'])))
print('total polar capitals: before %d in %d runs, after %d; runs: %d' % (sum(v['polar'] for v in a.values()),
      sum(1 for v in a.values() if v['polar']), sum(v['polar'] for v in b.values()), len(b)))
