# -*- coding: ascii -*-
"""Which filter of the map's resource display shows which resource?  (2026-11-20, read only)

The resource display (the big icons) has the options All / Strategic / Luxury / Production / Growth / Misc /
Unclaimed / Can claim (CvPlayer::getResourceLayerColors).  This lists, from the XML, every resource with its class and
the class filters that show it - and the ones no class filter shows.

    python bonus_filter_groups.py [--all]
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, '..', '..', 'Assets'))


def tag(block, name, default=None):
    m = re.search(r'<%s>([^<]*)</%s>' % (name, name), block)
    return m.group(1).strip() if m else default


def main():
    bon = {}
    order = []
    for base, dirs, files in os.walk(ASSETS):
        for f in sorted(files):
            if not f.lower().endswith('.xml') or f.endswith('.bak'):
                continue
            p = os.path.join(base, f)
            raw = io.open(p, encoding='latin-1').read()
            if '<BonusInfo>' not in raw:
                continue
            raw = re.sub(r'<!--.*?-->', '', raw, flags=re.S)
            for b in raw.split('<BonusInfo>')[1:]:
                b = b.split('</BonusInfo>')[0]
                t = tag(b, 'Type')
                if not t:
                    continue
                d = bon.setdefault(t, {'files': []})
                if t not in order:
                    order.append(t)
                d['files'].append(os.path.relpath(p, ASSETS))
                for k in ('BonusClassType', 'iHealth', 'iHappiness', 'iPlacementOrder', 'iConstAppearance', 'TechReveal'):
                    v = tag(b, k)
                    if v is not None:
                        d[k] = v
    rows = []
    for t in order:
        d = bon[t]
        cls = d.get('BonusClassType', 'NONE')
        hp = int(d.get('iHappiness', 0) or 0)
        he = int(d.get('iHealth', 0) or 0)
        groups = []
        if cls == 'BONUSCLASS_STRATEGIC':
            groups.append('Strategic')
        if (hp > 0 and he < 1) or cls == 'BONUSCLASS_LUXURY':
            groups.append('Luxury')
        if cls == 'BONUSCLASS_PRODUCTION':
            groups.append('Production')
        if (he > 0 and hp < 1) or cls in ('BONUSCLASS_CROP', 'BONUSCLASS_LIVESTOCK', 'BONUSCLASS_SEAFOOD'):
            groups.append('Growth')
        if cls == 'BONUSCLASS_MISC':
            groups.append('Misc')
        on_map = int(d.get('iPlacementOrder', -1) or -1) >= 0 or int(d.get('iConstAppearance', 0) or 0) > 0
        rows.append((t, cls, he, hp, groups, on_map, d['files'][0]))
    none = [r for r in rows if not r[4]]
    print('%d resources; %d are shown by no class filter (only by All / Unclaimed / Can claim)' % (len(rows), len(none)))
    by_cls = {}
    for r in rows:
        k = (r[1], bool(r[4]))
        by_cls[k] = by_cls.get(k, 0) + 1
    for (cls, ok), n in sorted(by_cls.items()):
        print('  %-26s %s %d' % (cls, 'in a filter ' if ok else 'in NO filter', n))
    print()
    print('placed on maps and in no class filter:')
    for r in none:
        if r[5]:
            print('  %-34s %-24s health %d happy %d   %s' % (r[0], r[1], r[2], r[3], r[6]))
    if '--all' in sys.argv:
        print()
        for r in rows:
            print('%-34s %-24s %-22s map=%d' % (r[0], r[1], ','.join(r[4]) or '-', r[5]))


if __name__ == '__main__':
    main()
