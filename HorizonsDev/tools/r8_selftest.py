# -*- coding: utf-8 -*-
"""Self-test of the round-8 validator: a GOOD fixture world (one batch folder per new kind, entries taken from the
facts files' templates or cloned from live entries) must validate with 0 errors and no R8 warning; then every
fault case - a copy of the world with ONE thing broken - must produce the message of its rule.

    python content\\r8\\tools_wip\\r8_selftest.py            build fixtures\\, run all cases, print the table
    python content\\r8\\tools_wip\\r8_selftest.py --good     only the good world (prints every message)
    python content\\r8\\tools_wip\\r8_selftest.py --case X   only the cases whose name contains X (prints messages)

The fixture world is written to content\\r8\\tools_wip\\fixtures\\ (staging\\<B>\\..., r8\\ with its own plan and
civics plan); each case breaks it in place and it is restored byte for byte after the case. The validator runs in
this process with HZ\\staging and the plan files pointed at the fixture world. Nothing outside tools_wip is written.
"""
import collections
import copy
import contextlib
import csv
import io
import json
import os
import re
import shutil
import sys
import time

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r8                     # noqa: E402
import validate_r8 as V8         # noqa: E402  (applies its patches to the live validator on import)
import hz_validate_r8 as R8      # noqa: E402

HV, V7 = V8.HV, V8.V7
FIX = os.path.join(hz_r8.R8, 'tools_wip', 'fixtures')
CASES_DIR = os.path.join(FIX, '_cases')

ERA_CC = {'PREHISTORIC': 5, 'ANCIENT': 20, 'CLASSICAL': 35, 'MEDIEVAL': 48, 'RENAISSANCE': 60, 'INDUSTRIAL': 70,
          'ATOMIC': 84, 'INFORMATION': 100, 'NANOTECH': 115, 'TRANSHUMAN': 130, 'STELLAR': 140}
SOL = list(R8.SOL_CATEGORIES)


# ============================================================================ helpers
def mk(tag, val):
    e = etree.Element(tag)
    if isinstance(val, (list, tuple)):
        for t, v in val:
            e.append(mk(t, v))
    else:
        e.text = str(val)
    return e


def strip_ns(el):
    """a copy of a live element without namespaces and comments"""
    e = etree.Element(R8.ln(el))
    e.text = el.text if not len(el) else None
    for c in el:
        if R8.ln(c) is None:
            continue
        e.append(strip_ns(c))
    return e


def clone(kind, live_type, subs=(), drop=(), sets=()):
    """a live entry, its text with the substitutions applied, tags dropped and set (tag, value-or-pairs)"""
    src = R8.live_by_type(kind).get(live_type)
    if src is None:
        raise SystemExit('fixture source %s %s not found in the live game' % (kind, live_type))
    s = etree.tostring(strip_ns(src), encoding='unicode')
    for a, b in subs:               # whole values only (UNIT_X must not touch ART_DEF_UNIT_X)
        s = s.replace('>%s<' % a, '>%s<' % b)
    e = etree.fromstring(s)
    for t in drop:
        for c in list(e):
            if c.tag == t:
                e.remove(c)
    for t, v in sets:
        new = mk(t, v)
        old = [c for c in e if c.tag == t]
        if old:
            e.replace(old[0], new)
        else:
            e.append(new)
    return e


FILE_ROOT = dict((k, ('CIV4' + v[1][4:], v[1], v[2])) for k, v in hz_r8.KINDS8.items())


class World(object):
    def __init__(self):
        self.files = collections.OrderedDict()     # (batch, file name) -> (root element, list element)
        self.texts = collections.defaultdict(collections.OrderedDict)    # batch -> key -> english
        self.names = {}                                                  # text key -> display name

    def add(self, batch, kind, entry, merge=False):
        froot, root_el, list_el = FILE_ROOT[kind]
        fn = '%sHorizons_%s_%s.xml' % ('zDepend_' if merge else '', batch, froot)
        key = (batch, fn)
        if key not in self.files:
            r = etree.Element(root_el)
            li = etree.SubElement(r, list_el)
            self.files[key] = (r, li)
        self.files[key][1].append(entry)
        return entry

    def text(self, batch, key, eng):
        self.texts[batch][key] = eng

    def write(self, base, live_keys):
        if os.path.isdir(base):
            shutil.rmtree(base)
        for (b, fn), (r, li) in self.files.items():
            d = os.path.join(base, 'staging', b, 'Modules', 'Horizons')
            os.makedirs(d, exist_ok=True)
            etree.ElementTree(r).write(os.path.join(d, fn), encoding='UTF-8', xml_declaration=True, pretty_print=True)
        # texts: every new TXT_KEY_ a batch's entries name, plus the explicit ones
        for (b, fn), (r, li) in self.files.items():
            for el in r.iter():
                v = (el.text or '').strip()
                if v.startswith('TXT_KEY_') and not len(el) and v not in live_keys:
                    self.texts[b].setdefault(v, None)
        for b, keys in self.texts.items():
            root = etree.Element('Civ4GameText', nsmap={None: 'http://www.firaxis.com'})
            ns = '{http://www.firaxis.com}'
            for k, eng in keys.items():
                if eng is None:
                    eng = default_text(k, self.names)
                t = etree.SubElement(root, ns + 'TEXT')
                etree.SubElement(t, ns + 'Tag').text = k
                etree.SubElement(t, ns + 'English').text = eng
            d = os.path.join(base, 'staging', b, 'XML', 'GameText', 'Modules', 'Horizons')
            os.makedirs(d, exist_ok=True)
            etree.ElementTree(root).write(os.path.join(d, 'Horizons_%s_CIV4GameText.xml' % b), encoding='UTF-8',
                                          xml_declaration=True, pretty_print=True)


PEDIA = ('This fixture entry exists only to prove the round-eight validator. It describes nothing real and is never '
         'installed. The words below are padding so that the text has the length the guide asks for a pedia page, '
         'which is between ninety and one hundred and fifty words for a civic and about the same for a building. '
         'A real entry would tell what the thing was, where and when it was made, who made it and what it changed '
         'for the people who lived with it, in plain sentences and with true dates. This one only counts its own '
         'words and keeps going until there are enough of them to satisfy the length rule of the validator, and '
         'then it stops.')


def default_text(k, names):
    if k in names:
        return names[k]
    for suf, txt_ in (('_PEDIA', PEDIA), ('_STRATEGY', 'A fixture of the validator self-test.'),
                      ('_HELP', 'Granted when the fixture condition holds; it never is.'),
                      ('_QUOTE', '"A fixture." - Nobody'), ('_ADJECTIVE', 'Fixtural')):
        if k.endswith(suf):
            return txt_
    # a unique name made of the key's words
    words = k.replace('TXT_KEY_', '').split('_')
    words = [w for w in words if w not in ('HZ', 'BUILDING', 'UNIT', 'PROJECT', 'VOTE', 'PROMOTION', 'PROMOTIONLINE',
                                           'UNITCOMBAT', 'RELIGION', 'CORPORATION', 'SPECIALIST', 'PROPERTY',
                                           'ESPIONAGE', 'MISSION', 'IMPROVEMENT', 'BUILD', 'ROUTE', 'FEATURE', 'SPAWN',
                                           'CIVIC', 'CIVICOPTION', 'VICTORY', 'TECH', 'DIPLOVOTE')]
    return 'Qvarn ' + ' '.join(w.title() for w in words)


# ============================================================================ the good world
def plan_rows():
    rows = []
    for r in hz_r8.read_tsv(os.path.join(hz_r8.HZ, 'content', 'r8', 'TECH_DRAFT_R8.tsv')) or []:
        cc = ERA_CC.get(r['era'].upper(), 100)
        rows.append([r['thread'], r['type'], r['name'], r['era'].upper(), '', '', '', str(cc), '', '', '', '', '8'])
    rows.append(['FA', 'TECH_HZ_FIXTURE_DREAMING', 'Qvarn Fixture Dreaming', 'PREHISTORIC', '', '', '', '5', '', '',
                 '', 'founding technology of the fixture religion', '8'])
    return rows


