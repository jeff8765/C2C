# -*- coding: utf-8 -*-
"""Search names_existing_r7.tsv:  python look.py <regex> [<regex> ...]   (case-insensitive, matched against the display
name and the Type; kinds that are only noise for a building author are skipped unless --all)."""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
P = os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv')
SKIP = set(['event', 'eventtrigger-title', 'promotion', 'unitcombat', 'goody', 'mission', 'concept', 'control',
            'gameoption', 'category', 'promotionline', 'trait', 'memory', 'denial', 'interfacemode', 'playeroption',
            'outcome', 'heritage', 'concept-basic', 'espionagemission'])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    allk = '--all' in sys.argv
    pats = [re.compile(a, re.I) for a in args]
    with io.open(P, encoding='utf-8') as f:
        head = next(f).rstrip('\n').split('\t')
        for line in f:
            p = line.rstrip('\n').split('\t')
            p += [''] * (len(head) - len(p))
            kind, typ, name = p[0], p[1], p[2]
            if not allk and kind in SKIP:
                continue
            if any(r.search(name) or r.search(typ) for r in pats):
                sys.stdout.write('%-16s %-52s %-44s %-3s %-12s %s\n' % (kind, typ, name.encode('ascii', 'replace').decode(), p[4], p[5], p[6]))


if __name__ == '__main__':
    main()
