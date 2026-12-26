# -*- coding: utf-8 -*-
import os, glob, re, collections
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
A = os.path.join(MOD, 'Assets')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()


def ok(f):
    return 'P2K_Multimaps_Test' not in f and 'zWIP' not in f and '.bak' not in f


def gl(pat):
    return [f for f in glob.glob(os.path.join(A, 'XML', '**', pat), recursive=True) + glob.glob(os.path.join(A, 'Modules', '**', pat), recursive=True) if ok(f)]


def load(kind, pat):
    d = collections.defaultdict(list)
    for f in gl(pat):
        try:
            r = parse(f)
        except Exception:
            continue
        for e in r.iter():
            if ln(e) == kind:
                t = [c.text for c in e if ln(c) == 'Type']
                if t:
                    d[t[0].strip()].append((e, f))
    return d


def compact(e, skip=('Civilopedia', 'Strategy', 'Help', 'ArtDefineTag', 'MovieDefineTag', 'Advisor', 'Flavors', 'Description', 'Button')):
    out = []
    for c in e:
        n = ln(c)
        if not n or n in skip:
            continue
        ks = [k for k in c if ln(k)]
        if ks:
            s = etree.tostring(c).decode()
            s = re.sub(r'\s+', '', re.sub(r'xmlns="[^"]*"', '', s))
            s = re.sub(r'</[^>]+>', ')', s)
            s = re.sub(r'<([A-Za-z0-9_]+)>', r'\1(', s)
            out.append(s[:600])
        else:
            out.append('%s=%s' % (n, (c.text or '').strip()))
    return ' | '.join(out)

B = load('BuildingInfo', '*BuildingInfos*.xml')
T = load('TechInfo', '*TechInfos*.xml')
C = load('CivicInfo', '*CivicInfos*.xml')
W = load('WorldInfo', '*WorldInfo*.xml')
TXT = {}
for f in gl('*GameText*.xml') + glob.glob(os.path.join(A, 'XML', 'Text', '*.xml')):
    try:
        r = parse(f)
    except Exception:
        continue
    for e in r.iter():
        if ln(e) == 'TEXT':
            d = {ln(c): c for c in e if ln(c)}
            if 'Tag' in d and 'English' in d:
                en = d['English']
                txt = en.text if len([k for k in en if ln(k)]) == 0 else (en.find('.//{*}Text').text if en.find('.//{*}Text') is not None else '')
                TXT[d['Tag'].text.strip()] = (txt or '').strip()

out = []
want = ['BUILDING_DYSON_SWARM_COORDINATOR', 'BUILDING_SOLAR_DYSON_SPHERE', 'BUILDING_SOLAR_MATRIOSHKA_BRAIN', 'BUILDING_SWARM_COLLECTOR', 'BUILDING_SWARM_RELAY',
        'BUILDING_CISLUNAR_ECONOMY', 'BUILDING_DEEP_SPACE_ONEILL_CYLINDER', 'BUILDING_DEEP_SPACE_BISHOP_RING', 'BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER',
        'BUILDING_SPACE_COLONY_CISLUNAR', 'BUILDING_SPACE_COLONY_LUNAR_BASE', 'BUILDING_SPACE_COLONY_MARTIAN', 'BUILDING_SPACE_COLONY_VENUS', 'BUILDING_SPACE_COLONY_TITAN_BASE', 'BUILDING_SPACE_COLONY_DEEP_SPACE',
        'BUILDING_LUNAR_ROCK_QUARRY', 'BUILDING_LUNAR_CONCRETE_MILL', 'BUILDING_LUNAR_SOLAR_ARRAY', 'BUILDING_GRAND_UNIFIED_ACCELERATOR', 'BUILDING_JOVIAN_MAGNETOSPHERE_POWER_PLANT',
        'BUILDING_FB7_MARTIAN_ELECTROWINNING', 'BUILDING_FB7_MARTIAN_FABRICATION_COMPLEX', 'BUILDING_FB7_MARTIAN_CRUSTAL_MEGAWORKS', 'BUILDING_FB7_JOVIAN_HELIUM_SEPARATION', 'BUILDING_FB7_DEEP_FABRICATOR_SWARM',
        'BUILDING_VENUS_CARBONWORKS', 'BUILDING_FB10_CLARKE_ORBITAL_RING', 'BUILDING_FB10_LAGRANGE_CONCORD', 'BUILDING_FB10_INTERPLANETARY_CLEARING_HOUSE', 'BUILDING_FB10_FREE_FALL_OLYMPIAD', 'BUILDING_FB10_KESSLER_RECLAMATION',
        'BUILDING_FB6_LUNAR_MASS_DRIVER_GRID', 'BUILDING_FB6_MARTIAN_ECOPOIESIS_BUREAU', 'BUILDING_FB6_VENUSIAN_AEROSTAT_CAPITOL', 'BUILDING_CISLUNAR_ONEILL_CYLINDER', 'BUILDING_KUIPER_BELT_OUTPOST', 'BUILDING_FB5_KUIPER_ICE_TERMINAL',
        'BUILDING_PLUTO_RESEARCH_BASE', 'BUILDING_ERIS_COLONY', 'BUILDING_FB6_STACKED_HYDROPONIC_TIERS']