def build_world(R):
    W = World()
    cb = R['cost_base']
    plan = dict((r[1], r) for r in plan_rows())

    def cost(tech, mult=1):
        return cb[int(plan[tech][7])] * mult

    T_CL1, T_CL2 = 'TECH_HZ_CATOPTRICS', 'TECH_HZ_SPECTROSCOPY'
    T_EXO = 'TECH_HZ_EXO_EARTH_IMAGING'
    T_DV = 'TECH_HZ_INTERSTELLAR_PRECURSORS'
    T_DV2 = 'TECH_HZ_WORLDSHIP_SOCIETIES'
    T_DC = 'TECH_HZ_STELLAR_COMMONS'
    T_CD = 'TECH_HZ_CENSUS'
    T_INFO = [t for t, r in plan.items() if r[3] == 'INFORMATION'][0]
    T_MED = [t for t, r in plan.items() if r[3] == 'MEDIEVAL'][0]
    for t in (T_CL1, T_CL2, T_EXO, T_DV, T_DV2, T_DC, T_CD):
        if t not in plan:
            raise SystemExit('fixture technology %s is not in the draft any more' % t)
    earth = ('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')])
    solar = ('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_SOLAR_SYSTEM')])
    allsol = ('MapCategoryTypes', [('MapCategoryType', c) for c in SOL])

    def bld(t, extra, cats=earth, tech=None, mult=1, c=None):
        pairs = [('Type', t), cats, ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t),
                 ('ArtDefineTag', 'ART_DEF_' + t)]
        if tech:
            pairs.append(('PrereqTech', tech))
        pairs += extra
        if c is not None:
            pairs.append(('iCost', c))
        elif tech:
            pairs.append(('iCost', cost(tech, mult)))
        return mk('BuildingInfo', pairs)

    def threshold(v):
        return ('VictoryThresholds', [('VictoryThreshold', [('VictoryType', v), ('iThreshold', 1)])])

    def needs(*bs, n=1):
        return ('PrereqAmountBuildings', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)])
                                          for b in bs])

    # ---- CL: a thread with its capstone (rules B7, B8)
    W.add('CL', 'BuildingInfo', bld('BUILDING_HZ_FIX_LENS_SHOP', [], tech=T_CL1))
    cap = bld('BUILDING_HZ_CAPSTONE_LENS', [
        ('iMaxPlayerInstances', 1), needs('BUILDING_HZ_FIX_LENS_SHOP', n=2), ('bNeverCapture', 1),
        ('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_LENS')])])],
        tech=T_CL2, mult=2)
    fp = cap.find('FreePromoTypes')         # schema order: FreePromoTypes right before MapCategoryTypes (R8-B16)
    cap.remove(fp)
    cap.insert(list(cap).index(cap.find('MapCategoryTypes')), fp)
    W.add('CL', 'BuildingInfo', cap)
    # ---- DV: the Voyage's stations and a project chain (rules V8, B1-B6, P1-P8)
    st = 'BUILDING_HZ_VOYAGE_'
    W.add('DV', 'BuildingInfo', bld(st + 'CARTOGRAPHY', [
        ('iMaxPlayerInstances', 1), needs('BUILDING_HZ_CAPSTONE_LENS', 'BUILDING_HZ_CAPSTONE_WING'),
        ('bNeverCapture', 1), threshold('VICTORY_HZ_VOYAGE')], tech=T_EXO, mult=2))
    W.add('DV', 'BuildingInfo', bld(st + 'PRECURSORS', [
        ('iMaxPlayerInstances', 1), needs(st + 'CARTOGRAPHY'), ('bNeverCapture', 1), threshold('VICTORY_HZ_VOYAGE')],
        tech=T_DV, mult=2))
    for m in ('FLEET_AWAY', 'LANDFALL'):
        W.add('DV', 'BuildingInfo', mk('BuildingInfo', [
            ('Type', st + m), allsol, ('Description', 'TXT_KEY_%s%s' % (st, m)),
            ('Civilopedia', 'TXT_KEY_%s%s_PEDIA' % (st, m)), ('Help', 'TXT_KEY_%s%s_HELP' % (st, m)),
            ('ArtDefineTag', 'ART_DEF_%s%s' % (st, m)), ('iCost', -1), ('bNeverCapture', 1), ('bNukeImmune', 1),
            threshold('VICTORY_HZ_VOYAGE')]))
    W.add('DV', 'BuildingInfo', bld(st + 'FINALE', [
        ('iMaxGlobalInstances', 1), ('MovieDefineTag', 'ART_DEF_MOVIE_HZ_VOYAGE_FINALE'),
        needs(st + 'CARTOGRAPHY', st + 'PRECURSORS', st + 'FLEET_AWAY', st + 'LANDFALL'),
        ('bForceNoPrereqScaling', 1), ('iHurryCostModifier', 10000), ('iConquestProb', 100), ('iGlobalHappiness', 2),
        threshold('VICTORY_HZ_VOYAGE')], cats=solar, tech=T_DV2, c=150000))
    for t, (b, n, nm, kind) in hz_r8.STATIONS.items():
        if b == 'DV':
            W.names['TXT_KEY_' + t] = nm
    for i in (1, 2, 3):
        t = 'PROJECT_HZ_DV_STAGE_%d' % i
        pairs = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t),
                 ('TechPrereq', T_DV if i == 1 else T_DV2), ('iMaxTeamInstances', 1),
                 ('iCost', cost(T_DV if i == 1 else T_DV2, 8)), ('iGlobalHappiness', 1), solar]
        if i > 1:
            pairs.append(('PrereqProjects', [('PrereqProject', [('ProjectType', 'PROJECT_HZ_DV_STAGE_%d' % (i - 1)),
                                                                ('iNeeded', 1)])]))
        pairs.append(('Button', 'Art/Interface/Buttons/Horizons/hz_proj_dv_stage_%d.dds' % i))
        W.add('DV', 'ProjectInfo', mk('ProjectInfo', pairs))
    # ---- DA: victories (rules V1-V5, V9)
    for v in ('VOYAGE', 'CHRONICLE'):
        t = 'VICTORY_HZ_' + v
        pairs = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t)]
        if v == 'CHRONICLE':
            pairs += [('CityCulture', 'CULTURELEVEL_LEGENDARY'), ('iNumCultureCities', 3)]
        W.add('DA', 'VictoryInfo', mk('VictoryInfo', pairs))
    # ---- DC: the Sol Assembly (rules B11, VS1-VS4, VO1-VO5)
    W.add('DC', 'BuildingInfo', bld('BUILDING_HZ_SOL_ASSEMBLY', [
        ('iMaxGlobalInstances', 1), ('MovieDefineTag', 'ART_DEF_MOVIE_HZ_SOL_ASSEMBLY'), ('iConquestProb', 100),
        ('DiploVoteType', 'DIPLOVOTE_HZ_SOL_ASSEMBLY'), ('bForceTeamVoteEligible', 1), ('iHurryCostModifier', 10000)],
        cats=solar, tech=T_DC, mult=6))
    W.add('DC', 'VoteSourceInfo', mk('VoteSourceInfo', [
        ('Type', 'DIPLOVOTE_HZ_SOL_ASSEMBLY'), ('Description', 'TXT_KEY_BUILDING_HZ_SOL_ASSEMBLY'),
        ('PopupText', 'TXT_KEY_POPUP_CHOOSE_ELECTION'), ('SecretaryGeneralText', 'TXT_KEY_HZ_SOL_ASSEMBLY_SPEAKER'),
        ('iVoteInterval', 5), ('FreeSpecialist', 'NONE'), ('Civic', 'NONE'), ('ReligionYields', ''),
        ('ReligionCommerces', '')]))
    dv = ('DiploVotes', [('DiploVote', [('DiploVoteType', 'DIPLOVOTE_HZ_SOL_ASSEMBLY'), ('bValid', 1)])])
    W.add('DC', 'VoteInfo', mk('VoteInfo', [('Type', 'VOTE_HZ_FIRST_SPEAKER'), ('Description', 'TXT_KEY_VOTE_HZ_FIRST_SPEAKER'),
                                            ('iPopulationThreshold', 75), ('iMinVoters', 3), ('bSecretaryGeneral', 1), dv]))
    W.add('DC', 'VoteInfo', mk('VoteInfo', [('Type', 'VOTE_HZ_CHARTER_TRADE'), ('Description', 'TXT_KEY_VOTE_HZ_CHARTER_TRADE'),
                                            ('iPopulationThreshold', 51), ('iMinVoters', 3), ('bFreeTrade', 1), dv]))
    # ---- NS: a unit combat, a line and its ranks (rules NC1, NL1-2, N1-N6)
    W.add('NS', 'UnitCombatInfo', mk('UnitCombatInfo', [
        ('Type', 'UNITCOMBAT_HZ_SPACE_HULL'), ('Description', 'TXT_KEY_UNITCOMBAT_HZ_SPACE_HULL'),
        ('Button', 'Art/Interface/Buttons/Horizons/hz_ucombat_space_hull.dds')]))
    W.add('NS', 'PromotionLineInfo', mk('PromotionLineInfo', [
        ('Type', 'PROMOTIONLINE_HZ_GUNNERY'), ('Description', 'TXT_KEY_PROMOTIONLINE_HZ_GUNNERY'),
        ('Button', 'Art/Interface/Buttons/Horizons/hz_promo_gunnery1.dds'),
        ('UnitCombatPrereqTypes', [('UnitCombatPrereqType', 'UNITCOMBAT_HZ_SPACE_HULL')])]))
    for n in (1, 2):
        pairs = [('Type', 'PROMOTION_HZ_GUNNERY%d' % n), ('Description', 'TXT_KEY_PROMOTION_HZ_GUNNERY%d' % n),
                 ('Sound', 'AS2D_IF_LEVELUP')]
        if n > 1:
            pairs.append(('PromotionPrereq', 'PROMOTION_HZ_GUNNERY%d' % (n - 1)))
        pairs += [('PromotionLine', 'PROMOTIONLINE_HZ_GUNNERY'), ('iLinePriority', n), ('iCombatPercent', 10),
                  ('Button', 'Art/Interface/Buttons/Horizons/hz_promo_gunnery%d.dds' % n)]
        W.add('NS', 'PromotionInfo', mk('PromotionInfo', pairs))
    # ---- NT: the twenty traditions (rule N7)
    for w in hz_r8.THREAD_WORDS:
        t = 'PROMOTION_HZ_TRADITION_' + w
        W.add('NT', 'PromotionInfo', mk('PromotionInfo', [
            ('Type', t), ('Description', 'TXT_KEY_' + t), ('Sound', 'AS2D_IF_LEVELUP'), ('iCombatPercent', 5),
            ('UnitCombats', [('UnitCombat', [('UnitCombatType', 'UNITCOMBAT_COMBATANT'), ('bUnitCombat', 1)])]),
            ('Button', 'Art/Interface/Buttons/Horizons/hz_promo_tradition_%s.dds' % w.lower())]))
    # ---- FA: a religion with missionary, temple, shrine and the prophet merge (rules F1-F8)
    rel = 'RELIGION_HZ_DREAMING'
    W.add('FA', 'ReligionInfo', mk('ReligionInfo', [
        ('Type', rel), ('Description', 'TXT_KEY_TECH_HZ_FIXTURE_DREAMING'),
        ('Adjective', 'TXT_KEY_TECH_HZ_FIXTURE_DREAMING_ADJECTIVE'),
        ('Civilopedia', 'TXT_KEY_TECH_HZ_FIXTURE_DREAMING_PEDIA'), ('TechPrereq', 'TECH_HZ_FIXTURE_DREAMING'),
        ('FreeUnit', 'UNIT_HZ_FIX_MISSIONARY'), ('iFreeUnits', 1), ('iSpreadFactor', 20), ('iTGAIndex', 29),
        ('GlobalReligionCommerces', [('iGlobalReligionCommerce', 1), ('iGlobalReligionCommerce', 0),
                                     ('iGlobalReligionCommerce', 1)]),
        ('HolyCityCommerces', [('iHolyCityCommerce', 0), ('iHolyCityCommerce', 0), ('iHolyCityCommerce', 3)]),
        ('StateReligionCommerces', [('iStateReligionCommerce', 0), ('iStateReligionCommerce', 0),
                                    ('iStateReligionCommerce', 1)]),
        ('Button', 'Art/Interface/Buttons/Horizons/hz_rel_dreaming.dds'),
        ('TechButton', 'Art/Interface/Buttons/Horizons/hz_rel_dreaming.dds'),
        ('GenericTechButton', 'Art/Interface/Buttons/Horizons/hz_rel_dreaming.dds'),
        ('MovieFile', 'Art/Cutscene/Druid_Generic_Found.nif'), ('MovieSound', 'AS2D_BUILD_SHINTO_MOVIE'),
        ('Sound', 'AS2D_BUILD_SHINTO'),
        ('Flavors', [('Flavor', [('FlavorType', 'FLAVOR_RELIGION'), ('iFlavor', 2)])])]))
    W.names['TXT_KEY_TECH_HZ_FIXTURE_DREAMING'] = 'Qvarn Fixture Dreaming'
    subs = (('RELIGION_SHINTO', rel), ('BUILDING_SHINTO_MONASTERY', 'BUILDING_HZ_FIX_TEMPLE'))
    temple = clone('BuildingInfo', 'BUILDING_SHINTO_TEMPLE', subs, sets=(
        ('Type', 'BUILDING_HZ_FIX_TEMPLE'), ('Description', 'TXT_KEY_BUILDING_HZ_FIX_TEMPLE'),
        ('Civilopedia', 'TXT_KEY_BUILDING_HZ_FIX_TEMPLE_PEDIA'), ('ArtDefineTag', 'ART_DEF_BUILDING_HZ_FIX_TEMPLE')))
    W.add('FA', 'BuildingInfo', temple)
    shrine = clone('BuildingInfo', 'BUILDING_THE_ISE_JINGU', subs, sets=(
        ('Type', 'BUILDING_HZ_FIX_SHRINE'), ('Description', 'TXT_KEY_BUILDING_HZ_FIX_SHRINE'),
        ('Civilopedia', 'TXT_KEY_BUILDING_HZ_FIX_SHRINE_PEDIA'), ('ArtDefineTag', 'ART_DEF_BUILDING_HZ_FIX_SHRINE'),
        ('MovieDefineTag', 'ART_DEF_MOVIE_HZ_FIX_SHRINE')))
    W.add('FA', 'BuildingInfo', shrine)
    W.add('FA', 'UnitInfo', clone('UnitInfo', 'UNIT_SHINTO_MISSIONARY', subs + (('UNIT_SHINTO_MISSIONARY', 'UNIT_HZ_FIX_MISSIONARY'),), sets=(
        ('Description', 'TXT_KEY_UNIT_HZ_FIX_MISSIONARY'), ('Civilopedia', 'TXT_KEY_UNIT_HZ_FIX_MISSIONARY_PEDIA'))))
    W.add('FA', 'UnitInfo', mk('UnitInfo', [
        ('Type', 'UNIT_PROPHET'),
        ('ReligionSpreads', [('ReligionSpread', [('ReligionType', rel), ('iReligionSpread', 100)])]),
        ('Buildings', [('BuildingType', 'BUILDING_HZ_FIX_SHRINE')]), ('FormationType', 'FORMATION_TYPE_DEFAULT')]),
        merge=True)
    # ---- FC: a corporation, its HQ, executive and the merchant merge (rules FC1-FC4)
    corp = 'CORPORATION_HZ_FIX_GUILD'
    W.add('FC', 'CorporationInfo', mk('CorporationInfo', [
        ('Type', corp), ('Description', 'TXT_KEY_' + corp), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % corp),
        ('TechPrereq', 'NONE'), ('iSpreadFactor', 200), ('iSpreadCost', 50), ('iMaintenance', 100), ('iTGAIndex', 23),
        ('PrereqBonuses', [('BonusType', 'BONUS_FUR')]),
        ('HeadquarterCommerces', [('iHeadquarterCommerce', 4), ('iHeadquarterCommerce', 0), ('iHeadquarterCommerce', 0)]),
        ('BonusProduced', 'NONE'),
        ('CommercesProduced', [('iCommerceProduced', 100), ('iCommerceProduced', 0), ('iCommerceProduced', 0)]),
        ('YieldsProduced', [('iYieldProduced', 0), ('iYieldProduced', 0), ('iYieldProduced', 0)]),
        ('Button', 'Art/Interface/Buttons/Horizons/hz_corp_fix_guild.dds'), ('MovieFile', 'NONE'),
        ('MovieSound', 'NONE'), ('Sound', 'AS2D_BUILD_BANK'), ('iSpread', 60)]))
    csubs = (('CORPORATION_MOONBEAN', corp), ('BUILDING_HQ_MOONBEAN_COFFEE', 'BUILDING_HZ_FIX_GUILD_HQ'),
             ('UNIT_MOONBEAN_EXECUTIVE', 'UNIT_HZ_FIX_EXECUTIVE'))
    W.add('FC', 'BuildingInfo', clone('BuildingInfo', 'BUILDING_HQ_MOONBEAN_COFFEE', csubs, sets=(
        ('Description', 'TXT_KEY_BUILDING_HZ_FIX_GUILD_HQ'), ('Civilopedia', 'TXT_KEY_BUILDING_HZ_FIX_GUILD_HQ_PEDIA'),
        ('ArtDefineTag', 'ART_DEF_BUILDING_HZ_FIX_GUILD_HQ'), ('MovieDefineTag', 'ART_DEF_MOVIE_HZ_FIX_GUILD_HQ'))))
    W.add('FC', 'UnitInfo', clone('UnitInfo', 'UNIT_MOONBEAN_EXECUTIVE', csubs, sets=(
        ('Description', 'TXT_KEY_UNIT_HZ_FIX_EXECUTIVE'), ('Civilopedia', 'TXT_KEY_UNIT_HZ_FIX_EXECUTIVE_PEDIA'))))
    W.add('FC', 'UnitInfo', mk('UnitInfo', [('Type', 'UNIT_MERCHANT'),
                                           ('Buildings', [('BuildingType', 'BUILDING_HZ_FIX_GUILD_HQ')]),
                                           ('FormationType', 'FORMATION_TYPE_DEFAULT')]), merge=True)
    # ---- YS + CD: a specialist and a building that gives its slot (rules YS1-YS5, B9)
    W.add('YS', 'SpecialistInfo', mk('SpecialistInfo', [
        ('Type', 'SPECIALIST_HZ_ENVOY'), ('Description', 'TXT_KEY_SPECIALIST_HZ_ENVOY'),
        ('Civilopedia', 'TXT_KEY_SPECIALIST_HZ_ENVOY_PEDIA'),
        ('Texture', 'Art/Interface/Buttons/Horizons/hz_spec_envoy.dds'), ('bVisible', 1),
        ('Categories', [('Category', 'CATEGORY_ASSIGNABLE_SPECIALISTS')]),
        ('GreatPeopleUnitType', 'UNIT_GREAT_STATESMAN'), ('iGreatPeopleRateChange', 3),
        ('Yields', [('iYield', 0), ('iYield', 0), ('iYield', 0)]),
        ('Commerces', [('iCommerce', 0), ('iCommerce', 1), ('iCommerce', 2), ('iCommerce', 1)]),
        ('Button', 'Art/Interface/Buttons/Horizons/hz_spec_envoy.dds')]))
    W.add('CD', 'BuildingInfo', bld('BUILDING_HZ_FIX_CHANCERY', [
        ('SpecialistCounts', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_HZ_ENVOY'),
                                                   ('iSpecialistCount', 1)])])], tech=T_CD))
    # ---- YP: the new property with seven levels, and a merge entry for tourism (rules YP1-YP8, YPM)
    lv = [('EXPOSED', -2000000, -900), ('UNREADY', -899, -400), ('WATCHFUL', 100, 299), ('PREPARED', 300, 699),
          ('RESILIENT', 700, 1199), ('STEADFAST', 1200, 1999), ('UNSHAKABLE', 2000, 2000000)]
    p = 'PROPERTY_HZ_PREPAREDNESS'
    W.add('YP', 'PropertyInfo', mk('PropertyInfo', [
        ('Type', p), ('Description', 'TXT_KEY_' + p), ('ValueDisplayText', 'TXT_KEY_%s_DISPLAY' % p),
        ('ChangeDisplayText', 'TXT_KEY_%s_CHANGE' % p), ('ChangeAllCitiesDisplayText', 'TXT_KEY_%s_CHANGE_ALL_CITIES' % p),
        ('PrereqMinDisplayText', 'TXT_KEY_%s_PREREQ_MIN' % p), ('PrereqMaxDisplayText', 'TXT_KEY_%s_PREREQ_MAX' % p),
        ('bSourceDrain', 1), ('iAIWeight', 40), ('AIScaleType', 'AISCALE_CITY'), ('iOperationalRangeMin', -1000),
        ('iOperationalRangeMax', 2500), ('FontButtonIndex', 16),
        ('PropertyManipulators', [('PropertySource', [
            ('PropertySourceType', 'PROPERTYSOURCE_DECAY'), ('PropertyType', p), ('GameObjectType', 'GAMEOBJECT_CITY'),
            ('iPercent', 3)])]),
        ('PropertyBuildings', [('PropertyBuilding', [('BuildingType', 'BUILDING_HZ_FIX_PREP_' + n), ('iMinValue', a),
                                                     ('iMaxValue', b)]) for n, a, b in lv])]))
    W.names['TXT_KEY_' + p] = 'Preparedness'
    for n, a, b in lv:
        t = 'BUILDING_HZ_FIX_PREP_' + n
        W.add('YP', 'BuildingInfo', mk('BuildingInfo', [
            ('Type', t), earth, ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t),
            ('ArtDefineTag', 'ART_DEF_' + t), ('PrereqTech', 'TECH_HZ_CENSUS'), ('iCost', -1),
            ('iHappiness', 1 if a > 0 else -1), ('iConquestProb', 100), ('bNukeImmune', 1)]))
    rows = []
    for c in R8.live_by_type('PropertyInfo')['PROPERTY_TOURISM']:
        if R8.ln(c) == 'PropertyBuildings':
            for r in R8.kids(c):
                rows.append(('PropertyBuilding', [(R8.ln(x), R8.txt(x)) for x in R8.kids(r)]))
    rows.append(('PropertyBuilding', [('BuildingType', 'BUILDING_HZ_FIX_TOURISM_ORBITAL'), ('iMinValue', 10),
                                      ('iMaxValue', 100000)]))
    W.add('YP', 'PropertyInfo', mk('PropertyInfo', [('Type', 'PROPERTY_TOURISM'), ('PropertyBuildings', rows)]))
    W.add('YP', 'BuildingInfo', mk('BuildingInfo', [
        ('Type', 'BUILDING_HZ_FIX_TOURISM_ORBITAL'), ('MapCategoryTypes', [('MapCategoryType', c) for c in SOL[1:]]),
        ('Description', 'TXT_KEY_BUILDING_HZ_FIX_TOURISM_ORBITAL'),
        ('Civilopedia', 'TXT_KEY_BUILDING_HZ_FIX_TOURISM_ORBITAL_PEDIA'),
        ('ArtDefineTag', 'ART_DEF_BUILDING_HZ_FIX_TOURISM_ORBITAL'), ('PrereqTech', T_DV), ('iCost', -1),
        ('iHappiness', 1), ('iConquestProb', 100), ('bNukeImmune', 1)]))
    # ---- YE: an espionage mission (rules YE1-YE2), copied field by field from the live template
    W.add('YE', 'EspionageMissionInfo', clone(
        'EspionageMissionInfo', 'ESPIONAGEMISSION_DESTROY_PRODUCTION', sets=(
            ('Type', 'ESPIONAGEMISSION_HZ_FIX_SABOTAGE'), ('Description', 'TXT_KEY_ESPIONAGEMISSION_HZ_FIX_SABOTAGE'),
            ('iCost', 500), ('TechPrereq', T_INFO))))
    # ---- WI: an improvement, a route, their builds, the worker merge, a live improvement merge (rules W1-W6)
    W.add('WI', 'ImprovementInfo', mk('ImprovementInfo', [
        ('Type', 'IMPROVEMENT_HZ_FIX_SALTPAN'), ('Description', 'TXT_KEY_BUILD_HZ_FIX_SALTPAN'),
        ('Civilopedia', 'TXT_KEY_IMPROVEMENT_HZ_FIX_SALTPAN_PEDIA'), ('ArtDefineTag', 'ART_DEF_IMPROVEMENT_FARM'),
        ('PrereqTech', T_MED),
        ('TerrainMakesValids', [('TerrainMakesValid', [('TerrainType', 'TERRAIN_COAST'), ('bMakesValid', 1)])]),
        ('YieldChanges', [('iYieldChange', 1), ('iYieldChange', 0), ('iYieldChange', 1)])]))
    W.add('WI', 'BuildInfo', mk('BuildInfo', [
        ('Type', 'BUILD_HZ_FIX_SALTPAN'), ('Description', 'TXT_KEY_BUILD_HZ_FIX_SALTPAN'), ('PrereqTech', T_MED),
        ('iTime', 500), ('iCost', 30), ('ImprovementType', 'IMPROVEMENT_HZ_FIX_SALTPAN'),
        ('EntityEvent', 'ENTITY_EVENT_BUILD'), ('Button', 'Art/Interface/Buttons/Horizons/hz_impr_fix_saltpan.dds')]))
    W.add('WI', 'RouteInfo', clone('RouteInfo', 'ROUTE_LUNAR_PATH', sets=(
        ('Type', 'ROUTE_HZ_FIX_LANE'), ('Description', 'TXT_KEY_BUILD_HZ_FIX_LANE'), ('iValue', 12))))
    W.add('WI', 'BuildInfo', mk('BuildInfo', [
        ('Type', 'BUILD_HZ_FIX_LANE'), ('Description', 'TXT_KEY_BUILD_HZ_FIX_LANE'), ('PrereqTech', T_DV),
        ('iTime', 800), ('iCost', 30), ('RouteType', 'ROUTE_HZ_FIX_LANE'), ('EntityEvent', 'ENTITY_EVENT_BUILD'),
        ('Button', 'Art/Interface/Buttons/Horizons/hz_impr_fix_lane.dds')]))
    W.add('WI', 'UnitInfo', mk('UnitInfo', [
        ('Type', 'UNIT_WORKER'), ('Builds', [('BuildType', 'BUILD_HZ_FIX_SALTPAN'), ('BuildType', 'BUILD_HZ_FIX_LANE')]),
        ('FormationType', 'FORMATION_TYPE_DEFAULT')]), merge=True)
    W.add('WI', 'ImprovementInfo', mk('ImprovementInfo', [
        ('Type', 'IMPROVEMENT_VENUS_AERIAL_FARM'),
        ('TerrainMakesValids', [('TerrainMakesValid', [('TerrainType', 'TERRAIN_GREEN_MARS'), ('bMakesValid', 1)])])]))
    # ---- WT: a greenery feature (rule W7)
    W.add('WT', 'FeatureInfo', mk('FeatureInfo', [
        ('Type', 'FEATURE_HZ_FIX_LICHEN'), ('Description', 'TXT_KEY_FEATURE_HZ_FIX_LICHEN'),
        ('Civilopedia', 'TXT_KEY_FEATURE_HZ_FIX_LICHEN_PEDIA'), ('ArtDefineTag', 'ART_DEF_FEATURE_VERY_TALL_GRASS'),
        ('YieldChanges', [('iYieldChange', 1), ('iYieldChange', 0), ('iYieldChange', 0)]), ('iMovement', 0),
        ('iSeeThrough', 1), ('iAppearance', -1), ('iGrowth', 2000),
        ('TerrainBooleans', [('TerrainBoolean', [('TerrainType', 'TERRAIN_GREEN_MARS'), ('bTerrain', 1)])])]))
    # ---- WA: an animal and its spawn (rule W8)
    W.add('WA', 'UnitInfo', clone('UnitInfo', 'UNIT_OKAPI', (('UNIT_OKAPI', 'UNIT_HZ_FIX_BEAST'),), sets=(
        ('Description', 'TXT_KEY_UNIT_HZ_FIX_BEAST'), ('Civilopedia', 'TXT_KEY_UNIT_HZ_FIX_BEAST_PEDIA'))))
    W.add('WA', 'SpawnInfo', clone('SpawnInfo', 'SPAWN_OKAPI_NATIVE', (('UNIT_OKAPI', 'UNIT_HZ_FIX_BEAST'),), sets=(
        ('Type', 'SPAWN_HZ_FIX_BEAST'),)))
    # ---- MD: a unit and a unit merge (rules U1-U7)
    W.add('MD', 'UnitInfo', clone('UnitInfo', 'UNIT_RIFLEMAN', (('UNIT_RIFLEMAN', 'UNIT_HZ_FIX_TROOPER'),), sets=(
        ('Description', 'TXT_KEY_UNIT_HZ_FIX_TROOPER'), ('Civilopedia', 'TXT_KEY_UNIT_HZ_FIX_TROOPER_PEDIA'))))
    W.add('MD', 'UnitInfo', mk('UnitInfo', [
        ('Type', 'UNIT_MUSKETMAN'), ('UnitUpgrades', [('UnitType', 'UNIT_HZ_FIX_TROOPER')]),
        ('FormationType', 'FORMATION_TYPE_DEFAULT')]), merge=True)
    # ---- VP: the new civic option and two civics (rules C1, C2) - the civics plan is the fixture's
    W.add('VP', 'CivicOptionInfo', mk('CivicOptionInfo', [('Type', 'CIVICOPTION_HZ_PURPOSE'),
                                                          ('Description', 'TXT_KEY_CIVICOPTION_HZ_PURPOSE')]))
    W.names['TXT_KEY_CIVICOPTION_HZ_PURPOSE'] = 'Purpose'
    W.text('VP', 'TXT_KEY_CIVICOPTION_ABBR_HZ_PURPOSE', 'Purpose')
    for t, tech, eff in (('CIVIC_HZ_FIX_ENDURANCE', None, []),
                         ('CIVIC_HZ_FIX_STRIVING', T_MED, [('iAnarchyLength', 1), ('Upkeep', 'UPKEEP_LOW'),
                                                           ('iCivicHappiness', 1), ('iAIWeight', 3)])):
        n = t[len('CIVIC_HZ_'):]
        pairs = [('CivicOptionType', 'CIVICOPTION_HZ_PURPOSE'), ('Type', t), ('Description', 'TXT_KEY_' + t),
                 ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
                 ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % n.lower())]
        if tech:
            pairs.append(('TechPrereq', tech))
        pairs += eff
        W.add('VP', 'CivicInfo', mk('CivicInfo', pairs))
    W.names['TXT_KEY_CIVIC_HZ_FIX_ENDURANCE'] = 'Qvarn Endurance'
    W.names['TXT_KEY_CIVIC_HZ_FIX_STRIVING'] = 'Qvarn Striving'
    civics_plan = [('VP', 'CIVICOPTION_HZ_PURPOSE', 'CIVIC_HZ_FIX_ENDURANCE', 'Qvarn Endurance', 'Prehistoric', 'NONE'),
                   ('VP', 'CIVICOPTION_HZ_PURPOSE', 'CIVIC_HZ_FIX_STRIVING', 'Qvarn Striving', 'Medieval', T_MED)]
    return W, plan_rows(), civics_plan


