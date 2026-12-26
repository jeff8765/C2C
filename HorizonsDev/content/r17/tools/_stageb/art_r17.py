"""Round 17 Stage B (r17-tools, 2026-12-19): the art tables against the XML, and the art completeness of the masters.
Read only (writes nothing but its report on stdout).

    python -B art_r17.py xref [--staging <root>]     every building's ArtDefineTag defined in its batch's own
                                                     *_CIV4ArtDefines_Building.xml with the button
                                                     Art/Interface/Buttons/Horizons/<id>.dds and an icon row; every
                                                     wonder (WW and NW, decision 16) has MovieDefineTag
                                                     ART_DEF_MOVIE_HZ_<X> (the name art/build_art.movie_define gives
                                                     its splash) and a splash row; no table row without a building;
                                                     no art define / movie define / button id already live or in
                                                     another batch
    python -B art_r17.py masters [--staging <root>]  every icon / splash the tables ask for has a master
                                                     HZ/art/out/r17_<b>/<mode>/<id>.png of the right size (64 x 64,
                                                     720 x 480); lists the missing ids per batch
exit 0 when clean.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..', '..'))
HZ = os.path.normpath(os.path.join(R17, '..', '..'))
MOD = os.path.dirname(HZ)
CODES = ['FP', 'FQ', 'FH', 'FL', 'FM', 'FR', 'FI', 'FT', 'FU', 'FO', 'FS']
STAGING = sys.argv[sys.argv.index('--staging') + 1] if '--staging' in sys.argv else os.path.join(R17, 'staging')
SIZE = {'icon': (64, 64), 'splash': (720, 480)}


def ln(t):
    return t.split('}')[-1] if isinstance(t, str) else ''


def buildings(b):
    out = []
    for p in glob.glob(os.path.join(STAGING, b, 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
        for el in ET.parse(p).getroot().iter():
            if ln(el.tag) == 'BuildingInfo':
                k = dict((ln(c.tag), (c.text or '').strip()) for c in el)
                cls = 'WW' if k.get('iMaxGlobalInstances') == '1' else ('NW' if k.get('iMaxPlayerInstances') == '1' else 'REG')
                out.append((k.get('Type', ''), cls, k.get('ArtDefineTag', ''), k.get('MovieDefineTag', '')))
    return out


def art_defines(b):
    out = {}
    for p in glob.glob(os.path.join(STAGING, b, 'Modules', 'Horizons', '*_CIV4ArtDefines_Building.xml')):
        for el in ET.parse(p).getroot().iter():
            if ln(el.tag) == 'BuildingArtInfo':
                k = dict((ln(c.tag), (c.text or '').strip()) for c in el)
                out[k.get('Type', '')] = k.get('Button', '')
    return out


def table(b):
    p = os.path.join(STAGING, b, '_work', 'art_%s.tsv' % b)
    if not os.path.isfile(p):
        p = os.path.join(STAGING, b, 'art_%s.tsv' % b)
    rows = {}
    for line in open(p, encoding='utf-8-sig'):
        parts = line.rstrip('\r\n').split('\t')
        if not parts[0].strip() or parts[0].lower() == 'id':
            continue
        rows.setdefault(parts[0].strip().lower(), set()).add(parts[1].strip().lower() if len(parts) > 1 else '')
    return rows


def live_names():
    """ART_DEF_* Types and button / movie file stems already in the live game (Assets, all xml)."""
    types, stems = set(), set()
    for dp, dns, fns in os.walk(os.path.join(MOD, 'Assets')):
        for f in fns:
            if 'artdefines' in f.lower() and f.lower().endswith('.xml'):
                t = open(os.path.join(dp, f), encoding='latin-1').read()
                types |= set(re.findall(r'<Type>\s*(ART_DEF_[A-Z0-9_]+)\s*</Type>', t))
                stems |= set(s.lower() for s in re.findall(r'Horizons/(hz_[A-Za-z0-9_]+)\.dds', t))
    return types, stems


def xref():
    probs, n = [], 0
    ltypes, lstems = live_names()
    seen = {}
    for b in CODES:
        bl, ad, tb = buildings(b), art_defines(b), table(b)
        types = set(t for t, _c, _a, _m in bl)
        for t, cls, adt, mdt in bl:
            n += 1
            x = t[len('BUILDING_'):]
            i = x.lower()
            if adt != 'ART_DEF_' + t:
                probs.append('%s %s: ArtDefineTag %r, not ART_DEF_%s' % (b, t, adt, t))
            if adt not in ad:
                probs.append('%s %s: %s is not in the batch\'s own art define file' % (b, t, adt))
            elif ad[adt] != 'Art/Interface/Buttons/Horizons/%s.dds' % i:
                probs.append('%s %s: button %r, not Art/Interface/Buttons/Horizons/%s.dds' % (b, t, ad[adt], i))
            if 'icon' not in tb.get(i, ()):
                probs.append('%s %s: no icon row %s in art_%s.tsv' % (b, t, i, b))
            if cls in ('WW', 'NW'):
                want = 'ART_DEF_MOVIE_HZ_' + re.sub(r'^HZ_', '', x)
                if mdt != want:
                    probs.append('%s %s (%s): MovieDefineTag %r, not %s' % (b, t, cls, mdt, want))
                if 'splash' not in tb.get(i, ()):
                    probs.append('%s %s (%s): no splash row %s in art_%s.tsv' % (b, t, cls, i, b))
                if want in ltypes:
                    probs.append('%s %s: movie define %s is already live' % (b, t, want))
            elif mdt:
                probs.append('%s %s (REG): carries MovieDefineTag %s' % (b, t, mdt))
            if 'splash' in tb.get(i, ()) and cls == 'REG':
                probs.append('%s %s (REG): has a splash row' % (b, t))
            if adt in ltypes:
                probs.append('%s %s: art define %s is already live' % (b, t, adt))
            if i in lstems:
                probs.append('%s %s: button / movie stem %s is already live' % (b, t, i))
            if i in seen:
                probs.append('%s %s: id %s also in batch %s' % (b, t, i, seen[i]))
            seen[i] = b
        for a in ad:
            if a[len('ART_DEF_'):] not in types:
                probs.append('%s: art define %s names no building of the batch' % (b, a))
        for i, ks in tb.items():
            if ('BUILDING_' + i.upper()) not in types:
                probs.append('%s: table row %s (%s) names no building of the batch' % (b, i, ','.join(sorted(ks))))
            if ks - {'icon', 'splash'}:
                probs.append('%s: table row %s asks for %s' % (b, i, ','.join(sorted(ks - {'icon', 'splash'}))))
        print('%s: %d buildings (%d wonders), %d art defines, %d table ids (%d splash)'
              % (b, len(bl), sum(1 for x in bl if x[1] != 'REG'), len(ad), len(tb), sum(1 for k in tb.values() if 'splash' in k)))
    for p in probs:
        print('PROBLEM ' + p)
    print('XREF: %d buildings, %d problem(s); %d live art defines / %d live Horizons stems compared'
          % (n, len(probs), len(ltypes), len(lstems)))
    return 1 if probs else 0


def masters():
    from PIL import Image
    miss, bad, n = {}, [], 0
    for b in CODES:
        out = os.path.join(HZ, 'art', 'out', 'r17_' + b.lower())
        for i, ks in sorted(table(b).items()):
            for mode in sorted(ks & set(SIZE)):
                n += 1
                p = os.path.join(out, mode, i + '.png')
                if not os.path.isfile(p):
                    miss.setdefault(b, []).append('%s:%s' % (mode, i))
                    continue
                sz = Image.open(p).size
                if sz != SIZE[mode]:
                    bad.append('%s %s:%s is %s' % (b, mode, i, sz))
    for b in CODES:
        if b in miss:
            print('MISSING %s (%d): %s' % (b, len(miss[b]), ' '.join(miss[b])))
    for x in bad:
        print('BAD SIZE ' + x)
    m = sum(len(v) for v in miss.values())
    print('MASTERS: %d asked, %d present, %d missing (%s), %d of a wrong size'
          % (n, n - m - len(bad), m, ' '.join('%s %d' % (b, len(miss[b])) for b in CODES if b in miss) or '-', len(bad)))
    return 1 if (m or bad) else 0


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'xref':
        sys.exit(xref())
    if cmd == 'masters':
        sys.exit(masters())
    print(__doc__)
