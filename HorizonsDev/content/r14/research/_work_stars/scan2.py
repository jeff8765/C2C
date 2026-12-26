# Loaded content only. Dead = gated by a disabled tech OR map categories only outside Sol map.
import os, re, collections, pickle, xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
W = os.path.dirname(os.path.abspath(__file__))
d = pickle.load(open(os.path.join(W, 'scan.pkl'), 'rb'))
techs, text = d['techs'], d['text']
dead = {t for t, x in techs.items() if x.get('bDisable') == '1'} - {'TECH_DUMMY'}
SKIP = ('P2K_Multimaps_Test', 'zWIP', 'Alt_Timelines', 'Bad_Karma')
OFFMAP = {'MAPCATEGORY_INTERSTELLAR', 'MAPCATEGORY_GALACTIC', 'MAPCATEGORY_MILKY_WAY', 'MAPCATEGORY_UNIVERSAL',
          'MAPCATEGORY_DISTANT', 'MAPCATEGORY_HYPERSPACE', 'MAPCATEGORY_PLASMA'}  # PLASMA = TERRAIN_SUN only, impassable
GATE = {'PrereqTech', 'TechPrereq', 'TechReveal'}
KINDS = {'BuildingInfo', 'UnitInfo', 'ImprovementInfo', 'BuildInfo', 'BonusInfo', 'CivicInfo', 'PromotionInfo',
         'ProjectInfo', 'OutcomeInfo', 'FeatureInfo', 'TerrainInfo', 'RouteInfo', 'SpecialistInfo', 'EventTriggerInfo'}
def s(t): return t.split('}')[-1] if isinstance(t, str) else t
def nm(k): return re.sub(r'\s+', ' ', text.get(k, k) or k)[:70]
final = {}   # (kind,type) -> info ; last loaded wins (approx: Modules after XML)
paths = []
for root, ds, fs in os.walk(os.path.join(MOD, 'Assets')):
    if any(x in root for x in SKIP): continue
    for f in fs:
        if f.lower().endswith('.xml'): paths.append(os.path.join(root, f))
paths.sort(key=lambda p: (1 if 'Modules' in p else 0, p))
for fp in paths:
    try: r = ET.parse(fp).getroot()
    except Exception: continue
    if s(r.tag) == 'Civ4GameText': continue
    for el in r.iter():
        k = s(el.tag)
        if k not in KINDS: continue
        ty = None; desc = ''
        for c in el:
            if s(c.tag) == 'Type': ty = (c.text or '').strip()
            if s(c.tag) == 'Description': desc = (c.text or '').strip()
        if not ty: continue
        gates = set(); mapc = set()
        for c in el.iter():
            t = s(c.tag); v = (c.text or '').strip()
            if v in dead and t in GATE: gates.add(v)
            if v.startswith('MAPCATEGORY_'): mapc.add(v)
        # only direct MapCategoryTypes matter for buildings/units; collect all is approximate
        mc = el.find('{*}MapCategoryTypes') if el.find('{*}MapCategoryTypes') is not None else el.find('MapCategoryTypes')
        direct = set()
        if mc is not None:
            direct = {(c.text or '').strip() for c in mc}
        prev = final.get((k, ty))
        if prev and not desc: desc = prev['desc']
        final[(k, ty)] = dict(kind=k, type=ty, desc=desc, gates=gates, mapc=direct,
                              file=os.path.relpath(fp, MOD))
rows = []
for (k, ty), x in final.items():
    offmap = bool(x['mapc']) and x['mapc'] <= OFFMAP
    if x['gates'] or offmap:
        rows.append((k, ty, nm(x['desc']), ','.join(sorted(x['gates'])) or '-',
                     ','.join(sorted(m.replace('MAPCATEGORY_', '') for m in x['mapc'])) or '-',
                     'tech+map' if (x['gates'] and offmap) else ('tech' if x['gates'] else 'map'), x['file']))
pickle.dump(final, open(os.path.join(W, 'final.pkl'), 'wb'))
o = open(os.path.join(W, '..', 'dead_interstellar.tsv'), 'w', encoding='utf-8')
o.write('kind\ttype\tname\tgating_dead_techs\tmap_categories\tdead_by\tfile\n')
for t in sorted(dead, key=lambda t: (int(techs[t].get('iGridX', 0)), t)):
    x = techs[t]
    o.write('TechInfo\t%s\t%s\t%s (col %s)\t-\tbDisable\t%s\n' % (t, nm(x.get('Description')), x.get('Era', '').replace('C2C_ERA_', ''), x.get('iGridX'), x['file']))
for r in sorted(rows): o.write('\t'.join(r) + '\n')
o.close()
c = collections.Counter((r[0], r[5]) for r in rows)
for k in sorted(c): print(k, c[k])
mods = collections.Counter((r[0], r[6].split('\\')[2] if 'Modules' in r[6] else 'core') for r in rows)
print(sorted(mods.items()))
