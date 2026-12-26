# -*- coding: ascii -*-
"""Read-only look-ups used while designing batch VA. Prints to stdout.

    python lookup_va.py rev          Rev tags, flavours and WeLoveTheKing of the live civics of the seven VA categories
    python lookup_va.py spec         live specialists with their yields / commerce / properties
    python lookup_va.py b TYPE ...   dump building entries (first definition)
    python lookup_va.py c TYPE ...   dump civic entries
    python lookup_va.py shape TAG    one live civic element using TAG, printed raw
    python lookup_va.py types KIND   all live Types of a kind (unitcombat, property, specialist ...)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_va as L
from lxml import etree

OPTIONS = ['CIVICOPTION_GOVERNMENT', 'CIVICOPTION_RULE', 'CIVICOPTION_POWER', 'CIVICOPTION_MILITARY', 'CIVICOPTION_RELIGION',
           'CIVICOPTION_SOCIETY', 'CIVICOPTION_HZ_JUSTICE']


def dump(e):
    s = etree.tostring(e, pretty_print=True).decode('ascii', 'replace')
    return s.replace(' xmlns="x-schema:CIV4CivicsSchema.xml"', '')


def main(a):
    live = L.Live()
    if a[0] == 'rev':
        tree = L.tree_r8()
        tx = live.texts()
        for opt in OPTIONS:
            print('==', opt)
            rows = []
            for t, (e, f) in live.infos('civic').items():
                if L.kidtxt(e, 'CivicOptionType') != opt:
                    continue
                tech = L.kidtxt(e, 'TechPrereq', 'NONE') or 'NONE'
                td = tree.get(tech)
                x = td['x'] if td else -1
                rev = []
                for c in e:
                    n = L.ln(c)
                    if n and (n.startswith('iRev') or n.startswith('bCan') or n == 'bCommunism' or n == 'bFreeSpeech'):
                        rev.append('%s %s' % (n, (c.text or '').strip()))
                fl = []
                fe = L.kid(e, 'Flavors')
                if fe is not None:
                    for f_ in fe:
                        if L.ln(f_) == 'Flavor':
                            fl.append('%s %s' % (L.kidtxt(f_, 'FlavorType', '').replace('FLAVOR_', ''), L.kidtxt(f_, 'iFlavor', '')))
                wl = L.kidtxt(e, 'WeLoveTheKing', '')
                rows.append((x, '%-4s %-28s rev[%s] fl[%s] %s' % (x, t, ', '.join(rev), ', '.join(fl),
                                                                ('WLTK %s = %s' % (wl, tx.get(wl, '?'))) if wl else '')))
            for x, s in sorted(rows):
                print(s)
    elif a[0] == 'spec':
        for t, (e, f) in sorted(live.infos('specialist').items()):
            y = L.kid(e, 'Yields')
            c = L.kid(e, 'Commerces')
            ys = '/'.join((x.text or '0').strip() for x in y if L.ln(x)) if y is not None else ''
            cs = '/'.join((x.text or '0').strip() for x in c if L.ln(x)) if c is not None else ''
            props = []
            pm = L.kid(e, 'PropertyManipulators')
            if pm is not None:
                for ps in pm:
                    if L.ln(ps):
                        props.append('%s %s' % (L.kidtxt(ps, 'PropertyType', ''), L.kidtxt(ps, 'iAmountPerTurn', '')))
            print('%-36s Y %-8s C %-10s %s  %s' % (t, ys, cs, '; '.join(props), os.path.basename(f)))
    elif a[0] == 'b':
        for t in a[1:]:
            e, f = live.infos('building')[t]
            print('#', f)
            print(dump(e))
    elif a[0] == 'c':
        for t in a[1:]:
            e, f = live.infos('civic')[t]
            print('#', f)
            print(dump(e))
    elif a[0] == 'shape':
        for t, (e, f) in live.infos('civic').items():
            el = L.kid(e, a[1])
            if el is not None:
                print('#', t, f)
                print(dump(el))
                break
    elif a[0] == 'types':
        for t in sorted(live.types(a[1])):
            print(t)


if __name__ == '__main__':
    main(sys.argv[1:])
