# -*- coding: utf-8 -*-
"""Promotion lines: rank-1 promotion, its tech, its English name, and whether a unit qualifies (the unit's Combat or a
SubCombatType is in the line's UnitCombats or the promotion's own UnitCombats).
python promos.py UNIT_TYPE LINE [LINE ...]     (LINE without PROMOTIONLINE_)
Also importable: eligible(unit_type, promotion_type)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

PROMOS = C.load_live('PromotionInfo')
def _lines():
    import glob
    from lxml import etree
    files = [os.path.join(C.MOD, 'Assets', 'XML', 'Units', 'CIV4PromotionLineInfos.xml')]
    files += sorted(glob.glob(os.path.join(C.MOD, 'Assets', 'Modules', '**', '*PromotionLineInfos.xml'), recursive=True))
    out = {}
    for f in files:
        root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
        for e in root.iter():
            if C.ln(e) == 'PromotionLineInfo':
                t = C.child(e, 'Type')
                if t is not None and t.text.strip() not in out:
                    out[t.text.strip()] = e
    return out


LINES = _lines()


def combats(el, tag='UnitCombatPrereqTypes'):
    out = set()
    for t in ((tag,) if tag != 'UnitCombatPrereqTypes' else ('UnitCombatPrereqTypes', 'UnitCombats')):
        c = C.child(el, t)
        if c is not None:
            out |= set((e.text or '').strip() for e in c.iter() if C.ln(e) in ('UnitCombatType', 'UnitCombatPrereqType') and e.text)
    return out


def unit_classes(ut):
    u = C.LIVE[ut]
    s = {(C.child(u, 'Combat').text or '').strip()}
    sc = C.child(u, 'SubCombatTypes')
    if sc is not None:
        s |= set((e.text or '').strip() for e in sc if C.ln(e))
    return s


def line_of(p):
    e = C.child(PROMOS[p], 'PromotionLine')
    return (e.text or '').strip() if e is not None else None


def eligible(ut, p):
    cls = unit_classes(ut)
    pe = PROMOS[p]
    own = combats(pe)
    ln = line_of(p)
    lc = combats(LINES[ln]) if ln in LINES else set()
    nots = combats(pe, 'NotOnUnitCombatTypes') | (combats(LINES[ln], 'NotOnUnitCombatTypes') if ln in LINES else set())
    return bool(cls & (own | lc)) and not (cls & nots), sorted(cls & (own | lc))


def rank1(line):
    full = 'PROMOTIONLINE_' + line
    out = []
    for t, e in PROMOS.items():
        if line_of(t) == full:
            pr = C.child(e, 'iLinePriority')
            out.append((int(pr.text) if pr is not None else 0, t))
    out.sort()
    return [t for _, t in out]


if __name__ == '__main__':
    ut = sys.argv[1]
    for line in sys.argv[2:]:
        ranks = rank1(line)
        if not ranks:
            print('%-14s no promotions' % line)
            continue
        p = ranks[0]
        tp = C.child(PROMOS[p], 'TechPrereq')
        ok, why = eligible(ut, p)
        print('%-14s %-28s tech=%-26s %s %s  (ranks: %s)' % (line, p, (tp.text if tp is not None else '-'), 'OK ' if ok else 'NO ', ','.join(why)[:60], ' '.join(ranks[:4])))
