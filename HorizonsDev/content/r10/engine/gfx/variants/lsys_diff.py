# -*- coding: ascii -*-
"""Offline comparison of plot-art files (read only): which constructs does a file have that the files known to load
do not?  python -I lsys_diff.py <name>=<file> ...   (the first files are the references that load)."""
import io, re, sys, collections


def blank(t):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), t, flags=re.S)


def stats(path):
    raw = blank(io.open(path, encoding='latin-1').read())
    s = collections.OrderedDict()
    s['bytes'] = len(raw)
    s['lines'] = raw.count('\n')
    s['LNode'] = len(re.findall(r'<LNode ', raw))
    s['LProduction'] = len(re.findall(r'<LProduction ', raw))
    s['PLOT_ROOT prods'] = len(re.findall(r'<LProduction From="PLOT_ROOT"', raw))
    s['ArtRef'] = len(re.findall(r'<ArtRef ', raw))
    s['To'] = len(re.findall(r'<To ', raw))
    names = re.findall(r'<LNode Name="([^"]*)"', raw)
    s['dup LNode names'] = len(names) - len(set(names))
    s['max LNode name len'] = max(len(n) for n in names)
    pn = re.findall(r'<LProduction [^>]*Name="([^"]*)"', raw)
    c = collections.Counter(pn)
    s['named prods'] = len(pn)
    s['prod names used >1'] = sum(1 for k, v in c.items() if v > 1)
    s['max prod name len'] = max(len(n) for n in pn) if pn else 0
    attrs = re.findall(r'<Attribute Class="([^"]*)">([^<]*)</Attribute>', raw)
    s['max attr value len'] = max(len(v) for k, v in attrs)
    s['max Improvement attr len'] = max([len(v) for k, v in attrs if k == 'Improvement'] or [0])
    s['max Improvement attr items'] = max([len(v.split(',')) for k, v in attrs if k == 'Improvement'] or [0])
    s['max scalar len'] = max([len(v) for k, v in attrs if k == 'Scalar'] or [0])
    s['RegionTest 0NW'] = sum(1 for k, v in attrs if k == 'RegionTest' and v == '0NW')
    s['RegionTest values'] = ','.join(sorted(set(v for k, v in attrs if k == 'RegionTest')))
    nifs = [v[4:] for k, v in attrs if k == 'Scalar' and v.startswith('NIF:')]
    kfms = [v[4:] for k, v in attrs if k == 'Scalar' and v.startswith('KFM:')]
    s['NIF refs'] = len(nifs)
    s['NIF with space'] = sum(1 for n in nifs if ' ' in n)
    s['KFM refs'] = len(kfms)
    s['max NIF len'] = max(len(n) for n in nifs)
    s['NIF dirs Art/Terrain/Horizons'] = sum(1 for n in nifs if n.startswith('Art/Terrain/Horizons'))
    s['ArtRef per LNode max'] = max(len(re.findall(r'<ArtRef ', b)) for b in re.findall(r'<LNode .*?</LNode>', raw, re.S))
    s['To per prod max'] = max(len(re.findall(r'<To ', b)) for b in re.findall(r'<LProduction .*?</LProduction>', raw, re.S))
    s['Scale elems'] = len(re.findall(r'<Scale>', raw))
    s['Rotate elems'] = len(re.findall(r'<Rotate>', raw))
    s['Translate decimals'] = len(re.findall(r'<Translate>[^<]*\.[^<]*</Translate>', raw))
    s['Era attrs'] = sum(1 for k, v in attrs if k == 'Era')
    s['empty elements'] = len(re.findall(r'<(\w+)\s*/>', raw)) + len(re.findall(r'<(\w+)[^>]*></\1>', raw))
    s['non-ascii'] = sum(1 for ch in raw if ord(ch) > 127)
    s['tabs-only lines'] = 0
    return s, set(nifs), set(kfms), attrs


def main():
    files = [a.split('=', 1) for a in sys.argv[1:]]
    res = [(n, stats(p)) for n, p in files]
    keys = list(res[0][1][0].keys())
    print('%-30s' % 'measure' + ''.join('%22s' % n for n, r in res))
    for k in keys:
        print('%-30s' % k + ''.join('%22s' % str(r[0][k])[:21] for n, r in res))
    ref_nifs = set()
    for n, r in res[:-1]:
        ref_nifs |= r[1]
    print('\nNIF paths only in %s (not in the references):' % res[-1][0])
    for x in sorted(res[-1][1][1] - ref_nifs):
        print('   ' + x)
    # long attribute values
    print('\nImprovement attributes longer than 500 chars, per file:')
    for n, r in res:
        print('   %s: %s' % (n, [len(v) for k, v in r[0 + 3] if k == 'Improvement' and len(v) > 500]))


if __name__ == '__main__':
    main()