def write_world(R):
    W, prows, cplan = build_world(R)
    # thread and destiny batches: their plan technologies' four texts (rule R8-T2)
    batches = sorted(set(b for b, fn in W.files))
    techs = collections.defaultdict(list)
    for r in prows:
        techs[r[0]].append((r[1], r[2]))
    for b in batches:
        if b in hz_r8.THREADS or b in hz_r8.DESTINIES:
            for t, name in techs[b]:
                W.text(b, 'TXT_KEY_' + t, name)
                for suf in ('_PEDIA', '_QUOTE', '_STRATEGY'):
                    W.text(b, 'TXT_KEY_' + t + suf, None)
    W.write(FIX, R['text_keys'])
    # techs_<B>.tsv (R8-T1) and art_<B>.tsv with a row for every picture the XML points at (R8-A1 / A2)
    for b in batches:
        bd = os.path.join(FIX, 'staging', b)
        want = [t for t, n in techs[b]] if (b in hz_r8.THREADS or b in hz_r8.DESTINIES) else []
        if want:
            with io.open(os.path.join(bd, 'techs_%s.tsv' % b), 'w', encoding='utf-8', newline='') as f:
                f.write('type\tadvisor\tflavors\teffects\tquote_source\n')
                for t in want:
                    f.write('%s\tADVISOR_SCIENCE\tFLAVOR_SCIENCE:3\t\tNobody, fixture\n' % t)
        files = [os.path.join(dp, fn) for dp, dn, fs in os.walk(os.path.join(bd, 'Modules')) for fn in fs]
        need = R8.art_needs(b, files, want)
        with io.open(os.path.join(bd, 'art_%s.tsv' % b), 'w', encoding='utf-8', newline='') as f:
            f.write('id\tkind\tsubject\tbrief\n')
            for (i, k), what in need.items():
                f.write('%s\t%s\t%s\tA fixture picture for the validator self-test; nobody paints it.\n' % (i, k, what))
    d = os.path.join(FIX, 'r8')
    os.makedirs(d, exist_ok=True)
    with io.open(os.path.join(d, 'TECH_PLAN_R8.tsv'), 'w', encoding='utf-8', newline='') as f:
        f.write('thread\ttype\tname\tera\tx_new\ty\tcost\tcost_col\tor\tand\trequired_by\tnote\tround\n')
        for r in prows:
            f.write('\t'.join(r) + '\n')
    with io.open(os.path.join(d, 'CIVICS_PLAN_R8.tsv'), 'w', encoding='utf-8', newline='') as f:
        f.write('batch\toption\ttype\tname\tera\ttech\tidea\n')
        for r in cplan:
            f.write('\t'.join(r) + '\tfixture\n')
    return W


