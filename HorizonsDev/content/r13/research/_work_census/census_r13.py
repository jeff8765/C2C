"""Round 13 census of the live game (core XML + every loaded module).  Read only.

    python -I census_r13.py <out dir>

Loader = survey/c2c_model.py (lxml, comments dropped, MLF module order, sparse merge).  Writes TSVs + notes.
"""
import os
import re
import sys
from collections import Counter, defaultdict, OrderedDict

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\survey")
import c2c_model as cm  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
leaves, _ = cm.module_leaf_dirs('listed')
TEXT, TSRC = cm.load_gametext()[:2]


def eng(key):
    v = TEXT.get(key) if key else None
    return cm.clean_name(v) if v else ''


def files_for(suffix):
    suf = suffix.lower()
    core = []
    for base, dirs, files in os.walk(cm.XML):
        if 'Schema' in base or 'GameText' in base:
            continue
        for f in files:
            if f.lower().endswith(suf):
                core.append(os.path.join(base, f))
    core.sort(key=lambda p: (0 if os.path.basename(p).lower() == suf else 1, p.upper()))
    mods = []
    for d in leaves:
        mods += [p for p in cm.files_matching(d, suffix) if p.lower().endswith(suf)]
    return core + mods


CLASSES = OrderedDict([
    ('tech', ('CIV4TechInfos.xml', 'TechInfo')),
    ('building', ('CIV4BuildingInfos.xml', 'BuildingInfo')),
    ('unit', ('CIV4UnitInfos.xml', 'UnitInfo')),
    ('improvement', ('CIV4ImprovementInfos.xml', 'ImprovementInfo')),
    ('build', ('CIV4BuildInfos.xml', 'BuildInfo')),
    ('feature', ('CIV4FeatureInfos.xml', 'FeatureInfo')),
    ('terrain', ('CIV4TerrainInfos.xml', 'TerrainInfo')),
    ('bonus', ('CIV4BonusInfos.xml', 'BonusInfo')),
    ('eventtrigger', ('CIV4EventTriggerInfos.xml', 'EventTriggerInfo')),
    ('event', ('CIV4EventInfos.xml', 'EventInfo')),
    ('project', ('CIV4ProjectInfo.xml', 'ProjectInfo')),
    ('spawn', ('CIV4SpawnInfos.xml', 'SpawnInfo')),
    ('civic', ('CIV4CivicInfos.xml', 'CivicInfo')),
    ('promotion', ('CIV4PromotionInfos.xml', 'PromotionInfo')),
    ('specialist', ('CIV4SpecialistInfos.xml', 'SpecialistInfo')),
    ('religion', ('CIV4ReligionInfo.xml', 'ReligionInfo')),
    ('corporation', ('CIV4CorporationInfo.xml', 'CorporationInfo')),
    ('trait', ('CIV4TraitInfos.xml', 'TraitInfo')),
    ('civ', ('CIV4CivilizationInfos.xml', 'CivilizationInfo')),
    ('leader', ('CIV4LeaderHeadInfos.xml', 'LeaderHeadInfo')),
])
D = {}
for k, (suf, tag) in CLASSES.items():
    D[k], _ = cm.load_infos(files_for(suf), tag)


def src(e):
    p = (e.defined_in or '').lower()
    if '\\modules\\horizons\\' in p:
        return 'pack'
    if '\\modules\\' in p:
        return 'mod:' + os.path.relpath(e.defined_in, cm.MODULES).split(os.sep)[0]
    return 'core'


def g(e, tag, d=''):
    v = e.get(tag)
    return d if v is None else v


def gi(e, tag, d=0):
    try:
        return int(e.get(tag))
    except (TypeError, ValueError):
        return d


def lst(e, tag):
    el = e.el(tag)
    return [] if el is None else [cm.txt(c) for c in cm.kids(el)]


def yields(e, tag):
    el = e.el(tag)
    if el is None:
        return '0/0/0'
    v = [int(cm.txt(c) or 0) for c in cm.kids(el)]
    return '/'.join(map(str, (v + [0, 0, 0])[:3]))


def flags(e):
    return [k for k, el in e.tags.items() if k.startswith('b') and cm.txt(el) == '1']


def write(name, rows):
    with open(os.path.join(OUT, name), 'w', encoding='ascii', errors='replace', newline='\n') as f:
        f.write('\t'.join(rows[0].keys()) + '\n')
        for r in rows:
            f.write('\t'.join(str(v).replace('\t', ' ').replace('\n', ' ') for v in r.values()) + '\n')


