# -*- coding: utf-8 -*-
"""Round 13 (tools, 2026-12-05): does every staged round-13 picture reach the game, and does every picture path the XML
names come from a request row? Read only.

    python tools/r13proof/art_wiring_r13.py [DT FD YA]

Rules (round 12's KB / KE convention, which build_art.py pack writes):
  icon of a building id hz_<x>     -> BUILDING_HZ_<X> has <ArtDefineTag>ART_DEF_BUILDING_HZ_<X>; pack writes that define
                                       (unless the batch defines it itself: DT's markers, build_art.own_building_defines)
                                       with <Button>Art/Interface/Buttons/Horizons/hz_<x>.dds
  splash of hz_<x>                 -> the building's <MovieDefineTag> is ART_DEF_MOVIE_HZ_<X> (pack writes the movie define)
  event hz_<x>                     -> some <EventArt>Art/Event_Images/Horizons/hz_<x>.dds</EventArt> in the batch
  any Art/.../Horizons/<f>.dds the batch's XML names (Button, EventArt) -> an id of a request table (or a file of the game)
"""
import csv, glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(HERE))
MOD = os.path.dirname(HZ)


def blank(s):
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


def rows(b):
    p = os.path.join(HZ, 'staging', b, 'art_%s.tsv' % b)
    if not os.path.isfile(p):
        return []
    with open(p, encoding='utf-8-sig', newline='') as f:
        return [r for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE) if (r.get('id') or '').strip()]


def all_ids():
    out = {}
    for p in glob.glob(os.path.join(HZ, 'staging', '*', 'art_*.tsv')):
        b = os.path.basename(os.path.dirname(p))
        for r in rows(b):
            out.setdefault(r['id'].strip().lower(), set()).add(r['kind'].strip().lower())
    return out


def main(batches):
    ids = all_ids()
    bad = 0
    for b in batches:
        xml = ''
        for p in glob.glob(os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', '*.xml')):
            xml += blank(open(p, encoding='utf-8', errors='replace').read())
        own = set(re.findall(r'<Type>(ART_DEF_BUILDING_[A-Z0-9_]+)</Type>', xml))
        blds = dict((m.group(1), m.group(0)) for m in re.finditer(r'<BuildingInfo>.*?<Type>(BUILDING_[A-Z0-9_]+)</Type>.*?</BuildingInfo>', xml, re.S))
        req = {}
        for r in rows(b):
            req.setdefault(r['id'].strip().lower(), set()).add(r['kind'].strip().lower())
        n = 0
        for k, kinds in sorted(req.items()):
            t = 'BUILDING_' + k.upper()
            if t in blds:
                e = blds[t]
                if 'icon' in kinds and '<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t not in e:
                    print('BAD %s %s: icon requested, but its ArtDefineTag is not ART_DEF_%s' % (b, k, t)); bad += 1
                if 'splash' in kinds and '<MovieDefineTag>ART_DEF_MOVIE_%s</MovieDefineTag>' % t[len('BUILDING_'):] not in e:
                    print('BAD %s %s: splash requested, but its MovieDefineTag is not ART_DEF_MOVIE_%s' % (b, k, t[len('BUILDING_'):])); bad += 1
                n += 1
            if 'event' in kinds and 'Art/Event_Images/Horizons/%s.dds' % k not in xml:
                print('BAD %s %s: event picture requested, but no <EventArt> of the batch names it' % (b, k)); bad += 1
        for t, e in sorted(blds.items()):
            at = re.search(r'<ArtDefineTag>([^<]+)</ArtDefineTag>', e)
            if at and at.group(1) not in own and t.lower()[len('building_'):] not in req and t.startswith('BUILDING_HZ_'):
                print('BAD %s %s: ArtDefineTag %s - no icon row for %s and no own define' % (b, t, at.group(1), t.lower()[len('building_'):])); bad += 1
        for path in sorted(set(re.findall(r'(Art/(?:Interface/Buttons|Event_Images|Movies)/Horizons/([A-Za-z0-9_]+)\.dds)', xml))):
            if path[1].lower() not in ids and not os.path.isfile(os.path.join(MOD, 'Assets', *path[0].split('/'))):
                print('BAD %s names %s: no request row makes it and the game has no such file' % (b, path[0])); bad += 1
        print('%s: %d request ids (%d buildings), %d own building art defines - checked' % (b, len(req), n, len(own)))
    print('RESULT: %d problems' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main([a.upper() for a in sys.argv[1:]] or ['DT', 'FD', 'YA']))
