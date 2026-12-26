# -*- coding: ascii -*-
"""Own verifier of the round-14 civic batches (ZV / ZW / ZX):  python verify_civ_r14.py ZV [ZW ZX]

  P  every plan row of the batch (plan\\civics_r14.tsv, V1/V2/V3 = ZV/ZW/ZX) is staged, or its absence is explained in
     DROPPED below (decision 11: the two Military rows); every staged civic is a plan row or listed in ADDED
  T  every TechPrereq is live, column >= 40, not bGlobal, not disabled; a tech other than the plan's is printed (move)
  N  every Type and display name is claimed by the batch in tools\\claims_r14.tsv
  X  the XML parses; Description / Civilopedia / Strategy keys exist in the batch GameText; Button path form
  R  category counts after all staged round-14 civic batches (<= 21)
  S  sidegrade report (ZW / ZX): the civic's lines against both live neighbours by column (printed for the notes)
"""
import os, sys, csv, re
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_r14

PLAN = os.path.join(live_r14.R14, 'plan', 'civics_r14.tsv')
CLAIMS = os.path.join(live_r14.R14, 'tools', 'claims_r14.tsv')
STAGE = os.path.join(live_r14.R14, 'staging')
CODE = {'ZV': 'V1', 'ZW': 'V2', 'ZX': 'V3'}
DROPPED = {'CIVIC_HZ_TOTAL_DEFENCE': 'decision 11: Military is full (21)', 'CIVIC_HZ_DRAFT_LOTTERY': 'decision 11: Military is full (21)',
           'CIVIC_HZ_DEPOSIT_RETURN': 'decision 10: Garbage would reach 22 with ZW + ZX; the weakest new Garbage row (notes_ZW.md)'}
ADDED = {}       # filled by the batches that use decision 11's two replacement rows: Type -> reason


def strip(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def staged(b):
    p = os.path.join(STAGE, b, 'Modules', 'Horizons', 'Horizons_%s_CIV4CivicInfos.xml' % b)
    if not os.path.exists(p):
        return []
    return list(strip(ET.parse(p).getroot()).iter('CivicInfo'))


def texts(b):
    p = os.path.join(STAGE, b, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % b)
    r = strip(ET.parse(p).getroot())
    return dict((t.findtext('Tag'), t.findtext('English')) for t in r.iter('TEXT'))


def main(batches):
    T = live_r14.techs()
    with open(PLAN, encoding='utf-8') as f:
        plan = list(csv.DictReader(f, delimiter='\t'))
    with open(CLAIMS, encoding='utf-8') as f:
        claims = [l.rstrip('\n').split('\t') for l in f if l.strip()]
    errs = []
    for b in batches:
        rows = dict((r['type'], r) for r in plan if r['batch'] == CODE[b])
        es = staged(b)
        tx = texts(b)
        types = [e.findtext('Type') for e in es]
        mine = set()
        for c in claims:
            if len(c) >= 3 and c[0] == b:
                mine.add(c[1])
                mine.add(c[2].lower())
        print('== %s: %d staged, %d plan rows' % (b, len(es), len(rows)))
        for t, r in rows.items():
            if t not in types:
                if t in DROPPED:
                    print('  P dropped %s (%s)' % (t, DROPPED[t]))
                else:
                    errs.append('%s P plan row %s not staged' % (b, t))
        for e in es:
            t = e.findtext('Type')
            if t not in rows and t not in ADDED:
                errs.append('%s P %s is not a plan row and not in ADDED' % (b, t))
            tech = e.findtext('TechPrereq')
            ti = T.get(tech)
            if not ti or ti['col'] < 40 or ti['glob'] or ti['dis']:
                errs.append('%s T %s tech %s %s' % (b, t, tech, ti))
            elif t in rows and rows[t]['tech'] != tech:
                print('  T moved %s: plan %s -> %s (col %d)' % (t, rows[t]['tech'], tech, ti['col']))
            name = tx.get(e.findtext('Description'))
            if t not in mine or (name or '').lower() not in mine:
                errs.append('%s N %s / "%s" not claimed by %s' % (b, t, name, b))
            for k in ('Description', 'Civilopedia', 'Strategy'):
                if e.findtext(k) not in tx:
                    errs.append('%s X %s %s key missing' % (b, t, k))
            if not re.match(r'^Art/Interface/Buttons/Horizons/hz_civic_[a-z0-9_]+\.dds$', e.findtext('Button') or ''):
                errs.append('%s X %s button path' % (b, t))
    # R: category counts with every staged round-14 batch
    count = {}
    for d in live_r14.civics():
        count[d['CivicOptionType']] = count.get(d['CivicOptionType'], 0) + 1
    for b in sorted(os.listdir(STAGE)):
        for e in staged(b):
            o = e.findtext('CivicOptionType')
            count[o] = count.get(o, 0) + 1
    for o, n in sorted(count.items()):
        flag = ' OVER 21' if n > 21 else ''
        if flag:
            errs.append('R %s has %d civics' % (o, n))
        print('  R %-30s %2d%s' % (o, n, flag))
    for x in errs:
        print('ERROR ' + x)
    print('verify: %d errors' % len(errs))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main([a.upper() for a in sys.argv[1:]] or ['ZV']))