# ---------------- techs
T = {}
for t, e in D['tech'].items():
    T[t] = dict(col=gi(e, 'iGridX'), era=g(e, 'Era').replace('C2C_ERA_', ''), dis=g(e, 'bDisable') == '1' or t == 'TECH_DUMMY')
DIS = set(t for t, v in T.items() if v['dis'])


def techcol(ts):
    ts = [x for x in ts if x and x != 'NONE']
    if not ts:
        return '', ''
    t = max(ts, key=lambda x: T.get(x, {'col': -1})['col'])
    return t, T[t]['col'] if t in T else ''


def dead(ts):
    return any(x in DIS or (x and x != 'NONE' and x not in T) for x in ts)


# ---------------- A. terrains and features
EARTH_T = set()
trows = []
for t, e in D['terrain'].items():
    mc = lst(e, 'MapCategoryTypes')
    if 'MAPCATEGORY_EARTH' in mc or not mc:
        EARTH_T.add(t)
    trows.append(OrderedDict(type=t, name=eng(g(e, 'Description')), src=src(e), mapcat=' '.join(x.replace('MAPCATEGORY_', '') for x in mc),
                             yields=yields(e, 'Yields'), river=yields(e, 'RiverYieldChange'), hills=yields(e, 'HillsYieldChange'),
                             move=g(e, 'iMovement'), seeThrough=g(e, 'iSeeThrough'), health=g(e, 'iHealthPercent'), build_mod=g(e, 'iBuildModifier'),
                             defense=g(e, 'iDefense'), culture_distance=g(e, 'iCultureDistance'), flags=' '.join(flags(e)),
                             art=g(e, 'ArtDefineTag'), file=os.path.basename(e.defined_in or '')))
write('terrains_r13.tsv', trows)
frows = []
for t, e in D['feature'].items():
    tb = []
    el = e.el('TerrainBooleans')
    if el is not None:
        tb = [cm.kidtxt(x, 'TerrainType') for x in cm.kids(el)]
    mc = lst(e, 'MapCategoryTypes')
    frows.append(OrderedDict(type=t, name=eng(g(e, 'Description')), src=src(e), mapcat=' '.join(x.replace('MAPCATEGORY_', '') for x in mc),
                             yields=yields(e, 'YieldChanges'), river=yields(e, 'RiverYieldChange'), move=g(e, 'iMovement'),
                             health=g(e, 'iHealthPercent'), defense=g(e, 'iDefense'), appearance=g(e, 'iAppearance'), growth=g(e, 'iGrowth'),
                             turnDamage=g(e, 'iTurnDamage'), warming=g(e, 'iWarmingDefense'), popDestroys=g(e, 'iPopDestroys'), flags=' '.join(flags(e)),
                             terrains=' '.join(x.replace('TERRAIN_', '') for x in tb), art=g(e, 'ArtDefineTag'), file=os.path.basename(e.defined_in or '')))
write('features_r13.tsv', frows)

# ---------------- B. events / triggers / buildings about climate and catastrophe
CLIM = (r'VOLCAN|ERUPT|FLOOD|DELUGE|DROUGHT|STORM|HURRICANE|TYPHOON|CYCLONE|TORNADO|BLIZZARD|MONSOON|TSUNAMI|EARTHQUAKE|'
        r'WILDFIRE|FOREST_?FIRE|BUSH_?FIRE|WARMING|CLIMATE|GLACI|ICE_?AGE|ICE_?HOUSE|ICEHOUSE|FROST|FREEZ|WINTER|COLD_?SNAP|HEAT_?WAVE|'
        r'LOCUST|FAMINE|DUST|SEA_?LEVEL|RAIN|SNOW|WEATHER|EL_?NINO|DESERTIF|PERMAFROST|TUNDRA|AVALANCHE|LANDSLIDE|METEOR|ASTEROID_?IMPACT|'
        r'POLDER|DIKE|DYKE|LEVEE|SEAWALL|SEA_?WALL|BARRIER|NILOMETER|QANAT|YAKHCHAL|STEPWELL|CISTERN|RESERVOIR|GREENHOUSE|CARBON|OZONE|'
        r'GEOENGINEER|SUNSHADE|AEROSOL|REWILD|SEED_?VAULT|ARK\b|_ARK|MAMMOTH|MEGAFAUNA|PLEISTOCENE|HOLOCENE')
