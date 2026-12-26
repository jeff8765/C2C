# -*- coding: ascii -*-
"""Softer Realistic Culture Spread: the two settings of engine rebuilt13 in Assets/XML/GlobalDefines.xml (2026-11-20).

    python rcs_soften.py                       show the current settings
    python rcs_soften.py percent=50 ring=1     set them (first time: backup in HorizonsDev/backups)
    python rcs_soften.py --undo                take both settings out again (= the mod's own rules)

  percent  HZ_RCS_COST_PERCENT: terrain and river cost of culture spread in percent (100 = the mod's rules, 50 = half)
  ring     HZ_RCS_CITY_RING: 1 = the four diagonal neighbours of a city get the cheap "next to the city" rate as well

Only engine rebuilt13 or later reads them (engine/apply_patches13culture.py); older engines ignore them.
Never run while the game is open (the game reads the file at start).
"""
import io, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..'))
PATH = os.path.join(MOD, 'Assets', 'XML', 'GlobalDefines.xml')
BACKUP = os.path.join(HERE, '..', 'backups', 'GlobalDefines.before-rcs-soften.xml')
MARK = '<!-- Horizons: softer Realistic Culture Spread (HorizonsDev/tools/rcs_soften.py, engine rebuilt13) -->'
ANCHOR = '\t\t<DefineName>CITY_CULTURE_DENSITY_FACTOR</DefineName>\n\t\t<iDefineIntVal>75</iDefineIntVal>\n\t</Define>\n'
RX = re.compile(r'\t<Define>\r?\n\t\t' + re.escape(MARK) + r'.*?</Define>\r?\n\t<Define>\r?\n.*?</Define>\r?\n', re.S)


def block(percent, ring, nl):
    return ('\t<Define>\n\t\t' + MARK + '\n'
            '\t\t<!-- Terrain and river cost of culture spread in percent: 100 = the mod\'s rules, 50 = half. -->\n'
            '\t\t<DefineName>HZ_RCS_COST_PERCENT</DefineName>\n\t\t<iDefineIntVal>%d</iDefineIntVal>\n\t</Define>\n'
            '\t<Define>\n'
            '\t\t<!-- 1 = the four diagonal neighbours of a city get the cheap rate of the four direct ones; 0 = the mod\'s rules. -->\n'
            '\t\t<DefineName>HZ_RCS_CITY_RING</DefineName>\n\t\t<iDefineIntVal>%d</iDefineIntVal>\n\t</Define>\n' % (percent, ring)).replace('\n', nl)


def current(raw):
    out = {}
    for k in ('HZ_RCS_COST_PERCENT', 'HZ_RCS_CITY_RING'):
        m = re.search(r'<DefineName>%s</DefineName>\s*<iDefineIntVal>(-?\d+)</iDefineIntVal>' % k, raw)
        out[k] = int(m.group(1)) if m else None
    return out


def main():
    raw = io.open(PATH, encoding='latin-1', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    args = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    cur = current(raw)
    if '--undo' in sys.argv:
        new, n = RX.subn('', raw)
        if n != 1:
            print('not set: nothing to undo')
            return
        io.open(PATH, 'w', encoding='latin-1', newline='').write(new)
        print('undone: both settings removed (the mod\'s own culture spread rules)')
        return
    if not args:
        print('HZ_RCS_COST_PERCENT = %s, HZ_RCS_CITY_RING = %s   (None = not set = 100 / 0)' % (cur['HZ_RCS_COST_PERCENT'], cur['HZ_RCS_CITY_RING']))
        return
    percent = int(args.get('percent', cur['HZ_RCS_COST_PERCENT'] if cur['HZ_RCS_COST_PERCENT'] is not None else 100))
    ring = int(args.get('ring', cur['HZ_RCS_CITY_RING'] if cur['HZ_RCS_CITY_RING'] is not None else 0))
    if not (0 <= percent <= 1000) or ring not in (0, 1):
        raise SystemExit('percent must be 0..1000, ring 0 or 1')
    if MARK in raw:
        new, n = RX.subn(lambda m: block(percent, ring, nl), raw)
        if n != 1:
            raise SystemExit('!!! the settings block is not in the expected form - nothing written')
    else:
        a = ANCHOR.replace('\n', nl)
        if raw.count(a) != 1:
            raise SystemExit('!!! anchor (CITY_CULTURE_DENSITY_FACTOR) found %d times - nothing written' % raw.count(a))
        if not os.path.exists(BACKUP):
            shutil.copy2(PATH, BACKUP)
        new = raw.replace(a, a + block(percent, ring, nl))
    io.open(PATH, 'w', encoding='latin-1', newline='').write(new)
    print('set: HZ_RCS_COST_PERCENT = %d, HZ_RCS_CITY_RING = %d' % (percent, ring))


if __name__ == '__main__':
    main()
