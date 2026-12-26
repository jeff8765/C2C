# -*- coding: utf-8 -*-
"""Print name, technology and Civilopedia / Strategy text of LIVE buildings or units:  python pedia.py TYPE [TYPE ...]"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M  # noqa: E402


def main():
    m = M.build()
    for t in sys.argv[1:]:
        e = m.buildings.get(t)
        if e is None:
            units = getattr(m, 'units', {})
            e = units.get(t) if units else None
        if e is None:
            print('## %s: not found' % t)
            continue
        out = ['## %s | %s | %s' % (t, M.english(m, M.txt(e.tags.get('Description'))) or '?',
                                    M.txt(e.tags.get('PrereqTech')) if 'PrereqTech' in e.tags else '-')]
        for tag in ('Civilopedia', 'Strategy', 'Help'):
            if tag in e.tags:
                s = M.english(m, M.txt(e.tags.get(tag)))
                if s:
                    out.append('   %s: %s' % (tag, s))
        sys.stdout.write(('\n'.join(out) + '\n\n').encode('ascii', 'replace').decode())


if __name__ == '__main__':
    main()
