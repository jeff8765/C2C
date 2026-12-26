# -*- coding: utf-8 -*-
"""r8-rev-threads-2: loader (copied from r8-rev-threads-1) for the round-8 thread review.
Reuses round 7's review loader (content\\r7\\review\\r7load.py) with its own live cache (rounds 1-7 installed now)
and the round-8 plan's columns. Read-only outside this folder."""
import os, sys, csv
sys.dont_write_bytecode = True
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HZ, 'content', 'r7', 'review'))
import r7load as L  # noqa
from lxml import etree

L.CACHE = os.path.join(HERE, 'live_cache_r8.json')
with open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8') as f:
    PLAN8 = {r['type']: r for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
for t, r in PLAN8.items():
    try:
        L.COSTCOL[t] = int(r['cost_col'])
        L.XNEW[t] = int(r['x_new'])
    except Exception:
        pass
    L.TECH_ERA[t] = 'GALACTIC' if r['era'] == 'STELLAR' else r['era']
    L.TECH_NAME[t] = r['name']
COSTCOL, TECH_ERA, TECH_NAME, XNEW = L.COSTCOL, L.TECH_ERA, L.TECH_NAME, L.XNEW


def load_batch(b):
    texts = L.gametext(os.path.join(HZ, 'staging', b, 'XML', 'GameText', 'Modules', 'Horizons',
                                    'Horizons_%s_CIV4GameText.xml' % b))
    out = []
    p = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
    if os.path.isfile(p):
        root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
        for info in root.iter():
            if L.ln(info) == 'BuildingInfo':
                out.append(L.make_rec(L.entry_tags(info), b, texts))
    return out, texts


def load_live(force=False):
    return L.load_live(force)


def col(tech):
    return COSTCOL.get(tech)


def eff_col(r):
    """most advanced required tech's cost column"""
    cs = [COSTCOL.get(t) for t in [r['tech']] + list(r.get('techtypes') or []) if COSTCOL.get(t) is not None]
    return max(cs) if cs else None
