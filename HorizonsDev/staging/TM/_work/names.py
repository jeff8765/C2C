# -*- coding: utf-8 -*-
"""Search content\\r7\\names_existing_r7.tsv (every Type and display name of the game today).

    python names.py <regex> [<regex> ...]         rows whose display NAME or TYPE matches (case-insensitive)
    python names.py -k building <regex> ...       only rows of that kind
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
P = os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv')


def main(argv):
    kind = None
    if argv and argv[0] == '-k':
        kind = argv[1]
        argv = argv[2:]
    pats = [re.compile(a, re.I) for a in argv]
    with io.open(P, encoding='utf-8') as f:
        head = next(f)
        for line in f:
            parts = line.rstrip('\n').split('\t')
            if len(parts) < 3:
                continue
            if kind and parts[0] != kind:
                continue
            for p in pats:
                if p.search(parts[2]) or p.search(parts[1]):
                    out = '\t'.join(parts[:7]).encode('ascii', 'replace').decode('ascii')
                    print(out)
                    break


if __name__ == '__main__':
    main(sys.argv[1:])
