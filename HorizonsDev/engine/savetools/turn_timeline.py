"""Per-player timeline of the turns in a bench.log (after START LOAD).

For every player: its own turn processing (the hook's "P n end" time = CvPlayer::doTurn) and the time until the next
player's turn starts (= its unit moves and whatever else runs before the next player begins).  Also the stalls (GAP).
"""
import re
import sys

NAMES = {}


def main(path):
    txt = open(path, encoding='latin-1').read()
    txt = txt.split('START LOAD', 1)[1]
    for m in re.finditer(r'^  player +(\d+) (.+?) +cities +(\d+) units +(\d+)', txt, re.M):
        NAMES[int(m.group(1))] = (m.group(2).strip(), int(m.group(3)), int(m.group(4)))
    ev = []
    for m in re.finditer(r'^(?:P (\d+) (begin|end)(?: \(turn (\d+)\))?(?: ([\d.]+))? @([\d.]+)|GAP ([\d.]+) @([\d.]+)|(ENDTURN: End Turn pressed in turn (\d+) @([\d.]+)))', txt, re.M):
        if m.group(1):
            ev.append((float(m.group(5)), 'P', int(m.group(1)), m.group(2), m.group(3), m.group(4)))
        elif m.group(6):
            ev.append((float(m.group(7)), 'GAP', float(m.group(6))))
        else:
            ev.append((float(m.group(10)), 'PRESS', int(m.group(9))))
    begins = [(e[0], e[2], int(e[4])) for e in ev if e[1] == 'P' and e[3] == 'begin']
    ends = dict(((e[2], round(e[0], 2)), float(e[5])) for e in ev if e[1] == 'P' and e[3] == 'end')
    doturn = {}
    for e in ev:
        if e[1] == 'P' and e[3] == 'end':
            # match to the latest begin of that player
            b = [x for x in begins if x[1] == e[2] and x[0] <= e[0]]
            if b:
                doturn[(b[-1][2], e[2])] = float(e[5])
    gaps = [(e[0], e[2]) for e in ev if e[1] == 'GAP']
    press = dict((e[2], e[0]) for e in ev if e[1] == 'PRESS')
    turns = sorted(set(b[2] for b in begins))
    for turn in turns:
        tb = [b for b in begins if b[2] == turn]
        if len(tb) < 5:
            continue
        print('--- game turn %d' % turn)
        rows = []
        for k, (t, pl, _) in enumerate(tb):
            idx = begins.index((t, pl, turn))
            nxt = begins[idx + 1][0] if idx + 1 < len(begins) else None
            span = (nxt - t) if nxt else None
            g = sum(x[1] for x in gaps if nxt and t < x[0] <= nxt)
            rows.append((pl, t, span, doturn.get((turn, pl)), g))
        ai = [r for r in rows if 0 < r[0] < 40 and r[2] is not None]
        if ai:
            print('  %-28s %2d players   total %6.2f s   of it turn processing %5.2f s' % (
                'AI civilizations', len(ai), sum(r[2] for r in ai), sum(r[3] or 0 for r in ai)))
            slow = sorted(ai, key=lambda r: -r[2])[:3]
            print('     slowest: ' + ', '.join('%s %.2f s' % (NAMES.get(r[0], ('?',))[0], r[2]) for r in slow))
        for r in rows:
            if r[0] >= 40 and r[2] is not None:
                nm = NAMES.get(r[0], ('?', 0, 0))
                print('  %-28s %4d units     total %6.2f s   of it turn processing %5.2f s' % (
                    'player %d %s' % (r[0], nm[0][:16]), nm[2], r[2], r[3] or 0))
        me = [r for r in rows if r[0] == 0]
        first_ai = min(r[1] for r in rows if r[0] != 0)
        print('  first AI turn starts @%.2f' % first_ai)
        for r in me:
            print('  own turn processing starts @%.2f (doTurn %.2f s)' % (r[1], r[3] or 0))
    # the wait after each End Turn press: from the press to the last stall that follows the human's turn start
    for turn, t in sorted(press.items()):
        nb = [b for b in begins if b[1] == 0 and b[0] > t]
        if not nb:
            continue
        t0 = nb[0][0]
        stall = [x for x in gaps if t0 <= x[0] <= t0 + 6]
        back = max([x[0] for x in stall] + [t0])
        ai_start = min([b[0] for b in begins if b[0] > t and b[1] != 0] + [t0])
        print('End Turn pressed in turn %d @%.2f: AI phase starts @%.2f, own turn starts @%.2f, game responds again about @%.2f -> wait %.1f s (AI phase %.1f s, own new-turn part %.1f s)' % (
            turn, t, ai_start, t0, back, back - t, t0 - ai_start, back - t0))


if __name__ == '__main__':
    main(sys.argv[1])
