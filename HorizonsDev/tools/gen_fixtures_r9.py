# -*- coding: utf-8 -*-
"""Writes the CORRECT fixture batches of the round-9 proof into tools\\fixtures_r9\\good\\<B>\\ (never HZ\\staging).

    python gen_fixtures_r9.py

Batches: BS (a complete slot batch: 33 buildings on BS's slots, 5 National Wonders, 2 slot moves), BG (8 charters with
their lines), BZ (the four lines), BI (two new trade goods), BH (food and per-citizen allowances), BX (16 World Wonders),
BR (two resources with improvement, build, worker merge and building). Every name begins with "Fixture" so that
nothing clashes with the game. selftest_r9.py breaks copies of them one rule at a time.
"""
import collections
import io
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r9  # noqa: E402

OUT = os.path.join(HERE, 'fixtures_r9', 'good')
SLOTS = hz_r9.load_slots()
DEPTH = hz_r9.load_depth()
COST = hz_r9.load_cost_levels()
ORB = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
WORDS = ('alpha bravo cedar delta ember fable garnet harbor indigo juniper kestrel lumen meridian nadir onyx pylon '
         'quartz raven sable tundra umber vesper willow xenon yarrow zephyr').split()
PEDIA = ('This fixture stands in for a real building of the round. It exists so that the round-nine validator can be '
         'shown to accept a correct entry and to catch a wrong one. Its numbers follow the binding guide: the cost '
         'comes from the cost table at the cost column of its technology, its effects stay inside the caps of its era '
         'and class, and its texts are plain ASCII. Nothing of it is ever installed in the game.')
STRAT = 'A fixture of the validator proof; build it never.'


def era_of(t):
    return (SLOTS.get(t) or {}).get('era') or DEPTH[t]['era']


def cc_of(t):
    return (SLOTS.get(t) or {}).get('cost_col') or hz_r9._int(DEPTH[t]['cost_col'])


def cost(t, cls):
    return COST[cc_of(t)][cls]


def ints(tag, leaf, vals):
    return '<%s>%s</%s>' % (tag, ''.join('<%s>%d</%s>' % (leaf, v, leaf) for v in vals), tag)


def building(t, cls, tech, cats=ORB, extra='', movie=True):
    name = t[len('BUILDING_HZ_'):]
    x = ['<BuildingInfo>', '<Type>%s</Type>' % t]
    if cls == 'WW':
        x.append('<iMaxGlobalInstances>1</iMaxGlobalInstances>')
    if cls == 'NW':
        x.append('<iMaxPlayerInstances>1</iMaxPlayerInstances>')
    x += ['<Description>TXT_KEY_%s</Description>' % t, '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t,
          '<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t, '<Advisor>ADVISOR_SCIENCE</Advisor>',
          '<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t]
    if cls == 'WW' and movie:
        x.append('<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>' % name)
    x += ['<PrereqTech>%s</PrereqTech>' % tech, '<iCost>%d</iCost>' % cost(tech, cls)]
    r = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1), 'WW': (1, 0, 1, 1)}[cls]
    x += ['<iCostSizeModifier>%d</iCostSizeModifier>' % r[0], '<iCostCountModifier>%d</iCostCountModifier>' % r[1],
          '<iCostMaterialsModifier>%d</iCostMaterialsModifier>' % r[2],
          '<iCostComplexityModifier>%d</iCostComplexityModifier>' % r[3],
          '<iHurryCostModifier>10000</iHurryCostModifier>']
    if cls == 'NW':
        x.append('<bNeverCapture>1</bNeverCapture>')
    x.append('<iConquestProb>%d</iConquestProb>' % {'REG': 66, 'NW': 0, 'WW': 100}[cls])
    x.append('<MapCategoryTypes>%s</MapCategoryTypes>' % ''.join('<MapCategoryType>%s</MapCategoryType>' % c for c in cats))
    x.append(extra)
    if cls == 'WW':
        x.append('<iAsset>20</iAsset>')
    x.append(ints('CommerceChanges', 'iCommerce', [0, 10, 0, 0]))
    x.append('<Flavors><Flavor><FlavorType>FLAVOR_SCIENCE</FlavorType><iFlavor>10</iFlavor></Flavor></Flavors>')
    x.append('</BuildingInfo>')
    return '\n'.join(x)