# ============================================================================ running the validator in this process
def point_at(base):
    """the validator's staging and plan files -> a fixture world"""
    st = os.path.join(base, 'staging')
    HV.STAGING = st
    V7.STAGING = st
    hz_r8.STAGING = st
    r8 = os.path.join(FIX, 'r8')
    hz_r8.PLAN = os.path.join(r8, 'TECH_PLAN_R8.tsv')
    hz_r8.DRAFT = os.path.join(r8, 'TECH_DRAFT_R8.tsv')
    hz_r8.CIVICS = os.path.join(r8, 'CIVICS_PLAN_R8.tsv')
    for k in list(R8._live):
        if isinstance(k, tuple) and k[0] == 'names_staged':
            del R8._live[k]


def run_batch(base, batch):
    point_at(base)
    V8.RUN.clear()
    V8.RUN.update({'files': [], 'r8': None, 'notes': [], 'own_types': set()})
    V8.RUN['plan'] = hz_r8.load_tech_plan()[0]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = HV.main([os.path.join(base, 'staging', batch)])
    rep = V8.RUN.get('rep')
    return rc, (rep.items if rep else []), buf.getvalue()


# ============================================================================ the fault cases
def _entry(root, t):
    for el in root.iter():
        if R8.ln(el) is not None and len(el) and any(R8.ln(c) == 'Type' and R8.txt(c) == t for c in el):
            return el
    raise KeyError(t)


def m_set(t, tag, val):
    def f(root):
        e = _entry(root, t)
        new = mk(tag, val)
        old = [c for c in e if R8.ln(c) == tag]
        if old:
            e.replace(old[0], new)
        else:
            e.append(new)
    return f


def m_del(t, tag):
    def f(root):
        e = _entry(root, t)
        for c in [c for c in e if R8.ln(c) == tag]:
            e.remove(c)
    return f


def m_text(old, new):
    return ('text', old, new)


def m_entry_dup(t, newtype, changes=()):
    """append a copy of entry t with another Type (and changes)"""
    def f(root):
        e = _entry(root, t)
        c = copy.deepcopy(e)
        for x in c:
            if R8.ln(x) == 'Type':
                x.text = newtype
        e.getparent().append(c)
        for tag, val in changes:
            m_set(newtype, tag, val)(root)
    return f


def m_drop_entry(t):
    def f(root):
        e = _entry(root, t)
        e.getparent().remove(e)
    return f


