# WI audit, features: which features with a yield can lie on a WI terrain, and which live builds (of the improvements
# the proof relies on) remove them while the WI build keeps them (then the AI values the WI candidate WITH the feature's
# yield and the live one WITHOUT it: CvCityAI::AI_findBestImprovementForPlot, bIgnoreFeature).
import glob
import os
import sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
WI = os.path.join(MOD, 'HorizonsDev', 'staging', 'WI')
sys.path.insert(0, os.path.join(WI, '_work'))
os.chdir(os.path.join(WI, '_work'))
import competitors as C  # noqa: E402
import wi_numbers as N   # noqa: E402

D = C.D


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def kid(u, tag):
    for c in u:
        if ln(c) == tag:
            return c
    return None


def builds_in(files):
    out = {}
    for f in files:
        try:
            root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        except Exception:
            continue
        for b in root.iter():
            if ln(b) != 'BuildInfo':
                continue
            t = kid(b, 'Type')
            imp = kid(b, 'ImprovementType')
            if t is None or imp is None:
                continue
            rem = set()
            fs = kid(b, 'FeatureStructs')
            if fs is not None:
                for s in fs:
                    ft = kid(s, 'FeatureType')
                    br = kid(s, 'bRemove')
                    if ft is not None and br is not None and (br.text or '').strip() == '1':
                        rem.add(ft.text.strip())
            out.setdefault(imp.text.strip(), []).append((t.text.strip(), rem))
    return out


live_b = builds_in(glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*BuildInfos.xml')) +
                   glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BuildInfos.xml'), recursive=True))
wi_b = builds_in(glob.glob(os.path.join(WI, 'Modules', 'Horizons', '*BuildInfos.xml')))

for m in N.IMPS:
    imp = 'IMPROVEMENT_HZ_' + m['key']
    wrem = set().union(*[r for _, r in wi_b.get(imp, [])]) if wi_b.get(imp) else set()
    for ter in m['terrains']:
        feats = [(f, v['yields']) for f, v in D['feature'].items() if ter in v['terrains'] and v.get('noimp') != '1'
                 and any(int(x or 0) for x in (v['yields'] or []))]
        if not feats:
            continue
        for f, fy in feats:
            if f in wrem:
                continue      # the WI build removes it too: both valued without it
            losers = []
            for L in C.candidates(ter):
                lb = live_b.get(L, [])
                if lb and all(f in r for _, r in lb):
                    losers.append(L.replace('IMPROVEMENT_', ''))
            if losers:
                print('%-18s %-26s feature %-26s yields %-10s kept by WI, removed by live %s' % (
                    m['key'], ter, f, fy, ', '.join(losers)))
print('done')