for w in want:
    for e, f in B.get(w, []):
        out.append('### %s [%s]\n  %s' % (w, os.path.relpath(f, A), compact(e)))
    if w not in B:
        out.append('### %s MISSING' % w)
out.append('\n#### techs')
tl = []
for t, lst in T.items():
    d = {}
    for e, f in lst:
        d.update({ln(c): (c.text or '').strip() for c in e if ln(c)})
    tl.append((int(d.get('iGridX') or 0), t, d.get('iCost'), d.get('bTrade', d.get('bNoTrade', '')), d.get('bDisable', '0'), d.get('Era')))
for x in sorted(tl):
    if x[0] >= 130 and x[4] != '1':
        out.append('  %s' % (x,))
for t in ['TECH_KARDASHEV_ASCENSION']:
    for e, f in T[t]:
        out.append('KA [%s] %s' % (os.path.relpath(f, A), compact(e)))
out.append('\n#### civics')
for c in ['CIVIC_GALACTIC_FEDERATION', 'CIVIC_UNIVERSAL_EMPIRE', 'CIVIC_AUTARKY', 'CIVIC_PANDIMENSIONAL', 'CIVIC_EMULATED_LABOR', 'CIVIC_ECOSYNTHETIC', 'CIVIC_ASCENDANCY', 'CIVIC_CLOSED_LOOP', 'CIVIC_TOTAL_ARCHIVE', 'CIVIC_ADAPTED_LINEAGES', 'CIVIC_AUTONOMOUS_SWARMS']:
    for e, f in C.get(c, []):
        d = {ln(x): (x.text or '').strip() for x in e if ln(x)}
        out.append('  %s desc=%s -> "%s" option=%s tech=%s upkeep=%s' % (c, d.get('Description'), TXT.get(d.get('Description'), '?'), d.get('CivicOptionType'), d.get('TechPrereq'), d.get('Upkeep')))
    if c not in C:
        out.append('  %s MISSING' % c)
out.append('\n#### world prereq modifiers')
for t, lst in W.items():
    for e, f in lst:
        d = {ln(x): (x.text or '').strip() for x in e if ln(x)}
        out.append('  %s iBuildingPrereqModifier=%s' % (t, d.get('iBuildingPrereqModifier')))
out.append('\n#### hurry modifiers of space buildings')
hc = collections.Counter()
for t, lst in B.items():
    e, f = lst[-1]
    d = {ln(x): x for x in e if ln(x)}
    mc = [x.text for x in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else []
    if mc and 'MAPCATEGORY_EARTH' not in mc:
        hc[d['iHurryCostModifier'].text if 'iHurryCostModifier' in d else 'none'] += 1
out.append('  ' + str(hc.most_common()))
open(os.path.join(S, 'review', 'f5', 'pd_check.txt'), 'w').write('\n'.join(out))
print('ok')
