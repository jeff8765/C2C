# -*- coding: ascii -*-
"""Read-only helper of batch FM: for each FM plan technology print its Civilopedia text (game text) and the
technologies of its column with what they unlock (tech_density_r17.tsv).  python -B techinfo.py [TECH ...]"""
import csv, glob, io, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MOD = os.path.normpath(os.path.join(R17, '..', '..', '..'))
RES = os.path.join(R17, 'research')


def rows(p):
    with io.open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def texts(keys):
    out = {}
    for p in glob.glob(os.path.join(MOD, 'Assets', '**', '*GameText*.xml'), recursive=True) + \
            glob.glob(os.path.join(MOD, 'Assets', '**', '*CIV4GameText*.xml'), recursive=True):
        try:
            root = ET.parse(p).getroot()
        except Exception:
            continue
        for t in root.iter():
            if t.tag.split('}')[-1] != 'TEXT':
                continue
            tag = eng = None
            for c in t:
                n = c.tag.split('}')[-1]
                if n == 'Tag':
                    tag = (c.text or '').strip()
                elif n == 'English':
                    eng = ''.join(c.itertext()) if len(c) == 0 else (c.find('.//{*}Text').text if c.find('.//{*}Text') is not None else ''.join(c.itertext()))
            if tag in keys and tag not in out:
                out[tag] = eng
    return out


def main():
    plan = [r for r in rows(os.path.join(RES, 'thin_techs_r17.tsv')) if r['batch'] == 'FM']
    dens = rows(os.path.join(RES, 'tech_density_r17.tsv'))
    want = sys.argv[1:] or [r['tech'] for r in plan]
    keys = set()
    for t in want:
        keys.add('TXT_KEY_' + t + '_PEDIA')
        keys.add('TXT_KEY_' + t + '_QUOTE')
    tx = texts(keys)
    for t in want:
        r = next(x for x in dens if x['tech'] == t)
        print('=' * 100)
        print('%s  %s  col %s row %s  need %s  has [%s] weak [%s] special [%s] units [%s]' % (
            t, r['name'], r['col'], r['row'], r['need'], r['has'], r['weak'], r['special'], r['units']))
        ped = tx.get('TXT_KEY_' + t + '_PEDIA') or ''
        ped = re.sub(r'\[[^\]]*\]', ' ', ped)
        print('PEDIA:', re.sub(r'\s+', ' ', ped)[:1400])
        print('-- column %s:' % r['col'])
        for x in dens:
            if x['col'] == r['col'] and x['tech'] != t:
                print('   %-34s %-28s n=%s has [%s]' % (x['tech'], x['name'], x['count_now'], x['has'][:150]))


main()