rx = re.compile(CLIM)


def hit(*texts):
    s = ' '.join(x.upper().replace(' ', '_').replace('-', '_') for x in texts if x)
    return sorted(set(m.group(0) for m in rx.finditer(s)))


erows = []
for t, e in D['eventtrigger'].items():
    h = hit(t, eng(g(e, 'TriggerText')) if False else '')
    if h:
        erows.append(OrderedDict(kind='trigger', type=t, src=src(e), hits=' '.join(h), name='', tech=' '.join(lst(e, 'PrereqTechs'))[:60],
                                 weight=g(e, 'iWeight'), events=' '.join(lst(e, 'Events'))[:200], file=os.path.basename(e.defined_in or '')))
for t, e in D['event'].items():
    h = hit(t, eng(g(e, 'Description')))
    if h:
        fc = g(e, 'FeatureChange')
        tc_ = g(e, 'TerrainChange')
        erows.append(OrderedDict(kind='event', type=t, src=src(e), hits=' '.join(h), name=eng(g(e, 'Description'))[:90], tech=g(e, 'Tech'),
                                 weight='', events='feature->' + fc if fc and fc != 'NONE' else ('terrain->' + tc_ if tc_ and tc_ != 'NONE' else ''),
                                 file=os.path.basename(e.defined_in or '')))
write('climate_events_r13.tsv', erows)

brows = []
for t, e in D['building'].items():
    nm = eng(g(e, 'Description'))
    h = hit(t, nm)
    if not h:
        continue
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    tt, col = techcol(techs)
    gl, pl, tm = gi(e, 'iMaxGlobalInstances', -1), gi(e, 'iMaxPlayerInstances', -1), gi(e, 'iMaxTeamInstances', -1)
    kind = 'world' if gl != -1 else ('national' if pl != -1 or tm != -1 else 'ordinary')
    brows.append(OrderedDict(type=t, name=nm, src=src(e), kind=kind, tech=tt, col=col, dead=int(dead(techs)), hits=' '.join(h),
                             file=os.path.basename(e.defined_in or '')))
brows.sort(key=lambda r: (r['dead'], r['col'] if r['col'] != '' else 999))
write('climate_buildings_r13.tsv', brows)
prow = []
for t, e in D['project'].items():
    nm = eng(g(e, 'Description'))
    h = hit(t, nm)
    if h:
        tt, col = techcol([g(e, 'TechPrereq')])
        prow.append(OrderedDict(type=t, name=nm, src=src(e), tech=tt, col=col, dead=int(dead([g(e, 'TechPrereq')])), hits=' '.join(h)))
if prow:
    write('climate_projects_r13.tsv', prow)

