# -*- coding: utf-8 -*-
"""Round 8 batch WA: extract the donor animals' models (read-only from the game) into out/hz_r8_wa_donors/<art def>/
and print what each model names inside (textures, KFM's model name), plus each texture's DDS header.

    python scenes/hz_r8_wa_donors.py [ART_DEF_UNIT_X ...]     (default: all donors of art_WA.tsv's reskin rows)
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r8_gfx_animals_common as C   # noqa: E402

SNAP = os.path.join(C.HZ, 'staging', 'WA', '_work', 'donors_wa.snapshot')
TSV = os.path.join(C.HZ, 'staging', 'WA', 'art_WA.tsv')
EXTRA = {'ART_DEF_UNIT_JAGUAR'}      # the live re-skin precedent (a panther copy using the panther's KFM)


def donor_defs():
    out = {}
    for e in ET.parse(SNAP).getroot().iter('UnitArtInfo'):
        out[e.findtext('Type')] = e
    return out


def wanted():
    rows = [l.rstrip('\n').split('\t') for l in open(TSV, encoding='utf-8')][1:]
    return [r[2] for r in rows if len(r) > 2 and r[1] == 'reskin']


def kfm_strings(raw):
    return sorted(set(m.decode('latin1') for m in re.findall(rb'[\x20-\x7e]{3,200}', raw)
                      if re.search(rb'\.(nif|kf)$', m, re.I)))


def main(names):
    defs = donor_defs()
    for t in names:
        e = defs[t]
        d = os.path.join(C.DONORS, t)
        os.makedirs(d, exist_ok=True)
        print('==', t, 'fScale', e.findtext('fScale'))
        seen = set()
        for tag in ('NIF', 'SHADERNIF', 'KFM'):
            rel = (e.findtext(tag) or '').strip()
            if not rel or rel.lower() in seen:
                continue
            seen.add(rel.lower())
            dst = os.path.join(d, rel.replace('\\', '/').split('/')[-1])
            kind = C.extract(rel, dst)
            print('  %-9s %-60s %-12s %7d bytes' % (tag, rel, kind, os.path.getsize(dst)))
            if dst.lower().endswith('.nif'):
                try:
                    texs = C.nif_textures(dst)
                except Exception as x:            # noqa: BLE001
                    print('     cannot read: %r' % x)
                    continue
                for i, nm, ext in texs:
                    base = nm.replace('\\', '/').split('/')[-1]
                    src_dir = rel.replace('\\', '/').rsplit('/', 1)[0]
                    trel = src_dir + '/' + base
                    w = C.where(trel)
                    line = '     tex block %d %r external %d -> %s' % (i, nm, ext, w[0] if w else 'NOT FOUND in model folder')
                    if w and trel.lower() not in seen:
                        seen.add(trel.lower())
                        tdst = os.path.join(d, base)
                        C.extract(trel, tdst)
                        h = C.dds_header(tdst)
                        line += '  %dx%d %s mips %d' % (h['w'], h['h'], h['fmt'], h['mips'])
                    print(line)
            elif dst.lower().endswith('.kfm'):
                print('     names: %s' % ', '.join(kfm_strings(open(dst, 'rb').read())[:30]))


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(set(wanted()) | EXTRA)
    main(names)