def gate(n, has=None):
    g = ('<Greater><AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>%d</Constant></Greater>' % n)
    return '<ConstructCondition>%s</ConstructCondition>' % g


def in_city(*ts):
    return '<PrereqInCityBuildings>%s</PrereqInCityBuildings>' % ''.join('<BuildingType>%s</BuildingType>' % t for t in ts)


def terrain(t):
    return ('<PrereqOrTerrain><PrereqTerrain><TerrainType>%s</TerrainType><bPrereqTerrain>1</bPrereqTerrain>'
            '</PrereqTerrain></PrereqOrTerrain>' % t)


def write_batch(b, buildings, texts, art, extra_files=None):
    root = os.path.join(OUT, b)
    if os.path.isdir(root):
        shutil.rmtree(root)
    md = os.path.join(root, 'Modules', 'Horizons')
    td = os.path.join(root, 'XML', 'GameText', 'Modules', 'Horizons')
    wd = os.path.join(root, '_work')
    for d in (md, td, wd):
        os.makedirs(d)
    with io.open(os.path.join(md, 'Horizons_%s_CIV4BuildingInfos.xml' % b), 'w', encoding='utf-8', newline='\n') as f:
        f.write("<?xml version='1.0' encoding='UTF-8'?>\n<!-- validator fixture, round 9 -->\n"
                '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml"><BuildingInfos>\n')
        f.write('\n'.join(buildings))
        f.write('\n</BuildingInfos></Civ4BuildingInfos>\n')
    for fn, s in (extra_files or {}).items():
        p = os.path.join(root, fn)
        if not os.path.isdir(os.path.dirname(p)):
            os.makedirs(os.path.dirname(p))
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(s)
    with io.open(os.path.join(td, 'Horizons_%s_CIV4GameText.xml' % b), 'w', encoding='utf-8', newline='\n') as f:
        f.write("<?xml version='1.0' encoding='UTF-8'?>\n<Civ4GameText xmlns=\"http://www.firaxis.com\">\n")
        for k, v in texts:
            f.write('<TEXT><Tag>%s</Tag><English>%s</English></TEXT>\n' % (k, v))
        f.write('</Civ4GameText>\n')
    with io.open(os.path.join(root, 'art_%s.tsv' % b), 'w', encoding='utf-8', newline='\n') as f:
        f.write('id\tkind\tsubject\tbrief\n')
        for aid, kind, subj in art:
            f.write('%s\t%s\t%s\ta fixture picture\n' % (aid, kind, subj))
    for fn in ('_work/gen_%s.py' % b.lower(), '_work/verify_%s.py' % b.lower(), 'notes_%s.md' % b):
        with io.open(os.path.join(root, fn), 'w', encoding='utf-8', newline='\n') as f:
            f.write('# fixture\n')


class Maker(object):
    def __init__(self, b):
        self.b, self.n = b, 0
        self.bld, self.texts, self.art = [], [], []

    def add(self, cls, tech, cats=ORB, extra='', typ=None, name=None):
        self.n += 1
        t = typ or 'BUILDING_HZ_FIXTURE_%s_%02d' % (self.b, self.n)
        nm = name or 'Fixture %s %s %02d' % (self.b, WORDS[self.n % len(WORDS)].capitalize(), self.n)
        self.bld.append(building(t, cls, tech, cats, extra))
        self.texts += [('TXT_KEY_' + t, nm), ('TXT_KEY_%s_PEDIA' % t, PEDIA), ('TXT_KEY_%s_STRATEGY' % t, STRAT)]
        low = t[len('BUILDING_HZ_'):].lower()
        self.art.append(('hz_' + low, 'icon', nm))
        if cls == 'WW':
            self.art.append(('hz_' + low, 'splash', nm))
        return t

    def write(self, extra_files=None):
        write_batch(self.b, self.bld, self.texts, self.art, extra_files)