# ---------------- B2. candidate names
CANDS = [
    ('Doggerland', r'DOGGER'), ('Beringia', r'BERING'), ('Sundaland', r'SUNDA'), ('Sahul', r'SAHUL'), ('Lake Agassiz', r'AGASSIZ'),
    ('Younger Dryas', r'DRYAS'), ('Black Sea deluge', r'BLACK_?SEA'), ('Storegga', r'STOREGGA'), ('Green Sahara', r'GREEN_?SAHARA|AFRICAN_?HUMID'),
    ('Mega-Chad', r'CHAD'), ('Lake Bonneville', r'BONNEVILLE'), ('Mammoth-bone huts of Mezhyrich', r'MEZHYRICH|MEZHIRICH|MAMMOTH_?BONE'),
    ('Lion-man', r'LION_?MAN|LOEWENMENSCH|LOWENMENSCH|HOHLENSTEIN'), ('Venus figurines', r'VENUS_?(OF|FIGUR)|WILLENDORF|HOHLE_?FELS'),
    ('Chauvet', r'CHAUVET'), ('Lascaux', r'LASCAUX'), ('Altamira', r'ALTAMIRA'), ('Cosquer Cave', r'COSQUER'), ('Clovis', r'CLOVIS'),
    ('Monte Verde', r'MONTE_?VERDE'), ('Gobekli Tepe', r'GOBEKLI|G.BEKLI'), ('Jomon pottery', r'JOMON'), ('Nilometer', r'NILOMETER'),
    ('Qanat', r'QANAT|KAREZ|FOGGARA'), ('Yakhchal', r'YAKHCHAL|ICE_?HOUSE|ICEHOUSE'), ('Stepwell', r'STEPWELL|STEP_WELL|BAOLI|VAV\b'),
    ('Frost Fair', r'FROST_?FAIR'), ('Thames Barrier', r'THAMES'), ('Delta Works', r'DELTA_?WORKS|DELTAWERKEN'), ('Afsluitdijk', r'AFSLUIT'),
    ('MOSE', r'\bMOSE\b|_MOSE\b|MOSE_'), ('Great Green Wall', r'GREEN_?WALL'), ('Svalbard Seed Vault', r'SVALBARD|SEED_?VAULT'),
    ('Keeling Curve', r'KEELING|MAUNA_?LOA'), ('Vostok ice core', r'VOSTOK|ICE_?CORE'), ('Tambora', r'TAMBORA'), ('Krakatoa', r'KRAKATOA|KRAKATAU'),
    ('Thera', r'THERA\b|THERA_|SANTORINI'), ('Samalas', r'SAMALAS|RINJANI'), ('Laki', r'\bLAKI\b|_LAKI\b|LAKI_'), ('Year Without a Summer', r'WITHOUT_?A_?SUMMER'),
    ('Dust Bowl', r'DUST_?BOWL'), ('Little Ice Age', r'LITTLE_?ICE'), ('Medieval Warm Period', r'WARM_?PERIOD|MEDIEVAL_?(WARM|CLIMATE)'),
    ('4.2 kiloyear event', r'KILOYEAR|4_?2_?KA'), ('Montreal Protocol', r'MONTREAL'), ('Paris Agreement', r'PARIS_?(AGREEMENT|ACCORD|CLIMATE)'),
    ('space sunshade', r'SUNSHADE|SUN_?SHADE|SPACE_?MIRROR|SOLAR_?SHADE'), ('stratospheric aerosol', r'AEROSOL|STRATOSPHER'),
    ('direct air capture', r'AIR_?CAPTURE|CARBON_?CAPTURE|CARBON_?SCRUB'), ('Pleistocene Park', r'PLEISTOCENE'), ('rewilding', r'REWILD'),
]
types_all = []
for k, d in D.items():
    for t, e in d.items():
        types_all.append((k, t, eng(g(e, 'Description')) if e.get('Description') else '', src(e)))
crow = []
for cname, pat in CANDS:
    r = re.compile(pat)
    found = []
    for k, t, nm, s in types_all:
        if r.search(t) or r.search(nm.upper().replace(' ', '_').replace('-', '_')):
            found.append('%s %s "%s" [%s]' % (k, t, nm, s))
    tk = []
    for key, v in TEXT.items():
        if v and r.search(v.upper().replace(' ', '_').replace('-', '_')):
            tk.append(key)
    crow.append(OrderedDict(candidate=cname, items=' | '.join(found[:8]) + (' (+%d)' % (len(found) - 8) if len(found) > 8 else ''),
                            n_items=len(found), text_keys=' '.join(sorted(tk)[:10]) + (' (+%d)' % (len(tk) - 10) if len(tk) > 10 else ''), n_text=len(tk)))
write('candidate_names_r13.tsv', crow)

# ---------------- C. density per column 1-30
dens = defaultdict(Counter)
wonders = []
for t, e in D['building'].items():
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    tt, col = techcol(techs)
    if dead(techs) or col == '' or not (1 <= col <= 30):
        continue
    gl, pl, tm = gi(e, 'iMaxGlobalInstances', -1), gi(e, 'iMaxPlayerInstances', -1), gi(e, 'iMaxTeamInstances', -1)
    kind = 'world' if gl != -1 else ('national' if pl != -1 or tm != -1 else 'ordinary')
    sb = g(e, 'SpecialBuildingType')
    if sb == 'SPECIALBUILDING_C2C_CULTURE':
        kind = 'culture'
    if g(e, 'bAutoBuild') == '1' or gi(e, 'iCost', 0) <= 0:
        kind = 'auto/free:' + kind
    s = 'pack' if src(e) == 'pack' else 'core'
    dens[col]['%s_%s' % (kind, s)] += 1
    if kind in ('world', 'national', 'culture'):
        wonders.append(OrderedDict(col=col, kind=kind, type=t, name=eng(g(e, 'Description')), src=src(e), tech=tt, cost=g(e, 'iCost'), special=sb))
for t, e in D['unit'].items():
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    tt, col = techcol(techs)
    if dead(techs) or col == '' or not (1 <= col <= 30) or gi(e, 'iCost', -1) <= 0:
        continue
    dens[col]['unit_%s' % ('pack' if src(e) == 'pack' else 'core')] += 1
