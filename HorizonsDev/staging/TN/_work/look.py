# -*- coding: ascii -*-
"""Search content\\r7\\names_existing_r7.tsv by Type or display name (not by the era column).

    python look.py <regex> [<regex> ...] [--kind building,unit,...] [--all]

Without --all the noisy kinds (events, promotions, great-person names ...) are left out.
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
P = os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv')
NOISY = set('event promotion unitcombat eventtrigger-title trait memory outcome mission promotionline control '
            'gameoption denial interfacemode playeroption'.split())


def main(argv):
    pats = [a for a in argv if not a.startswith('--')]
    kinds = None
    show_all = '--all' in argv
    for a in argv:
        if a.startswith('--kind='):
            kinds = set(a[7:].split(','))
    rx = [re.compile(p, re.I) for p in pats]
    with io.open(P, encoding='utf-8') as f:
        next(f)
        for line in f:
            parts = line.rstrip('\n').split('\t')
            while len(parts) < 7:
                parts.append('')
            kind, typ, name = parts[0], parts[1], parts[2]
            if kinds is not None:
                if kind not in kinds:
                    continue
            elif not show_all and (kind in NOISY or kind == 'greatperson-name'):
                continue
            if any(r.search(typ) or r.search(name) for r in rx):
                print('%-18s %-52s %-44s %-6s %-12s %s' % (kind, typ, name, parts[4], parts[5], parts[6]))


if __name__ == '__main__':
    main(sys.argv[1:])