# case: (name, batch, file name, mutation, expected level, expected rule id / text, expected entry or None)
def cases():
    st = 'BUILDING_HZ_VOYAGE_'
    C = []

    def add(name, batch, fn, mut, level, rid, entry=None):
        C.append((name, batch, fn, mut, level, rid, entry))

    B = lambda b: 'Horizons_%s_CIV4BuildingInfos.xml' % b  # noqa: E731
    # -- file names, roots (G1-G4)
    add('file root misspelt (loader reads nothing)', 'DA', 'Horizons_DA_CIV4VictoryInfo.xml',
        ('rename', 'Horizons_DA_CIV4VictoryInfos.xml'), 'ERROR', 'R8-G1')
    add('wrong root element', 'DA', 'Horizons_DA_CIV4VictoryInfo.xml', m_text('Civ4VictoryInfo>', 'Civ4VictoryInfos>'),
        'ERROR', 'R8-G2')
    add('wrong list element', 'NS', 'Horizons_NS_CIV4UnitCombatInfos.xml', ('text2', '<UnitCombatInfos>', '<UnitCombats>', '</UnitCombatInfos>', '</UnitCombats>'), 'ERROR', 'R8-G2')
    add('file of another batch in the folder', 'NS', 'Horizons_NS_CIV4UnitCombatInfos.xml',
        ('rename', 'Horizons_NT_CIV4UnitCombatInfos.xml'), 'ERROR', 'R8-G3')
    add('Type without the pack prefix', 'NS', 'Horizons_NS_CIV4UnitCombatInfos.xml',
        m_text('UNITCOMBAT_HZ_SPACE_HULL</Type>', 'UNITCOMBAT_SPACE_HULLX</Type>'), 'ERROR', 'R8-G4')
    add('fixed Type in the wrong batch', 'CL', B('CL'), m_entry_dup('BUILDING_HZ_FIX_LENS_SHOP', 'BUILDING_HZ_CAPSTONE_MIND'),
        'ERROR', 'R8-G5', 'BUILDING_HZ_CAPSTONE_MIND')
    add('fixed station name changed', 'DV', 'GAMETEXT', ('gametext', 'TXT_KEY_BUILDING_HZ_VOYAGE_LANDFALL', 'Landfall News'),
        'ERROR', 'R8-G6', st + 'LANDFALL')
    add('name of another round-8 batch', 'CD', 'GAMETEXT', ('gametext', 'TXT_KEY_BUILDING_HZ_FIX_CHANCERY',
                                                           'Qvarn Fix Lens Shop'), 'ERROR', 'R8-G7',
        'BUILDING_HZ_FIX_CHANCERY')
    add('name of the pack (round 1-7)', 'CD', 'GAMETEXT', ('gametext', 'TXT_KEY_BUILDING_HZ_FIX_CHANCERY',
                                                          'Abacus School'), 'ERROR', 'R8-G7', 'BUILDING_HZ_FIX_CHANCERY')
    add('name of a planned technology', 'CD', 'GAMETEXT', ('gametext', 'TXT_KEY_BUILDING_HZ_FIX_CHANCERY', 'Chancery'),
        'ERROR', 'R8-G7', 'BUILDING_HZ_FIX_CHANCERY')
    add('unknown technology still reported', 'CD', B('CD'), m_set('BUILDING_HZ_FIX_CHANCERY', 'PrereqTech',
                                                                 'TECH_HZ_NO_SUCH_THING'), 'ERROR', 'unknown tech')
    # -- victories
    VF = 'Horizons_DA_CIV4VictoryInfo.xml'
    add('victory not one of the four', 'DA', VF, m_entry_dup('VICTORY_HZ_CHRONICLE', 'VICTORY_HZ_EMPIRE'), 'ERROR',
        'R8-V1', 'VICTORY_HZ_EMPIRE')
    add('victory with no condition', 'DA', VF, m_entry_dup('VICTORY_HZ_VOYAGE', 'VICTORY_HZ_GARDEN'), 'ERROR', 'R8-V2',
        'VICTORY_HZ_GARDEN')
    add('victory delayed', 'DA', VF, m_set('VICTORY_HZ_VOYAGE', 'iVictoryDelayTurns', 20), 'ERROR', 'R8-V3',
        'VICTORY_HZ_VOYAGE')
    add('victory by vote', 'DA', VF, m_set('VICTORY_HZ_VOYAGE', 'bDiploVote', 1), 'ERROR', 'R8-V4', 'VICTORY_HZ_VOYAGE')
    add('victory total', 'DA', VF, m_set('VICTORY_HZ_CHRONICLE', 'bTotalVictory', 1), 'ERROR', 'R8-V4',
        'VICTORY_HZ_CHRONICLE')
    add('victory movie that does not exist', 'DA', VF, m_set('VICTORY_HZ_VOYAGE', 'VictoryMovie', 'ART_DEF_MOVIE_NOPE'),
        'WARN', 'R8-V5', 'VICTORY_HZ_VOYAGE')
    add('chronicle without legendary cities', 'DA', VF, m_del('VICTORY_HZ_CHRONICLE', 'CityCulture'), 'WARN', 'R8-V9',
        'VICTORY_HZ_CHRONICLE')
    add('VictoryPrereq on a building', 'DV', B('DV'), m_set(st + 'PRECURSORS', 'VictoryPrereq', 'VICTORY_HZ_VOYAGE'),
        'ERROR', 'R8-V6', st + 'PRECURSORS')
    add('VictoryPrereq on a project', 'DV', 'Horizons_DV_CIV4ProjectInfo.xml',
        m_set('PROJECT_HZ_DV_STAGE_1', 'VictoryPrereq', 'VICTORY_HZ_VOYAGE'), 'ERROR', 'R8-V6', 'PROJECT_HZ_DV_STAGE_1')
    add('project as victory carrier', 'DV', 'Horizons_DV_CIV4ProjectInfo.xml',
        m_set('PROJECT_HZ_DV_STAGE_3', 'VictoryThresholds', [('VictoryThreshold', [('VictoryType', 'VICTORY_HZ_VOYAGE'),
                                                                                 ('iThreshold', 1)])]),
        'ERROR', 'R8-V7', 'PROJECT_HZ_DV_STAGE_3')
    add('station without its threshold', 'DV', B('DV'), m_del(st + 'LANDFALL', 'VictoryThresholds'), 'WARN', 'R8-V8',
        st + 'LANDFALL')
    add('threshold on a non-station', 'CL', B('CL'), m_set('BUILDING_HZ_FIX_LENS_SHOP', 'VictoryThresholds', [
        ('VictoryThreshold', [('VictoryType', 'VICTORY_HZ_VOYAGE'), ('iThreshold', 1)])]), 'WARN', 'R8-V8',
        'BUILDING_HZ_FIX_LENS_SHOP')
    # -- markers, finale, stations, capstones
    add('marker with a cost', 'DV', B('DV'), m_set(st + 'FLEET_AWAY', 'iCost', 5000), 'ERROR', 'R8-B1', st + 'FLEET_AWAY')
    add('marker with a technology', 'DV', B('DV'), m_set(st + 'FLEET_AWAY', 'PrereqTech', 'TECH_HZ_WORLDSHIP_SOCIETIES'),
        'ERROR', 'R8-B1', st + 'FLEET_AWAY')
    add('marker without help text', 'DV', B('DV'), m_del(st + 'LANDFALL', 'Help'), 'ERROR', 'R8-B1', st + 'LANDFALL')
    add('marker capturable', 'DV', B('DV'), m_del(st + 'LANDFALL', 'bNeverCapture'), 'ERROR', 'R8-B1', st + 'LANDFALL')
    add('marker on Earth only', 'DV', B('DV'), m_set(st + 'LANDFALL', 'MapCategoryTypes',
                                                    [('MapCategoryType', 'MAPCATEGORY_EARTH')]), 'WARN', 'R8-B2',
        st + 'LANDFALL')
    add('finale without hurry modifier', 'DV', B('DV'), m_del(st + 'FINALE', 'iHurryCostModifier'), 'ERROR', 'R8-B3',
        st + 'FINALE')
    add('finale missing a station', 'DV', B('DV'), m_set(st + 'FINALE', 'PrereqAmountBuildings', [
        ('PrereqBuilding', [('BuildingType', st + 'CARTOGRAPHY'), ('iNumBuildingNeeded', 1)])]), 'ERROR', 'R8-B3',
        st + 'FINALE')
    add('finale not a world wonder', 'DV', B('DV'), m_del(st + 'FINALE', 'iMaxGlobalInstances'), 'ERROR', 'R8-B3',
        st + 'FINALE')
    add('finale far too cheap', 'DV', B('DV'), m_set(st + 'FINALE', 'iCost', 20000), 'WARN', 'R8-B4', st + 'FINALE')
    add('station 1 without capstones', 'DV', B('DV'), m_del(st + 'CARTOGRAPHY', 'PrereqAmountBuildings'), 'ERROR',
        'R8-B5', st + 'CARTOGRAPHY')
    add('station 1 not a national wonder', 'DV', B('DV'), m_del(st + 'CARTOGRAPHY', 'iMaxPlayerInstances'), 'ERROR',
        'R8-B5', st + 'CARTOGRAPHY')
    add('station 1 on another technology', 'DV', B('DV'), m_set(st + 'CARTOGRAPHY', 'PrereqTech',
                                                               'TECH_HZ_INTERSTELLAR_PRECURSORS'), 'WARN', 'R8-B6',
        st + 'CARTOGRAPHY')
    add('capstone obsoletes', 'CL', B('CL'), m_set('BUILDING_HZ_CAPSTONE_LENS', 'ObsoleteTech', 'TECH_HZ_EXO_EARTH_IMAGING'),
        'ERROR', 'R8-B7', 'BUILDING_HZ_CAPSTONE_LENS')
    add('capstone capturable', 'CL', B('CL'), m_del('BUILDING_HZ_CAPSTONE_LENS', 'bNeverCapture'), 'ERROR', 'R8-B7',
        'BUILDING_HZ_CAPSTONE_LENS')
    add('capstone without its tradition', 'CL', B('CL'), m_del('BUILDING_HZ_CAPSTONE_LENS', 'FreePromoTypes'), 'WARN',
        'R8-B8', 'BUILDING_HZ_CAPSTONE_LENS')
    add('capstone with another tradition', 'CL', B('CL'), m_set('BUILDING_HZ_CAPSTONE_LENS', 'FreePromoTypes', [
        ('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_WING')])]), 'ERROR', 'R8-B8',
        'BUILDING_HZ_CAPSTONE_LENS')
    add('building with ImprovementYieldChanges', 'CL', B('CL'), m_set('BUILDING_HZ_FIX_LENS_SHOP', 'ImprovementYieldChanges', [
        ('ImprovementYieldChange', [('ImprovementType', 'IMPROVEMENT_FARM'), ('YieldChanges', [('iYield', 1)])])]),
        'ERROR', 'R8-B15', 'BUILDING_HZ_FIX_LENS_SHOP')
    add('capstone promotions after the map categories', 'CL', B('CL'), ('multi', [
        m_del('BUILDING_HZ_CAPSTONE_LENS', 'FreePromoTypes'), m_set('BUILDING_HZ_CAPSTONE_LENS', 'FreePromoTypes', [
            ('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_LENS')])])]), 'WARN', 'R8-B16',
        'BUILDING_HZ_CAPSTONE_LENS')
    add('tradition behind TECH_DUMMY is accepted', 'NT', 'Horizons_NT_CIV4PromotionInfos.xml',
        m_set('PROMOTION_HZ_TRADITION_MIND', 'TechPrereq', 'TECH_DUMMY'), 'WARN', 'R8-N8', 'PROMOTION_HZ_TRADITION_MIND')
    add('other promotion behind TECH_DUMMY stays an error', 'NS', 'Horizons_NS_CIV4PromotionInfos.xml',
        m_set('PROMOTION_HZ_GUNNERY1', 'TechPrereq', 'TECH_DUMMY'), 'ERROR', 'DISABLED', 'PROMOTION_HZ_GUNNERY1')
    add('specialist slot in a foreign batch', 'CL', B('CL'), m_set('BUILDING_HZ_FIX_LENS_SHOP', 'SpecialistCounts', [
        ('SpecialistCount', [('SpecialistType', 'SPECIALIST_HZ_WARDEN'), ('iSpecialistCount', 1)])]), 'WARN', 'R8-B9',
        'BUILDING_HZ_FIX_LENS_SHOP')
    prep7 = [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                 ('PropertyType', 'PROPERTY_HZ_PREPAREDNESS'), ('iAmountPerTurn', 7)])]
    add('Preparedness source of an odd size', 'YP', B('YP'), m_set('BUILDING_HZ_FIX_TOURISM_ORBITAL',
                                                                  'PropertyManipulators', prep7),
        'WARN', 'R8-B10 Preparedness source of 7', 'BUILDING_HZ_FIX_TOURISM_ORBITAL')
    add('Preparedness source in a foreign batch', 'CL', B('CL'), m_set('BUILDING_HZ_FIX_LENS_SHOP', 'PropertyManipulators',
                                                                      prep7),
        'WARN', 'R8-B10 a Preparedness source in batch CL', 'BUILDING_HZ_FIX_LENS_SHOP')
    add('victory threshold in a building merge', 'CD', 'zDepend_Horizons_CD_CIV4BuildingInfos.xml',
        ('newfile', 'BuildingInfo', [('Type', 'BUILDING_OPERA_HOUSE'), ('iDCMAirbombMission', 2),
                                     ('VictoryThresholds', [('VictoryThreshold', [('VictoryType', 'VICTORY_HZ_VOYAGE'),
                                                                                  ('iThreshold', 1)])])]),
        'WARN', 'R8-V10', 'BUILDING_OPERA_HOUSE')
    add('vote source on another building', 'CD', B('CD'), m_set('BUILDING_HZ_FIX_CHANCERY', 'DiploVoteType',
                                                               'DIPLOVOTE_HZ_SOL_ASSEMBLY'), 'ERROR', 'R8-B11',
        'BUILDING_HZ_FIX_CHANCERY')
    add('building merge loses a loss-prone tag', 'CD', 'zDepend_Horizons_CD_CIV4BuildingInfos.xml',
        ('newfile', 'BuildingInfo', [('Type', 'BUILDING_OPERA_HOUSE'), ('iHappiness', 2)]), 'ERROR', 'R8-B12',
        'BUILDING_OPERA_HOUSE')
    add('space building cost off the table', 'DC', B('DC'), m_set('BUILDING_HZ_SOL_ASSEMBLY', 'iCost', 12345), 'WARN',
        'R8-B13', 'BUILDING_HZ_SOL_ASSEMBLY')
    add('earth building cost off the table', 'CD', B('CD'), m_set('BUILDING_HZ_FIX_CHANCERY', 'iCost', 12345), 'ERROR',
        'breaks the mod cost table', 'BUILDING_HZ_FIX_CHANCERY')
    add('destiny space building without hurry modifier', 'DC', B('DC'), m_set('BUILDING_HZ_SOL_ASSEMBLY',
                                                                             'iHurryCostModifier', 50), 'WARN', 'R8-B14',
        'BUILDING_HZ_SOL_ASSEMBLY')
    # -- projects
    PF = 'Horizons_DV_CIV4ProjectInfo.xml'
    add('AnyoneProjectPrereq misspelling', 'DV', PF, m_set('PROJECT_HZ_DV_STAGE_2', 'AnyoneProjectPrereq',
                                                          'PROJECT_HZ_DV_STAGE_1'), 'ERROR', 'R8-P1', 'PROJECT_HZ_DV_STAGE_2')
    add('project bSpaceship', 'DV', PF, m_set('PROJECT_HZ_DV_STAGE_2', 'bSpaceship', 1), 'ERROR', 'R8-P2',
        'PROJECT_HZ_DV_STAGE_2')
    add('project without technology', 'DV', PF, m_del('PROJECT_HZ_DV_STAGE_1', 'TechPrereq'), 'ERROR', 'R8-P3',
        'PROJECT_HZ_DV_STAGE_1')
    add('project prerequisite needed 0 times', 'DV', PF, m_set('PROJECT_HZ_DV_STAGE_2', 'PrereqProjects', [
        ('PrereqProject', [('ProjectType', 'PROJECT_HZ_DV_STAGE_1'), ('iNeeded', 0)])]), 'ERROR', 'R8-P4',
        'PROJECT_HZ_DV_STAGE_2')
    add('project without map categories', 'DV', PF, m_del('PROJECT_HZ_DV_STAGE_1', 'MapCategoryTypes'), 'WARN', 'R8-P5',
        'PROJECT_HZ_DV_STAGE_1')
    add('project without effect', 'DV', PF, m_del('PROJECT_HZ_DV_STAGE_1', 'iGlobalHappiness'), 'WARN', 'R8-P6',
        'PROJECT_HZ_DV_STAGE_1')
    add('project cost off the table', 'DV', PF, m_set('PROJECT_HZ_DV_STAGE_1', 'iCost', 777), 'WARN', 'R8-P7',
        'PROJECT_HZ_DV_STAGE_1')
    add('project chain broken', 'DV', PF, m_del('PROJECT_HZ_DV_STAGE_3', 'PrereqProjects'), 'WARN', 'R8-P8')
    add('project chain of two', 'DV', PF, m_drop_entry('PROJECT_HZ_DV_STAGE_3'), 'WARN', 'R8-P8')
    # -- votes
    VS, VO = 'Horizons_DC_CIV4VoteSourceInfos.xml', 'Horizons_DC_CIV4VoteInfo.xml'
    add('second vote source', 'DC', VS, m_entry_dup('DIPLOVOTE_HZ_SOL_ASSEMBLY', 'DIPLOVOTE_HZ_OTHER'), 'ERROR', 'R8-VS1',
        'DIPLOVOTE_HZ_OTHER')
    add('vote source without building', 'DC', B('DC'), m_del('BUILDING_HZ_SOL_ASSEMBLY', 'DiploVoteType'), 'ERROR',
        'R8-VS2', 'DIPLOVOTE_HZ_SOL_ASSEMBLY')
    add('vote interval 0', 'DC', VS, m_set('DIPLOVOTE_HZ_SOL_ASSEMBLY', 'iVoteInterval', 0), 'ERROR', 'R8-VS3',
        'DIPLOVOTE_HZ_SOL_ASSEMBLY')
    add('assembly not team-eligible', 'DC', B('DC'), m_del('BUILDING_HZ_SOL_ASSEMBLY', 'bForceTeamVoteEligible'), 'WARN',
        'R8-VS4', 'DIPLOVOTE_HZ_SOL_ASSEMBLY')
    add('victory vote', 'DC', VO, m_set('VOTE_HZ_CHARTER_TRADE', 'bVictory', 1), 'ERROR', 'R8-VO1', 'VOTE_HZ_CHARTER_TRADE')
    add('vote without source', 'DC', VO, m_del('VOTE_HZ_CHARTER_TRADE', 'DiploVotes'), 'ERROR', 'R8-VO2',
        'VOTE_HZ_CHARTER_TRADE')
    add('no secretary vote', 'DC', VO, m_del('VOTE_HZ_FIRST_SPEAKER', 'bSecretaryGeneral'), 'ERROR', 'R8-VO3')
    add('threshold above 100', 'DC', VO, m_set('VOTE_HZ_CHARTER_TRADE', 'iPopulationThreshold', 150), 'ERROR', 'R8-VO4',
        'VOTE_HZ_CHARTER_TRADE')
    add('resolution without effect', 'DC', VO, m_del('VOTE_HZ_CHARTER_TRADE', 'bFreeTrade'), 'WARN', 'R8-VO5',
        'VOTE_HZ_CHARTER_TRADE')
    # -- promotions, lines, unit combats
    NP, NL, NC = 'Horizons_NS_CIV4PromotionInfos.xml', 'Horizons_NS_CIV4PromotionLineInfos.xml', \
        'Horizons_NS_CIV4UnitCombatInfos.xml'
    add('promotion without button', 'NS', NP, m_del('PROMOTION_HZ_GUNNERY1', 'Button'), 'ERROR', 'R8-N1',
        'PROMOTION_HZ_GUNNERY1')
    add('promotion nobody qualifies for', 'NS', NP, m_del('PROMOTION_HZ_GUNNERY2', 'PromotionLine'), 'ERROR', 'R8-N2',
        'PROMOTION_HZ_GUNNERY2')
    add('rank gap in a line', 'NS', NP, m_set('PROMOTION_HZ_GUNNERY2', 'iLinePriority', 3), 'ERROR', 'R8-N3')
    add('rank 2 without rank 1 as prerequisite', 'NS', NP, m_del('PROMOTION_HZ_GUNNERY2', 'PromotionPrereq'), 'WARN',
        'R8-N4', 'PROMOTION_HZ_GUNNERY2')
    add('line option not repeated on the rank', 'NS', NL, m_set('PROMOTIONLINE_HZ_GUNNERY', 'OnGameOptions', [
        ('OnGameOption', 'GAMEOPTION_COMBAT_SIZE_MATTERS')]), 'ERROR', 'R8-N5', 'PROMOTION_HZ_GUNNERY1')
    add('promotion the AI cannot value', 'NS', NP, ('replace_entry_tag', 'PROMOTION_HZ_GUNNERY1', 'iCombatPercent',
                                                     'iZzzUnknownEffect', '3'), 'WARN', 'R8-N6', 'PROMOTION_HZ_GUNNERY1')
    add('a tradition missing', 'NT', 'Horizons_NT_CIV4PromotionInfos.xml', m_drop_entry('PROMOTION_HZ_TRADITION_MIND'),
        'WARN', 'R8-N7')
    add('line without button', 'NS', NL, m_del('PROMOTIONLINE_HZ_GUNNERY', 'Button'), 'ERROR', 'R8-NL1',
        'PROMOTIONLINE_HZ_GUNNERY')
    add('line without unit combats', 'NS', NL, m_del('PROMOTIONLINE_HZ_GUNNERY', 'UnitCombatPrereqTypes'), 'WARN',
        'R8-NL2', 'PROMOTIONLINE_HZ_GUNNERY')
    add('unit combat without description', 'NS', NC, m_del('UNITCOMBAT_HZ_SPACE_HULL', 'Description'), 'ERROR', 'R8-NC1',
        'UNITCOMBAT_HZ_SPACE_HULL')
    # -- religions
    RF = 'Horizons_FA_CIV4ReligionInfo.xml'
    rel = 'RELIGION_HZ_DREAMING'
    add('religion without TGA index', 'FA', RF, m_del(rel, 'iTGAIndex'), 'ERROR', 'R8-F1', rel)
    add('religion TGA index of a live religion', 'FA', RF, m_set(rel, 'iTGAIndex', 3), 'ERROR', 'R8-F1', rel)
    add('religion TGA index not contiguous', 'FA', RF, m_set(rel, 'iTGAIndex', 31), 'ERROR', 'R8-F1')
    add('religion TGA index above 49', 'FA', RF, m_set(rel, 'iTGAIndex', 50), 'ERROR', 'R8-F1', rel)
    add('religion TGA not the guide\'s', 'FA', RF, m_set(rel, 'iTGAIndex', 30), 'WARN', 'R8-F2', rel)
    add('religion on a live technology', 'FA', RF, m_set(rel, 'TechPrereq', 'TECH_SHINTO'), 'ERROR', 'R8-F3', rel)
    add('two religions on one technology', 'FA', RF, m_entry_dup(rel, 'RELIGION_HZ_BON', (('iTGAIndex', 30),)),
        'ERROR', 'R8-F3', rel)
    add('religion commerce list of 5', 'FA', RF, m_set(rel, 'HolyCityCommerces', [('iHolyCityCommerce', 0)] * 5),
        'ERROR', 'R8-F4', rel)
    add('religion without missionary', 'FA', 'Horizons_FA_CIV4UnitInfos.xml', m_set('UNIT_HZ_FIX_MISSIONARY',
                                                                                 'DefaultUnitAI', 'UNITAI_ATTACK'),
        'ERROR', 'R8-F5', rel)
    add('shrine not in the prophet merge', 'FA', 'zDepend_Horizons_FA_CIV4UnitInfos.xml',
        m_set('UNIT_PROPHET', 'Buildings', [('BuildingType', 'BUILDING_HZ_FIX_TEMPLE')]), 'ERROR', 'R8-F6', rel)
    add('religion button without _D twin', 'FA', RF, m_set(rel, 'Button', 'Art/Interface/Buttons/Religions/Shinto.dds'),
        'WARN', 'R8-F7', rel)
    add('merge entry for a live religion', 'FA', RF, m_entry_dup(rel, 'RELIGION_SHINTO'), 'ERROR', 'R8-F8',
        'RELIGION_SHINTO')
    # -- corporations
    CF = 'Horizons_FC_CIV4CorporationInfo.xml'
    corp = 'CORPORATION_HZ_FIX_GUILD'
    add('corporation shares a bonus with a live one', 'FC', CF, m_set(corp, 'PrereqBonuses', [('BonusType', 'BONUS_COFFEE')]),
        'ERROR', 'R8-FC1', corp)
    add('two new corporations share a bonus', 'FC', CF, m_entry_dup(corp, 'CORPORATION_HZ_FIX_TWO', (('iTGAIndex', 24),)),
        'WARN', 'R8-FC2', corp)
    add('corporation TGA duplicate', 'FC', CF, m_set(corp, 'iTGAIndex', 5), 'ERROR', 'R8-F1', corp)
    add('corporation without HQ', 'FC', 'Horizons_FC_CIV4BuildingInfos.xml',
        m_del('BUILDING_HZ_FIX_GUILD_HQ', 'FoundsCorporation'), 'ERROR', 'R8-FC3', corp)
    add('HQ nobody can build', 'FC', 'zDepend_Horizons_FC_CIV4UnitInfos.xml', m_del('UNIT_MERCHANT', 'Buildings'),
        'ERROR', 'R8-FC3', corp)
    add('corporation without executive', 'FC', 'Horizons_FC_CIV4UnitInfos.xml', m_del('UNIT_HZ_FIX_EXECUTIVE',
                                                                                     'CorporationSpreads'),
        'WARN', 'R8-FC4', corp)
    # -- specialists
    SF = 'Horizons_YS_CIV4SpecialistInfos.xml'
    sp = 'SPECIALIST_HZ_ENVOY'
    add('a fourth specialist', 'YS', SF, m_entry_dup(sp, 'SPECIALIST_HZ_SCRIBE'), 'ERROR', 'R8-YS1', 'SPECIALIST_HZ_SCRIBE')
    add('specialist without texture', 'YS', SF, m_del(sp, 'Texture'), 'ERROR', 'R8-YS2', sp)
    add('specialist with 4 yields', 'YS', SF, m_set(sp, 'Yields', [('iYield', 0)] * 4), 'ERROR', 'R8-YS2', sp)
    add('specialist great person not a GP unit', 'YS', SF, m_set(sp, 'GreatPeopleUnitType', 'UNIT_WARRIOR'), 'ERROR',
        'R8-YS3', sp)
    add('specialist with property source', 'YS', SF, m_set(sp, 'PropertyManipulators', [('PropertySource', [
        ('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_EDUCATION'), ('iAmountPerTurn', 1)])]),
        'WARN', 'R8-YS4', sp)
    add('specialist without slots', 'YS', 'CD:' + B('CD'), m_del('BUILDING_HZ_FIX_CHANCERY', 'SpecialistCounts'), 'WARN',
        'R8-YS5', sp)
    # -- properties
    PP = 'Horizons_YP_CIV4PropertyInfos.xml'
    p = 'PROPERTY_HZ_PREPAREDNESS'
    add('a second new property', 'YP', PP, m_entry_dup(p, 'PROPERTY_HZ_PRESTIGE'), 'ERROR', 'R8-YP1', 'PROPERTY_HZ_PRESTIGE')
    add('property without bSourceDrain', 'YP', PP, m_del(p, 'bSourceDrain'), 'ERROR', 'R8-YP2', p)
    add('manipulator without GameObjectType', 'YP', PP, m_set(p, 'PropertyManipulators', [('PropertySource', [
        ('PropertySourceType', 'PROPERTYSOURCE_DECAY'), ('PropertyType', p), ('iPercent', 3)])]), 'ERROR', 'R8-YP3', p)
    add('property propagator', 'YP', PP, m_set(p, 'PropertyManipulators', [('PropertyPropagator', [
        ('PropertyPropagatorType', 'PROPERTYPROPAGATOR_SPREAD'), ('PropertyType', p), ('GameObjectType', 'GAMEOBJECT_PLOT'),
        ('TargetObjectType', 'GAMEOBJECT_PLOT'), ('TargetRelationType', 'RELATION_NEAR'), ('iTargetDistance', 1),
        ('iPercent', 5)])]), 'ERROR', 'R8-YP4', p)
    add('property without glyph', 'YP', PP, m_del(p, 'FontButtonIndex'), 'ERROR', 'R8-YP5', p)
    add('property without AI weight', 'YP', PP, m_del(p, 'iAIWeight'), 'WARN', 'R8-YP6', p)
    add('property with six levels', 'YP', PP, ('drop_row', p, 'BUILDING_HZ_FIX_PREP_STEADFAST'), 'WARN', 'R8-YP7', p)
    add('threshold building with a cost', 'YP', B('YP'), m_set('BUILDING_HZ_FIX_PREP_PREPARED', 'iCost', 300), 'ERROR',
        'R8-YP8', 'BUILDING_HZ_FIX_PREP_PREPARED')
    add('tourism merge drops a live row', 'YP', PP, ('drop_row', 'PROPERTY_TOURISM', 'BUILDING_TOURISM_LEVEL_3'), 'ERROR',
        'R8-YPM', 'PROPERTY_TOURISM')
    add('tourism merge restates the manipulators', 'YP', PP, m_set('PROPERTY_TOURISM', 'PropertyManipulators', [
        ('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_DECAY'), ('PropertyType', 'PROPERTY_TOURISM'),
                            ('GameObjectType', 'GAMEOBJECT_CITY'), ('iPercent', 1)])]), 'ERROR', 'R8-YPM',
        'PROPERTY_TOURISM')
    add('tourism merge with another tag', 'YP', PP, m_set('PROPERTY_TOURISM', 'iAIWeight', 5), 'ERROR', 'R8-YPM',
        'PROPERTY_TOURISM')
    # -- espionage
    EF = 'Horizons_YE_CIV4EspionageMissionInfo.xml'
    em = 'ESPIONAGEMISSION_HZ_FIX_SABOTAGE'
    add('mission without effect', 'YE', EF, m_set(em, 'iDestroyProductionCostFactor', 0), 'ERROR', 'R8-YE1', em)
    add('mission missing template fields', 'YE', EF, m_del(em, 'iBuyTechCostFactor'), 'WARN', 'R8-YE2', em)
    add('mission cost out of range', 'YE', EF, m_set(em, 'iCost', 900000), 'WARN', 'R8-YE2', em)
    # -- world
    IF, BF = 'Horizons_WI_CIV4ImprovementInfos.xml', 'Horizons_WI_CIV4BuildInfos.xml'
    add('improvement without build', 'WI', BF, m_drop_entry('BUILD_HZ_FIX_SALTPAN'), 'WARN', 'R8-W1',
        'IMPROVEMENT_HZ_FIX_SALTPAN')
    add('improvement merge with an extra tag', 'WI', IF, m_set('IMPROVEMENT_VENUS_AERIAL_FARM', 'iPillageGold', 5), 'ERROR',
        'R8-W2', 'IMPROVEMENT_VENUS_AERIAL_FARM')
    add('build too slow for the AI', 'WI', BF, m_set('BUILD_HZ_FIX_SALTPAN', 'iTime', 12000), 'ERROR', 'R8-W3',
        'BUILD_HZ_FIX_SALTPAN')
    add('build no unit has', 'WI', 'zDepend_Horizons_WI_CIV4UnitInfos.xml', m_set('UNIT_WORKER', 'Builds', [
        ('BuildType', 'BUILD_HZ_FIX_LANE')]), 'WARN', 'R8-W4', 'BUILD_HZ_FIX_SALTPAN')
    add('route without build', 'WI', BF, m_drop_entry('BUILD_HZ_FIX_LANE'), 'ERROR', 'R8-W5', 'ROUTE_HZ_FIX_LANE')
    add('route value of a live route', 'WI', 'Horizons_WI_CIV4RouteInfos.xml', m_set('ROUTE_HZ_FIX_LANE', 'iValue', 3),
        'WARN', 'R8-W6', 'ROUTE_HZ_FIX_LANE')
    FF = 'Horizons_WT_CIV4FeatureInfos.xml'
    add('feature appears at map generation', 'WT', FF, m_set('FEATURE_HZ_FIX_LICHEN', 'iAppearance', 10), 'ERROR', 'R8-W7',
        'FEATURE_HZ_FIX_LICHEN')
    add('feature grows anywhere', 'WT', FF, m_set('FEATURE_HZ_FIX_LICHEN', 'bCanGrowAnywhere', 1), 'ERROR', 'R8-W7',
        'FEATURE_HZ_FIX_LICHEN')
    add('feature named like a natural wonder', 'WT', FF, ('text', 'FEATURE_HZ_FIX_LICHEN</Type>', 'FEATURE_PLATY_FIX_LICHEN</Type>'), 'ERROR', 'FEATURE_PLATY_HZ_NW_')
    add('spawn without player', 'WA', 'Horizons_WA_CIV4SpawnInfos.xml', m_del('SPAWN_HZ_FIX_BEAST', 'PlayerType'), 'ERROR',
        'R8-W8', 'SPAWN_HZ_FIX_BEAST')
    add('spawned unit without map categories', 'WA', 'Horizons_WA_CIV4UnitInfos.xml',
        m_del('UNIT_HZ_FIX_BEAST', 'MapCategoryTypes'), 'ERROR', 'R8-W8', 'SPAWN_HZ_FIX_BEAST')
    add('a new terrain', 'WT', 'Horizons_WT_CIV4TerrainInfos.xml', ('newfile', 'TerrainInfo', [
        ('Type', 'TERRAIN_HZ_FIX_GARDEN'), ('Description', 'TXT_KEY_TERRAIN_HZ_FIX_GARDEN'),
        ('ArtDefineTag', 'ART_DEF_TERRAIN_LUSH')]), 'WARN', 'R8-W9', 'TERRAIN_HZ_FIX_GARDEN')
    # -- units
    UF = 'Horizons_MD_CIV4UnitInfos.xml'
    u = 'UNIT_HZ_FIX_TROOPER'
    add('unit without map categories', 'MD', UF, m_del(u, 'MapCategoryTypes'), 'ERROR', 'R8-U1', u)
    add('unit on the galactic map', 'MD', UF, m_set(u, 'MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_GALACTIC')]),
        'ERROR', 'R8-U2', u)
    add('unit merge loses its formation', 'MD', 'zDepend_Horizons_MD_CIV4UnitInfos.xml', m_del('UNIT_MUSKETMAN',
                                                                                             'FormationType'),
        'ERROR', 'R8-U3', 'UNIT_MUSKETMAN')
    add('unit without AI roles', 'MD', UF, m_del(u, 'UnitAIs'), 'WARN', 'R8-U4', u)
    add('space unit without sub-combats', 'MD', UF, ('multi', [
        m_set(u, 'MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_SOLAR_SYSTEM')]), m_del(u, 'SubCombatTypes')]),
        'WARN', 'R8-U5', u)
    add('unit far too dear', 'MD', UF, m_set(u, 'iCost', 99999), 'WARN', 'R8-U6', u)
    add('unit without formation', 'MD', UF, m_del(u, 'FormationType'), 'WARN', 'R8-U7', u)
    # -- civics
    CI, CO = 'Horizons_VP_CIV4CivicInfos.xml', 'Horizons_VP_CIV4CivicOptionInfos.xml'
    add('civic not in the plan', 'VP', CI, m_entry_dup('CIVIC_HZ_FIX_STRIVING', 'CIVIC_HZ_FIX_THIRD'), 'ERROR',
        'R8-C1 not in CIVICS_PLAN_R8', 'CIVIC_HZ_FIX_THIRD')
    add('default civic with a technology', 'VP', CI, m_set('CIVIC_HZ_FIX_ENDURANCE', 'TechPrereq', 'TECH_HZ_CENSUS'),
        'ERROR', 'R8-C1 the FIRST civic', 'CIVIC_HZ_FIX_ENDURANCE')
    add('a second civic option', 'VP', CO, m_entry_dup('CIVICOPTION_HZ_PURPOSE', 'CIVICOPTION_HZ_MEANING'), 'ERROR',
        'R8-C2', 'CIVICOPTION_HZ_MEANING')
    add('civic naming a staged round-8 Type', 'VP', CI, m_set('CIVIC_HZ_FIX_STRIVING', 'SpecialistValids', [
        ('SpecialistValid', [('SpecialistType', 'SPECIALIST_HZ_ENVOY'), ('bValid', 1)])]), 'WARN', 'R8-C3',
        'CIVIC_HZ_FIX_STRIVING')
    add('art row missing for a building', 'CL', 'CL:art_CL.tsv', ('tsv_drop', 'hz_fix_lens_shop'), 'ERROR', 'R8-A1',
        'hz_fix_lens_shop')
    add('art row nothing points at', 'CL', 'CL:art_CL.tsv', ('tsv_add', 'hz_fix_nothing\ticon\tx\ty'), 'WARN', 'R8-A2',
        'hz_fix_nothing')
    add('art row of an unknown kind', 'CL', 'CL:art_CL.tsv', ('tsv_add', 'hz_fix_nothing\tposter\tx\ty'), 'ERROR',
        'R8-A3', 'hz_fix_nothing')
    add('technology row missing', 'CL', 'CL:techs_CL.tsv', ('tsv_drop', 'TECH_HZ_CATOPTRICS'), 'ERROR', 'R8-T1',
        'TECH_HZ_CATOPTRICS')
    add('technology text missing', 'CL', 'GAMETEXT', ('gametext_drop', 'TXT_KEY_TECH_HZ_CATOPTRICS_QUOTE'), 'ERROR',
        'R8-T2', 'TECH_HZ_CATOPTRICS')
    add('heritage file misnamed', 'WA', 'Horizons_WA_HeritageInfos.xml', ('newfile_raw',
                                                                         '<C2C_HeritageInfos><HeritageInfos/></C2C_HeritageInfos>'),
        'ERROR', 'R8-H1')
    return [c for c in C if c is not None]


