# -*- coding: utf-8 -*-
"""READ-ONLY (batch NV): compact dump of promotion lines / promotions.
python linedump_nv.py LINE_SUFFIX ...      (e.g. PARAMEDIC CARAVAN_GUARD)   -> each rank's effect tags
python linedump_nv.py --unit UNIT_X        -> every earnable promotion of that unit, grouped by line, with effects
"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reach_nv as R
M = R.M
from lxml import etree

SKIP = set(['Type', 'Description', 'Button', 'Sound', 'PromotionLine', 'iLinePriority', 'Help', 'LayerAnimationPath'])


def compact(e):
    out = []
    for k, el in e.tags.items():
        if k in SKIP:
            continue
        if len(el):
            s = etree.tostring(el, encoding='unicode')
            s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
            s = re.sub(r'\s+', ' ', s)
            s = re.sub(r'xmlns="[^"]*"', '', s)
            s = re.sub(r'</?%s>' % k, '', s).strip()
            s = re.sub(r'<(\w+)>', r'\1=', s)
            s = re.sub(r'</\w+>', ' ', s)
            out.append('%s{%s}' % (k, s.strip()[:220]))
        else:
            out.append('%s=%s' % (k, M.txt(el)))
    return '; '.join(out)


def name(t):
    e = R.pm.get(t) or R.lm.get(t)
    d = e.get('Description') if e else None
    return R.text.get(d, d) if d else t


def show_line(ln):
    if not ln.startswith('PROMOTIONLINE_'):
        ln = 'PROMOTIONLINE_' + ln
    le = R.lm.get(ln)
    if le is None:
        print(ln, 'missing'); return
    print('== %s "%s"  line: %s' % (ln, name(ln), compact(le)))
    ranks = sorted([t for t, e in R.pm.items() if e.get('PromotionLine') == ln], key=lambda t: int(R.pm[t].get('iLinePriority') or 0))
    for t in ranks:
        print('   %s "%s" [%s]: %s' % (t, name(t), R.pm[t].get('iLinePriority'), compact(R.pm[t])))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--unit':
        for u in a[1:]:
            ps = R.reach(u)
            print('#### %s: %d earnable' % (u, len(ps)))
            for p in sorted(ps, key=lambda p: (R.P[p]['line'], int(R.pm[p].get('iLinePriority') or 0))):
                print('  %-28s %-34s %s' % (R.P[p]['line'].replace('PROMOTIONLINE_', ''), p, compact(R.pm[p])[:400]))
    else:
        for ln in a:
            show_line(ln)
