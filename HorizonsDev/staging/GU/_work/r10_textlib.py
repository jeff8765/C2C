# -*- coding: utf-8 -*-
"""Helpers shared by gen_ge.py, gen_gu.py, gen_gk.py (round 10, r10-wr-text): paths, escaping, the GameText writer."""
import io, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))        # HorizonsDev/staging/GU/_work -> HorizonsDev
MOD = os.path.dirname(HZ)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
R10 = os.path.join(HZ, 'content', 'r10')
TEXT_HEAD = ["<?xml version='1.0' encoding='UTF-8'?>"]
TEXT_ROOT = ('<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
             'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">')
FMT = re.compile(r'%[sd]\d+(_[A-Za-z]+)?')


def die(who, msg):
    raise SystemExit('%s: %s' % (who, msg))


def rel(p):
    return os.path.relpath(p, HZ)


def clean(who, key, s, allow_args):
    """XML-safe ASCII text; a percent sign only as an engine argument of a DLL key."""
    rest = FMT.sub('', s) if allow_args else s
    if '%' in rest:
        die(who, '%s: stray percent sign in %r' % (key, s[:80]))
    if '  ' in s or s != s.strip():
        die(who, '%s: double or edge space' % key)
    for a, b in (('&', 'and'), ('<', '('), ('>', ')')):
        s = s.replace(a, b)
    return ''.join(ch if ord(ch) < 128 else '&#%d;' % ord(ch) for ch in s)


def gametext(who, comment, rows, allow_args):
    """rows = [(key, english)] -> lines of a Civ4GameText file"""
    seen = set()
    out = TEXT_HEAD + ['<!-- %s -->' % comment, TEXT_ROOT]
    for key, en in rows:
        if key in seen:
            die(who, 'key %s twice' % key)
        seen.add(key)
        out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % clean(who, key, en, allow_args),
                '\t</TEXT>']
    return out + ['</Civ4GameText>', '']


def write(path, lines):
    data = '\n'.join(lines)
    data.encode('ascii')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding='ascii', newline='').read() == data:
        print('unchanged', rel(path))
        return
    with io.open(path + '.tmp', 'w', encoding='ascii', newline='\n') as f:
        f.write(data)
    os.replace(path + '.tmp', path)
    print('wrote', rel(path))