def apply_case(base, case):
    name, batch, fn, mut, level, rid, entry = case
    if ':' in fn:                   # a file of another batch of the world: 'CD:Horizons_CD_...'
        batch, fn = fn.split(':', 1)
    d = os.path.join(base, 'staging', batch, 'Modules', 'Horizons')
    if fn.endswith('.tsv'):                 # a table in the batch folder
        p = os.path.join(base, 'staging', batch, fn)
        lines = io.open(p, encoding='utf-8').read().splitlines()
        if mut[0] == 'tsv_drop':
            lines = [l for l in lines if not l.startswith(mut[1] + '\t')]
        else:
            lines.append(mut[1])
        io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(lines) + '\n')
        return
    if fn == 'GAMETEXT':
        p = os.path.join(base, 'staging', batch, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % batch)
        tree = etree.parse(p)
        for t in list(tree.getroot()):
            tag = [c for c in t if R8.ln(c) == 'Tag']
            if tag and tag[0].text == mut[1]:
                if mut[0] == 'gametext_drop':
                    tree.getroot().remove(t)
                else:
                    [c for c in t if R8.ln(c) == 'English'][0].text = mut[2]
        tree.write(p, encoding='UTF-8', xml_declaration=True)
        return
    p = os.path.join(d, fn)
    if isinstance(mut, tuple):
        op = mut[0]
        if op == 'rename':
            os.replace(p, os.path.join(d, mut[1]))
            return
        if op in ('text', 'text2'):
            s = io.open(p, encoding='utf-8').read()
            pairs = list(zip(mut[1::2], mut[2::2]))
            for a, b in pairs:
                if a not in s:
                    raise RuntimeError('case %s: text %r not in %s' % (name, a, fn))
                s = s.replace(a, b)
            io.open(p, 'w', encoding='utf-8').write(s)
            return
        if op == 'newfile':
            kind, pairs = mut[1], mut[2]
            froot, root_el, list_el = FILE_ROOT[kind]
            r = etree.Element(root_el)
            etree.SubElement(r, list_el).append(mk(kind, pairs))
            os.makedirs(d, exist_ok=True)
            etree.ElementTree(r).write(p, encoding='UTF-8', xml_declaration=True, pretty_print=True)
            return
        if op == 'newfile_raw':
            io.open(p, 'w', encoding='utf-8').write("<?xml version='1.0' encoding='UTF-8'?>\n" + mut[1])
            return
        tree = etree.parse(p)
        root = tree.getroot()
        if op == 'drop_row':
            e = _entry(root, mut[1])
            for c in e.iter():
                if R8.ln(c) == 'PropertyBuilding' and any(R8.txt(x) == mut[2] for x in c):
                    c.getparent().remove(c)
                    break
        elif op == 'replace_entry_tag':
            e = _entry(root, mut[1])
            for c in e:
                if R8.ln(c) == mut[2]:
                    n = etree.Element(mut[3])
                    n.text = mut[4]
                    e.replace(c, n)
        elif op == 'multi':
            for f in mut[1]:
                f(root)
        tree.write(p, encoding='UTF-8', xml_declaration=True, pretty_print=True)
        return
    tree = etree.parse(p)
    mut(tree.getroot())
    tree.write(p, encoding='UTF-8', xml_declaration=True, pretty_print=True)