def slot_list(b):
    out = []
    for t, s in SLOTS.items():
        out += [t] * s['slots'].count(b)
    return out


def nw_picks(techs):
    """five indexes: the first of each era, then two more"""
    picks = []
    for e in hz_r9.ERAS:
        for k, t in enumerate(techs):
            if era_of(t) == e:
                picks.append(k)
                break
    rest = [k for k in range(len(techs)) if k not in picks]
    return set(picks + rest[len(rest) // 3:len(rest) // 3 + 1] + rest[2 * len(rest) // 3:2 * len(rest) // 3 + 1])


def legal_move(techs):
    """(index, target tech): a slot of the list moved to another same-era technology within three cost columns"""
    for k, t in enumerate(techs):
        for u, s in SLOTS.items():
            if u != t and u not in techs and s['era'] == era_of(t) and abs(s['cost_col'] - cc_of(t)) <= 3:
                return k, u
    raise SystemExit('no legal move found')


def gen_bs():
    m = Maker('BS')
    techs = slot_list('BS')
    nws = nw_picks(techs)
    k, u = legal_move(techs)
    for i, t in enumerate(techs):
        if i == k:
            t = u                       # one legal slot move (WARN R9-L1)
        m.add('NW' if i in nws else 'REG', t)
    m.write()


def gen_bg():
    m = Maker('BG')
    techs = slot_list('BG')
    nano = [t for t in techs if era_of(t) == 'Nanotech']
    trans = [t for t in techs if era_of(t) == 'Transhuman']
    stel = [t for t in techs if era_of(t) == 'Stellar']
    assert (len(nano), len(trans), len(stel)) == (16, 12, 12), (len(nano), len(trans), len(stel))
    nano.sort(key=cc_of)
    for k, w in enumerate(hz_r9.CHARTER_WORDS):
        ct = 'BUILDING_HZ_CHARTER_' + w
        extra = in_city(hz_r9.FIRST_HULL) + gate(30)
        if w == 'ACADEMY':
            extra += ints('CommercePerPopChanges', 'iCommerce', [0, 20, 0, 0])
        if w == 'GRANARY':
            extra += ints('YieldChanges', 'iYield', [5, 0, 0])
        m.add('REG', nano[k], extra=extra, typ=ct, name='Fixture %s Charter' % w.replace('_', ' ').title())
    steps3 = trans[8:] + stel[:4]
    for k, w in enumerate(hz_r9.CHARTER_WORDS):
        ct = 'BUILDING_HZ_CHARTER_' + w
        prev = ct
        for n, tech in ((1, nano[8 + k]), (2, trans[k]), (3, steps3[k]), (4, stel[4 + k])):
            st = 'BUILDING_HZ_FIXTURE_BG_%s_%d' % (w, n)
            req = in_city(ct) if prev == ct else in_city(ct, prev)
            extra = req + gate({1: 40, 2: 90, 3: 160, 4: 240}[n])
            if w == 'FREE_PORT' and n == 2:
                extra += '<iTradeRoutes>1</iTradeRoutes>'
            m.add('REG', tech, extra=extra, typ=st, name='Fixture %s Step %d' % (w.replace('_', ' ').title(), n))
            prev = st
    m.write()


def gen_bz():
    m = Maker('BZ')
    techs = slot_list('BZ')
    nws = nw_picks(techs)
    plan = ['near'] * 10 + ['TERRAIN_INNER_SOLAR_SYSTEM'] * 8 + ['TERRAIN_OUTER_SOLAR_SYSTEM'] * 8 + \
        ['TERRAIN_TRANSNEPTUNIAN_SPACE'] * 6
    for i, t in enumerate(techs):
        p = plan[i]
        if p == 'near':
            m.add('NW' if i in nws else 'REG', t, cats=['MAPCATEGORY_CISLUNAR'])
        else:
            m.add('NW' if i in nws else 'REG', t, cats=['MAPCATEGORY_SOLAR_SYSTEM'], extra=terrain(p))
    m.write()


def gen_bi():
    m = Maker('BI')
    techs = slot_list('BI')
    nws = nw_picks(techs)
    goods = ['BONUS_HZ_FIXTURE_FOAM', 'BONUS_HZ_FIXTURE_FIBRE']

    def free(bn):
        return '<ExtraFreeBonuses><ExtraFreeBonus><FreeBonus>%s</FreeBonus><iNumFreeBonuses>1</iNumFreeBonuses>' \
               '</ExtraFreeBonus></ExtraFreeBonuses>' % bn
    for i, t in enumerate(techs):
        extra = ''
        if i < 10:
            extra = free('BONUS_HZ_BEAMED_POWER')          # a live resource (round 3, batch OP)
        elif i in (10, 11):
            extra = free(goods[i - 10])
        elif i in (12, 13, 14, 15):
            extra = '<BonusHealthChanges><BonusHealthChange><BonusType>%s</BonusType><iHealthChange>1</iHealthChange>' \
                    '</BonusHealthChange></BonusHealthChanges>' % goods[i % 2]
        m.add('NW' if i in nws else 'REG', t, extra=extra)
    tech = slot_list('BI')[0]
    bon = []
    for g in goods:
        nm = g[len('BONUS_HZ_'):]
        bon.append('<BonusInfo><Type>%s</Type><Description>TXT_KEY_%s</Description><Civilopedia>TXT_KEY_%s_PEDIA'
                   '</Civilopedia><BonusClassType>BONUSCLASS_MANUFACTURED</BonusClassType><ArtDefineTag>ART_DEF_BONUS_HZ_%s'
                   '</ArtDefineTag><TechReveal>%s</TechReveal><TechCityTrade>%s</TechCityTrade></BonusInfo>'
                   % (g, g, g, nm, tech, tech))
        m.texts += [('TXT_KEY_' + g, 'Fixture Good %s' % nm.title().replace('_', ' ')), ('TXT_KEY_%s_PEDIA' % g, PEDIA)]
        m.art.append(('hz_' + nm.lower(), 'icon', g))
    m.write({'Modules/Horizons/Horizons_BI_CIV4BonusInfos.xml':
             "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BonusInfos xmlns=\"x-schema:../../XML/Schema/"
             "C2C_CIV4TerrainSchema.xml\"><BonusInfos>\n%s\n</BonusInfos></Civ4BonusInfos>\n" % '\n'.join(bon)})


def gen_bh():
    m = Maker('BH')
    techs = slot_list('BH')
    nws = nw_picks(techs)
    for i, t in enumerate(techs):
        extra = ''
        if i < 8:
            extra = ints('YieldChanges', 'iYield', [15, 0, 0])            # 8 x 15 = 120 food: the batch cap
        elif i in (8, 9):
            extra = '<iHappinessPercentPerPopulation>2</iHappinessPercentPerPopulation>'
        elif i in (10, 11):
            extra = '<iHealthPercentPerPopulation>2</iHealthPercentPerPopulation>'
        m.add('NW' if i in nws else 'REG', t, extra=extra)
    m.write()


def gen_bx():
    m = Maker('BX')
    techs = [t for t, d in DEPTH.items() if d['era'] == 'Nanotech' and hz_r9._int(d.get('orb_wonders')) == 0][:16]
    for i, t in enumerate(techs):
        extra = ints('CommercePerPopChanges', 'iCommerce', [0, 50, 0, 0]) if i < 2 else ''
        m.add('WW', t, extra=extra)
    m.write()


def gen_br():
    m = Maker('BR')
    tech = [t for t, d in DEPTH.items() if d['era'] == 'Nanotech'][3]
    res = [('BONUS_HZ_FIXTURE_LODE', 'TERRAIN_INNER_SOLAR_SYSTEM'), ('BONUS_HZ_FIXTURE_DRIFT', 'TERRAIN_CISLUNAR_SPACE')]
    bon, arts, imps, builds = [], [], [], []
    for b, ter in res:
        nm = b[len('BONUS_HZ_'):]
        bon.append('<BonusInfo><Type>%s</Type><Description>TXT_KEY_%s</Description><Civilopedia>TXT_KEY_%s_PEDIA'
                   '</Civilopedia><BonusClassType>BONUSCLASS_MISC</BonusClassType><ArtDefineTag>ART_DEF_BONUS_HZ_%s'
                   '</ArtDefineTag><TechReveal>%s</TechReveal><TechCityTrade>%s</TechCityTrade>'
                   '<YieldChanges><iYieldChange>0</iYieldChange><iYieldChange>1</iYieldChange><iYieldChange>1</iYieldChange></YieldChanges>'
                   '<iPlacementOrder>9</iPlacementOrder><iConstAppearance>50</iConstAppearance>'
                   '<Rands><iRandApp1>10</iRandApp1><iRandApp2>10</iRandApp2><iRandApp3>0</iRandApp3><iRandApp4>0</iRandApp4></Rands>'
                   '<iTilesPer>32</iTilesPer><TerrainBooleans><TerrainBoolean><TerrainType>%s</TerrainType>'
                   '<bTerrain>1</bTerrain></TerrainBoolean></TerrainBooleans></BonusInfo>' % (b, b, b, nm, tech, tech, ter))
        arts.append('<BonusArtInfo><Type>ART_DEF_BONUS_HZ_%s</Type><fScale>1.0</fScale><fInterfaceScale>1.0'
                    '</fInterfaceScale><NIF>Art/Terrain/Horizons/hz_bn_%s/hz_bn_%s.nif</NIF><KFM/>'
                    '<Button>Art/Interface/Buttons/Horizons/hz_bonus_%s.dds</Button><FontButtonIndex>-364</FontButtonIndex>'
                    '</BonusArtInfo>' % (nm, nm.lower(), nm.lower(), nm.lower()))
        m.texts += [('TXT_KEY_' + b, 'Fixture Lode %s' % nm.title().replace('_', ' ')), ('TXT_KEY_%s_PEDIA' % b, PEDIA)]
        m.art += [('hz_bonus_' + nm.lower(), 'icon', b), ('hz_bn_' + nm.lower(), 'model', b),
                  ('hz_glyph_' + nm.lower(), 'glyph', b)]
        m.add('REG', tech, extra='<PrereqVicinityBonuses><VicinityBonus>%s</VicinityBonus></PrereqVicinityBonuses>' % b)
    m.write({'Modules/Horizons/Horizons_BR_CIV4BonusInfos.xml':
             "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4BonusInfos xmlns=\"x-schema:../../XML/Schema/"
             "C2C_CIV4TerrainSchema.xml\"><BonusInfos>\n%s\n</BonusInfos></Civ4BonusInfos>\n" % '\n'.join(bon),
             'Modules/Horizons/Horizons_BR_CIV4ArtDefines_Bonus.xml':
             "<?xml version='1.0' encoding='UTF-8'?>\n<Civ4ArtDefines xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-"
             "instance\" xsi:noNamespaceSchemaLocation=\"../../Xml/Schema/Caveman2Cosmos.xsd\"><BonusArtInfos>\n%s\n"
             "</BonusArtInfos></Civ4ArtDefines>\n" % '\n'.join(arts),
             'prospectors_BR.md': '# fixture\n'})


if __name__ == '__main__':
    for f in (gen_bs, gen_bg, gen_bz, gen_bi, gen_bh, gen_bx, gen_br):
        f()
    print('wrote %s' % OUT)