wonders.sort(key=lambda r: (r['col'], r['kind'], r['type']))
write('wonders_col1_30_r13.tsv', wonders)
keys = sorted(set(k for c in dens.values() for k in c))
drows = []
for c in range(1, 31):
    r = OrderedDict(col=c, era=Counter(T[t]['era'] for t in T if T[t]['col'] == c and not T[t]['dis']).most_common(1)[0][0] if any(T[t]['col'] == c for t in T) else '')
    for k in keys:
        r[k] = dens[c][k]
    drows.append(r)
write('density_col1_30_r13.tsv', drows)

# ---------------- D. megafauna
MEGA = r'MAMMOTH|MASTODON|RHINO|CAVE_?BEAR|CAVE_?LION|CAVE_?HYENA|GIANT_?DEER|IRISH_?ELK|MEGALOCEROS|AUROCH|GLYPTODON|SLOTH|TERROR_?BIRD|PHORUSRHAC|SMILODON|SABRE|SABER|DIREWOLF|DIRE_?WOLF|SHORT_?FACED|MOA\b|_MOA|ELEPHANT_?BIRD|DIPROTODON|THYLACOLEO|MEGALANIA|ELASMOTHER|BISON|MUSK_?OX|REINDEER|CARIBOU|WOOLLY|WOOLY|MEGAFAUNA|PLEISTOCENE|STEPPE|ARCTOD|THYLACINE|HORSE_?WILD|WILD_?HORSE|CAMELOPS|TOXODON|MACRAUCHENIA'
mrx = re.compile(MEGA)
mrows = []
spawn_by_unit = defaultdict(list)
for t, e in D['spawn'].items():
    spawn_by_unit[g(e, 'UnitType')].append((t, e))
for t, e in D['unit'].items():
    nm = eng(g(e, 'Description'))
    if not (mrx.search(t) or mrx.search(nm.upper().replace(' ', '_'))):
        continue
    techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
    tt, col = techcol(techs)
    sp = []
    for st, se in spawn_by_unit.get(t, []):
        bits = []
        for tag in ('iMinLatitude', 'iMaxLatitude', 'iMinLongitude', 'iMaxLongitude', 'iStartDate', 'iEndDate', 'iTurns', 'iGlobalTurns'):
            if se.get(tag) is not None:
                bits.append('%s=%s' % (tag[1:], se.get(tag)))
        ter = [x.replace('TERRAIN_', '') for x in lst(se, 'TerrainTypes')]
        fea = [x.replace('FEATURE_', '') for x in lst(se, 'FeatureTypes')]
        sp.append('%s(%s; T:%s; F:%s; obs:%s)' % (st.replace('SPAWN_', ''), ','.join(bits), ','.join(ter), ','.join(fea), g(se, 'ObsoleteTechType') or g(se, 'ObsoleteTech')))
    mrows.append(OrderedDict(type=t, name=nm, src=src(e), combat=g(e, 'Combat'), cost=g(e, 'iCost'), tech=tt, col=col, dead=int(dead(techs)),
                             unitcombat=' '.join(x.replace('UNITCOMBAT_', '') for x in [g(e, 'Combat')] + lst(e, 'SubCombatTypes'))[:80],
                             builds=' '.join(lst(e, 'Buildings'))[:200], spawns=' | '.join(sp)[:600], file=os.path.basename(e.defined_in or '')))
mrows.sort(key=lambda r: r['type'])
write('megafauna_units_r13.tsv', mrows)
# buildings that name megafauna
mb = []
for t, e in D['building'].items():
    nm = eng(g(e, 'Description'))
    if mrx.search(t) or mrx.search(nm.upper().replace(' ', '_')):
        techs = [g(e, 'PrereqTech')] + lst(e, 'TechTypes')
        tt, col = techcol(techs)
        mb.append(OrderedDict(type=t, name=nm, src=src(e), tech=tt, col=col, dead=int(dead(techs)), bonus=g(e, 'PrereqBonus'),
                              file=os.path.basename(e.defined_in or '')))
write('megafauna_buildings_r13.tsv', mb)
print('terrains', len(trows), 'features', len(frows), 'climate events', len(erows), 'climate buildings', len(brows),
      'projects', len(prow), 'wonders 1-30', len(wonders), 'megafauna units', len(mrows), 'mega buildings', len(mb))