def found(items, level, rid, entry):
    for lvl, f, e, msg in items:
        if lvl != level:
            continue
        if rid not in msg:
            continue
        if entry is not None and e != entry:
            continue
        return msg
    return None


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    t0 = time.time()
    # the reference cache once for all runs (load_refs is pure; the copies keep runs apart)
    orig = V8._orig_load_refs
    cache = {}

    def memo():
        if 'R' not in cache:
            cache['R'] = orig()
        R = cache['R']
        R2 = dict(R)
        R2['techs'] = dict((k, dict(v)) for k, v in R['techs'].items())
        R2['types'] = set(R['types'])
        R2['text_keys'] = set(R['text_keys'])
        return R2
    V8._orig_load_refs = memo
    R = memo()
    W = write_world(R)
    batches = sorted(set(b for b, fn in W.files) | set(W.texts))
    only = None
    if '--case' in argv:
        only = argv[argv.index('--case') + 1]
    # ---- the good world
    good_ok = True
    if only is None:
        print('GOOD world (%s): %d batches %s' % (FIX, len(batches), ' '.join(batches)))
        for b in batches:
            rc, items, out = run_batch(FIX, b)
            errs = [i for i in items if i[0] == 'ERROR']
            r8w = [i for i in items if i[0] == 'WARN' and i[3].startswith('R8-')]
            other = [i for i in items if i[0] == 'WARN' and not i[3].startswith('R8-')]
            ok = not errs and not r8w
            good_ok &= ok
            print('  %-3s %s  errors %d, R8 warnings %d, other warnings %d' % (b, 'ok  ' if ok else 'FAIL', len(errs),
                                                                              len(r8w), len(other)))
            if not ok or '--good' in argv:
                for i in items:
                    print('      %-5s %s [%s] %s' % (i[0], i[1], i[2], i[3][:220]))
        if '--good' in argv:
            return 0 if good_ok else 1
    # ---- the cases
    # every case breaks the fixture world IN PLACE and the world is restored byte for byte afterwards (copying the
    # whole world per case cost 3 s of file I/O on this machine)
    snap = {}
    for base_, dirs, fs in os.walk(os.path.join(FIX, 'staging')):
        for f in fs:
            p = os.path.join(base_, f)
            snap[p] = open(p, 'rb').read()

    def restore():
        for base_, dirs, fs in os.walk(os.path.join(FIX, 'staging')):
            for f in fs:
                p = os.path.join(base_, f)
                if p not in snap:
                    os.remove(p)
        for p, b in snap.items():
            if not os.path.exists(p) or os.path.getsize(p) != len(b) or open(p, 'rb').read() != b:
                with open(p, 'wb') as fh:
                    fh.write(b)
    res = []
    cs = [c for c in cases() if only is None or only in c[0]]
    try:
        for c in cs:
            name, batch, fn, mut, level, rid, entry = c
            try:
                apply_case(FIX, c)
            except Exception as e:
                res.append((c, False, 'case could not be applied: %s' % e))
                restore()
                continue
            try:
                rc, items, out = run_batch(FIX, batch)
            except Exception:
                import traceback
                res.append((c, False, 'VALIDATOR CRASHED: ' + traceback.format_exc().strip().splitlines()[-1]))
                restore()
                continue
            restore()
            msg = found(items, level, rid, entry)
            res.append((c, msg is not None, msg or 'NOT FOUND; got: ' + ' | '.join(
                '%s [%s] %s' % (i[0], i[2], i[3][:90]) for i in items if i[0] in ('ERROR', 'WARN'))[:600]))
            if only is not None:
                for i in items:
                    print('      %-5s %s [%s] %s' % (i[0], i[1], i[2], i[3][:220]))
    finally:
        restore()
    n_ok = sum(1 for _c, ok, _m in res if ok)
    print('\nCASES: %d of %d found%s' % (n_ok, len(res), '' if only is None else ' (filter %r)' % only))
    for c, ok, m in res:
        print('%s %-5s %-8s %-46s -> %s' % ('ok  ' if ok else 'MISS', c[4], c[5].split()[0][:8], c[0][:46], m[:170]))
    rules_hit = set(c[5].split()[0] for c, ok, _m in res if ok and c[5].startswith('R8-'))
    rules_all = set(r for r in R8.RULES if r != 'R8-REF')
    print('rules with a case that fired: %d of %d; without: %s' % (len(rules_hit), len(rules_all),
                                                                  ' '.join(sorted(rules_all - rules_hit)) or 'none'))
    print('time %.0f s' % (time.time() - t0))
    return 0 if good_ok and n_ok == len(res) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
