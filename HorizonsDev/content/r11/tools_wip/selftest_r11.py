# -*- coding: utf-8 -*-
"""The proof of tools\\validate_r11.py and tools\\names_r11.py: a correct fixture batch passes with 0 errors, and one
deliberate fault per round-11 rule is caught with exactly the expected error.

    python content\\r11\\tools_wip\\selftest_r11.py             every case (4 at a time; about 2-4 minutes)
    python content\\r11\\tools_wip\\selftest_r11.py --case cut  only the cases whose name contains "cut"
    options: --keep (leave the temp folder), --procs N

The fixture batch "RW" is built in a TEMP folder (never in staging) from installed pack entries of a technology at
column 25 or later, renamed (Types, text keys, display names): one Earth building (CA Cuju Field), one World Wonder
(CA Great Ball Court), one unit with its art define (MA Elephant Archers), one civic (VA Deterrence), one promotion
(NV Itinerancy 2), one project (JA Astronomical Diaries), one event trigger with its events (ZD Games against Hunger),
and their texts. Each case gets its own copy: <tmp>\\<case>\\staging\\RW (HZ_STAGING) and <tmp>\\<case>\\r11
(HZ_R11_DIR: BATCHES_R11.tsv with LA marked dropped, names_existing_r11.tsv, a plan or a draft when the case needs one).
A case passes when every expected (level, text) line is there and the ERROR count is exactly the expected one.
Result table: content\\r11\\tools_wip\\SELFTEST_R11.txt.
"""
import concurrent.futures
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
R11 = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(R11))
TOOLS = os.path.join(HZ, 'tools')
STAGING = os.path.join(HZ, 'staging')
MH = 'Modules/Horizons/'
TX = 'XML/GameText/Modules/Horizons/'

# (donor batch, file, entry tag, donor Type, stem in donor names, new stem, new display name)
DONORS = [
    ('CA', 'Horizons_CA_CIV4BuildingInfos.xml', 'BuildingInfo', 'BUILDING_HZ_CUJU_FIELD', 'CUJU_FIELD',
     'R11FIX_DRILL_YARD', 'Zephyrine Drill Yard'),
    ('CA', 'Horizons_CA_CIV4BuildingInfos.xml', 'BuildingInfo', 'BUILDING_HZ_GREAT_BALL_COURT', 'GREAT_BALL_COURT',
     'R11FIX_PARADE_GROUND', 'Zephyrine Parade Ground'),
    ('MA', 'Horizons_MA_CIV4UnitInfos.xml', 'UnitInfo', 'UNIT_HZ_ELEPHANT_ARCHERS', 'ELEPHANT_ARCHERS',
     'R11FIX_LANCERS', 'Zephyrine Lancers'),
    ('MA', 'Horizons_MA_CIV4ArtDefines_Unit.xml', 'UnitArtInfo', None, 'ELEPHANT_ARCHERS', 'R11FIX_LANCERS', None),
    ('VA', 'Horizons_VA_CIV4CivicInfos.xml', 'CivicInfo', 'CIVIC_HZ_DETERRENCE', 'DETERRENCE', 'R11FIX_DOCTRINE',
     'Zephyrine Doctrine'),
    ('NV', 'Horizons_NV_CIV4PromotionInfos.xml', 'PromotionInfo', 'PROMOTION_HZ_ITINERANCY2', 'ITINERANCY2',
     'R11FIX_DRILL2', 'Zephyrine Drill'),
    ('JA', 'Horizons_JA_CIV4ProjectInfo.xml', 'ProjectInfo', 'PROJECT_HZ_ASTRONOMICAL_DIARIES', 'ASTRONOMICAL_DIARIES',
     'R11FIX_MUSTER_ROLLS', 'Zephyrine Muster Rolls'),
    ('ZD', 'Horizons_ZD_CIV4EventTriggerInfos.xml', 'EventTriggerInfo', 'EVENTTRIGGER_HZ_ZD_E01_GAMES_AGAINST_HUNGER',
     'ZD_E01_GAMES_AGAINST_HUNGER', 'RW_E01_R11FIX_MUSTER', None),
    ('ZD', 'Horizons_ZD_CIV4EventInfos.xml', 'EventInfo', None, 'ZD_E01_GAMES_AGAINST_HUNGER', 'RW_E01_R11FIX_MUSTER',
     None),
    # tools-B 2026-11-28: an ordinary round-9 SPACE building (CISLUNAR + SOLAR_SYSTEM, TECH_AUTOMATED_TRAFFIC) for R11-SPACE
    ('BS', 'Horizons_BS_CIV4BuildingInfos.xml', 'BuildingInfo', 'BUILDING_HZ_LASER_RANGING_STATION',
     'LASER_RANGING_STATION', 'R11FIX_ORBITAL_DRILL', 'Zephyrine Orbital Drill'),
]
B = 'RW'
BLD = MH + 'Horizons_RW_CIV4BuildingInfos.xml'
UNI = MH + 'Horizons_RW_CIV4UnitInfos.xml'
CIV = MH + 'Horizons_RW_CIV4CivicInfos.xml'
PRO = MH + 'Horizons_RW_CIV4PromotionInfos.xml'
PRJ = MH + 'Horizons_RW_CIV4ProjectInfo.xml'
TRG = MH + 'Horizons_RW_CIV4EventTriggerInfos.xml'
TXT = TX + 'Horizons_RW_CIV4GameText.xml'
DRILL = 'BUILDING_HZ_R11FIX_DRILL_YARD'
WONDER = 'BUILDING_HZ_R11FIX_PARADE_GROUND'
UNIT = 'UNIT_HZ_R11FIX_LANCERS'
CIVIC = 'CIVIC_HZ_R11FIX_DOCTRINE'
PROMO = 'PROMOTION_HZ_R11FIX_DRILL2'
PROJ = 'PROJECT_HZ_R11FIX_MUSTER_ROLLS'
TRIG = 'EVENTTRIGGER_HZ_RW_E01_R11FIX_MUSTER'
ORB = 'BUILDING_HZ_R11FIX_ORBITAL_DRILL'


def rd(p):
    return io.open(p, encoding='utf-8').read()


def wr(p, s):
    if not os.path.isdir(os.path.dirname(p)):
        os.makedirs(os.path.dirname(p))
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


def nocomments(s):
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)


def blocks(s, tag, typ=None, stem=None):
    """raw <tag>...</tag> blocks of a file: the one whose Type is typ, else every one that mentions stem"""
    out = []
    for m in re.finditer(r'<%s>.*?</%s>' % (tag, tag), s, re.S):
        b = m.group(0)
        if typ and '<Type>%s</Type>' % typ in b:
            out.append(b)
        elif not typ and stem and stem in b:
            out.append(b)
    return out


def wrapper(s, tag):
    i = s.index('<%s>' % tag)
    j = s.rindex('</%s>' % tag) + len('</%s>' % tag)
    return s[:i], s[j:]


def build_good(root):
    """the correct batch RW under root (root = a staging folder's RW)"""
    files = {}
    stems = []
    for b, fn, tag, typ, stem, new, name in DONORS:
        s = nocomments(rd(os.path.join(STAGING, b, 'Modules', 'Horizons', fn)))
        found = blocks(s, tag, typ, stem)
        if not found:
            raise SystemExit('donor %s %s not found in %s' % (typ, stem, fn))
        out = fn.replace('_%s_' % b, '_%s_' % B, 1)
        head, tail = wrapper(s, tag)
        body = '\n'.join(x.replace(stem, new).replace(stem.lower(), new.lower()) for x in found)
        if out in files:
            files[out][1].append(body)
        else:
            files[out] = (head, [body], tail)
        stems.append((b, stem, new, name))
    for fn, (head, bodies, tail) in files.items():
        wr(os.path.join(root, MH + fn), head + '\n'.join(bodies) + tail)
    # texts: every TEXT whose Tag mentions a donor stem, renamed; the name keys get the new display names
    texts = []
    for b, stem, new, name in stems:
        s = nocomments(rd(os.path.join(STAGING, b, 'XML', 'GameText', 'Modules', 'Horizons',
                                       'Horizons_%s_CIV4GameText.xml' % b)))
        for m in re.finditer(r'<TEXT>.*?</TEXT>', s, re.S):
            t = m.group(0)
            tag = re.search(r'<Tag>([^<]+)</Tag>', t).group(1)
            if not re.search(r'_%s(_|$)' % re.escape(stem), tag) or tag.endswith('_' + new):
                continue
            nt = t.replace(stem, new)
            ntag = tag.replace(stem, new)
            if name and re.match(r'^TXT_KEY_(BUILDING|UNIT|CIVIC|PROMOTION|PROJECT)_HZ_%s$' % new, ntag):
                nt = re.sub(r'<English>.*?</English>', '<English>%s</English>' % name, nt, flags=re.S)
            me = re.match(r'^TXT_KEY_EVENT_HZ_%s_(\d)$' % new, ntag)
            if me:              # the copied event choices would repeat the live ones
                nt = re.sub(r'<English>.*?</English>', '<English>Zephyrine muster choice %s.</English>' % me.group(1),
                            nt, flags=re.S)
            if ntag not in [x[0] for x in texts]:
                texts.append((ntag, nt))
    wr(os.path.join(root, TXT), '<?xml version="1.0" encoding="utf-8"?>\n<Civ4GameText xmlns="http://www.firaxis.com">\n'
       + '\n'.join(t for _k, t in texts) + '\n</Civ4GameText>\n')


# ------------------------------------------------------------------ case helpers (root = the case's RW folder)
ENTRY_TAGS = ('BuildingInfo', 'UnitInfo', 'CivicInfo', 'PromotionInfo', 'ProjectInfo', 'EventTriggerInfo', 'EventInfo')


def span(s, typ):
    """(start, end) of the entry whose direct <Type> is typ"""
    for tag in ENTRY_TAGS:
        for m in re.finditer(r'<%s>.*?</%s>' % (tag, tag), s, re.S):
            if '<Type>%s</Type>' % typ in m.group(0):
                return m.span()
    raise AssertionError('no entry %s' % typ)


def edit_entry(root, rel, typ, fn):
    p = os.path.join(root, rel)
    s = rd(p)
    a, z = span(s, typ)
    wr(p, s[:a] + fn(s[a:z]) + s[z:])


def sub(root, rel, old, new, count=1, typ=None):
    if typ:
        def f(blk):
            if old not in blk:
                raise AssertionError('%r not in %s' % (old, typ))
            return blk.replace(old, new, count)
        edit_entry(root, rel, typ, f)
        return
    p = os.path.join(root, rel)
    s = rd(p)
    if old not in s:
        raise AssertionError('%r not in %s' % (old, rel))
    wr(p, s.replace(old, new, count))


def set_tag(root, rel, typ, tag, value):
    def f(blk):
        nb, n = re.subn(r'<%s>[^<]*</%s>' % (tag, tag), '<%s>%s</%s>' % (tag, value, tag), blk, count=1)
        if not n:
            raise AssertionError('<%s> not in %s' % (tag, typ))
        return nb
    edit_entry(root, rel, typ, f)


def drop_tag(root, rel, typ, tag):
    def f(blk):
        nb, n = re.subn(r'\s*<%s>[^<]*</%s>' % (tag, tag), '', blk, count=1)
        if not n:
            raise AssertionError('<%s> not in %s' % (tag, typ))
        return nb
    edit_entry(root, rel, typ, f)


def text_sub(root, key, old, new):
    p = os.path.join(root, TXT)
    s = rd(p)
    i = s.index('<Tag>%s</Tag>' % key)
    j = s.index('</English>', i)
    blk = s[i:j]
    if old not in blk:
        raise AssertionError('%r not in text %s' % (old, key))
    wr(p, s[:i] + blk.replace(old, new, 1) + s[j:])


def add_text(root, key, english):
    sub(root, TXT, '</Civ4GameText>', '<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n</Civ4GameText>'
        % (key, english))


def merge_file(root, kind_file, list_tag, root_tag, schema, body):
    wr(os.path.join(root, MH + 'zDepend_Horizons_RW_CIV4%s.xml' % kind_file),
       '<?xml version="1.0" encoding="UTF-8"?>\n<%s xmlns="x-schema:../../XML/Schema/%s">\n\t<%s>\n%s\n\t</%s>\n</%s>\n'
       % (root_tag, schema, list_tag, body, list_tag, root_tag))


def schema_of(root, rel):
    s = rd(os.path.join(root, rel))
    m = re.search(r'<(\w+) xmlns="x-schema:\.\./\.\./XML/Schema/([^"]+)">\s*<(\w+)>', s)
    return m.group(1), m.group(2), m.group(3)


def plan(r11dir, rows):
    wr(os.path.join(r11dir, 'TECH_PLAN_R11.tsv'), 'thread\ttype\tname\tera\tx_new\ty\tcost\tcost_col\tor\tand\t'
       'required_by\tnote\tround\tleaf\n' + ''.join('RW\t%s\t%s\tC2C_ERA_ANCIENT\t%d\t7\t0\t%d\t\t\t\t\t11\t0\n' % r for r in rows))


def draft(r11dir, rows):
    wr(os.path.join(r11dir, 'TECH_DRAFT_R11.tsv'), 'thread\ttype\tname\tera\tfrom\talso\tnote\n'
       + ''.join('RW\t%s\t%s\tAncient\t\t\t\n' % r for r in rows))


def lang(root, tech, g, r):
    set_tag(root, CIV, CIVIC, 'CivicOptionType', 'CIVICOPTION_LANGUAGE')
    set_tag(root, CIV, CIVIC, 'TechPrereq', tech)
    cm = ('<CommerceModifiers>\n\t\t\t\t<iCommerce>%d</iCommerce>\n\t\t\t\t<iCommerce>%d</iCommerce>\n\t\t\t\t'
          '<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t</CommerceModifiers>' % (g, r))

    def f(blk):
        b2, n = re.subn(r'<CommerceModifiers>.*?</CommerceModifiers>', cm, blk, count=1, flags=re.S)
        if not n:
            b2 = blk.replace('</TechPrereq>', '</TechPrereq>\n\t\t\t' + cm, 1)
        return b2
    edit_entry(root, CIV, CIVIC, f)


# ------------------------------------------------------------------ the cases: name -> (change(root, r11dir), errors, [(level, text)])
def c_good(r, d):
    pass


def c_cut_building(r, d):
    set_tag(r, BLD, DRILL, 'PrereqTech', 'TECH_FERMENTATION')
    set_tag(r, BLD, DRILL, 'iCost', '146')          # priced right at column 24: the cut-off is the only fault


def c_cut_wonder(r, d):
    set_tag(r, BLD, WONDER, 'PrereqTech', 'TECH_COPPER_WORKING')
    set_tag(r, BLD, WONDER, 'iCost', '876')


def c_cut_unit(r, d):
    set_tag(r, UNI, UNIT, 'PrereqTech', 'TECH_CHARIOTRY')


def c_cut_civic(r, d):
    set_tag(r, CIV, CIVIC, 'TechPrereq', 'TECH_NEGOTIATION')


def c_cut_promotion(r, d):
    set_tag(r, PRO, PROMO, 'TechPrereq', 'TECH_STARGAZING')


def c_cut_project(r, d):
    set_tag(r, PRJ, PROJ, 'TechPrereq', 'TECH_ORCHARDS')


def c_cut_event(r, d):
    sub(r, TRG, '<PrereqTech>TECH_HZ_BALL_GAMES</PrereqTech>', '<PrereqTech>TECH_EXPLORATION</PrereqTech>', typ=TRIG)


def c_cut_event_or(r, d):
    # AND at column 30 is late enough: the trigger opens only when the AND tech is known
    sub(r, TRG, '</AndPreReqs>', '</AndPreReqs>\n\t\t\t<OrPreReqs>\n\t\t\t\t<PrereqTech>TECH_EXPLORATION</PrereqTech>\n'
        '\t\t\t\t<PrereqTech>TECH_CHARIOTRY</PrereqTech>\n\t\t\t</OrPreReqs>', typ=TRIG)


def c_cut_event_none(r, d):
    sub(r, TRG, '<PrereqTech>TECH_HZ_BALL_GAMES</PrereqTech>', '', typ=TRIG)
    sub(r, TRG, '<AndPreReqs>', '', typ=TRIG)
    sub(r, TRG, '</AndPreReqs>', '', typ=TRIG)


def c_cut_no_tech(r, d):
    drop_tag(r, BLD, DRILL, 'PrereqTech')


def c_cut_merge(r, d):
    merge_file(r, 'BuildingInfos', 'BuildingInfos', 'Civ4BuildingInfos', schema_of(r, BLD)[1],
               '\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_BUFFALO_JUMP</Type>\n\t\t\t<iHappiness>1</iHappiness>\n'
               '\t\t</BuildingInfo>')


def c_x1_new_category(r, d):
    rt, sch, lst = schema_of(r, CIV)
    wr(os.path.join(r, MH + 'Horizons_RW_CIV4CivicOptionInfos.xml'),
       '<?xml version="1.0" encoding="UTF-8"?>\n<Civ4CivicOptionInfos xmlns="x-schema:../../XML/Schema/%s">\n'
       '\t<CivicOptionInfos>\n\t\t<CivicOptionInfo>\n\t\t\t<Type>CIVICOPTION_HZ_R11FIX_ORDER</Type>\n'
       '\t\t\t<Description>TXT_KEY_CIVICOPTION_HZ_R11FIX_ORDER</Description>\n\t\t</CivicOptionInfo>\n'
       '\t</CivicOptionInfos>\n</Civ4CivicOptionInfos>\n' % sch)
    add_text(r, 'TXT_KEY_CIVICOPTION_HZ_R11FIX_ORDER', 'Zephyrine Order')
    add_text(r, 'TXT_KEY_CIVICOPTION_ABBR_HZ_R11FIX_ORDER', 'Zephyrine Order')
    s = rd(os.path.join(r, CIV))
    m = re.search(r'<CivicInfo>.*?</CivicInfo>', s, re.S)
    blk = m.group(0)
    default = ('<CivicInfo>\n\t\t\t<Type>CIVIC_HZ_R11FIX_NO_ORDER</Type>\n\t\t\t<Description>TXT_KEY_CIVIC_HZ_R11FIX_NO_ORDER'
               '</Description>\n\t\t\t<Civilopedia>TXT_KEY_CIVIC_HZ_R11FIX_NO_ORDER_PEDIA</Civilopedia>\n'
               '\t\t\t<Strategy>TXT_KEY_CIVIC_HZ_R11FIX_NO_ORDER_STRATEGY</Strategy>\n'
               '\t\t\t<CivicOptionType>CIVICOPTION_HZ_R11FIX_ORDER</CivicOptionType>\n'
               '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_civic_r11fix_no_order.dds</Button>\n'
               '\t\t\t<iAnarchyLength>0</iAnarchyLength>\n\t\t</CivicInfo>')
    wr(os.path.join(r, CIV), s.replace(blk, default + '\n\t\t' + blk, 1))      # the default comes FIRST
    set_tag(r, CIV, CIVIC, 'CivicOptionType', 'CIVICOPTION_HZ_R11FIX_ORDER')
    add_text(r, 'TXT_KEY_CIVIC_HZ_R11FIX_NO_ORDER', 'Zephyrine Disorder')
    add_text(r, 'TXT_KEY_CIVIC_HZ_R11FIX_NO_ORDER_PEDIA', ' '.join(['The default of the fixture category.'] * 16))
    add_text(r, 'TXT_KEY_CIVIC_HZ_R11FIX_NO_ORDER_STRATEGY', 'Change it when a better civic is known.')


def c_x2_event_building(r, d):
    set_tag(r, BLD, DRILL, 'iCost', '-1')
    drop_tag(r, BLD, DRILL, 'PrereqTech')


def c_x3_dummy_promotion(r, d):
    set_tag(r, PRO, PROMO, 'TechPrereq', 'TECH_DUMMY')


def c_x4_upgrade_edge(r, d):
    merge_file(r, 'UnitInfos', 'UnitInfos', 'Civ4UnitInfos', schema_of(r, UNI)[1],
               '\t\t<UnitInfo>\n\t\t\t<Type>UNIT_HZ_MEDJAY</Type>\n\t\t\t<UnitUpgrades>\n\t\t\t\t<UnitType>%s</UnitType>\n'
               '\t\t\t</UnitUpgrades>\n\t\t\t<FormationType>FORMATION_TYPE_DEFAULT</FormationType>\n\t\t</UnitInfo>' % UNIT)


def c_x5_link_new(r, d):
    merge_file(r, 'BuildingInfos', 'BuildingInfos', 'Civ4BuildingInfos', schema_of(r, BLD)[1],
               '\t\t<BuildingInfo>\n\t\t\t<Type>BUILDING_BUFFALO_JUMP</Type>\n\t\t\t<ReplacementBuildings>\n'
               '\t\t\t\t<BuildingType>%s</BuildingType>\n\t\t\t</ReplacementBuildings>\n\t\t</BuildingInfo>' % DRILL)


def c_x6_religion_building(r, d):
    drop_tag(r, BLD, DRILL, 'PrereqTech')
    sub(r, BLD, '<Type>%s</Type>' % DRILL, '<Type>%s</Type>\n\t\t\t<PrereqReligion>RELIGION_CHRISTIANITY</PrereqReligion>'
        % DRILL, typ=DRILL)


def c_plan_tech(r, d):
    plan(d, [('TECH_HZ_R11FIX_PLANNED', 'Zephyrine Planning', 40, 30)])
    set_tag(r, BLD, DRILL, 'PrereqTech', 'TECH_HZ_R11FIX_PLANNED')
    set_tag(r, BLD, DRILL, 'iCost', '192')          # the house rule at cost column 30


def c_plan_tech_early(r, d):
    plan(d, [('TECH_HZ_R11FIX_PLANNED', 'Zephyrine Planning', 22, 30)])
    set_tag(r, BLD, DRILL, 'PrereqTech', 'TECH_HZ_R11FIX_PLANNED')
    set_tag(r, BLD, DRILL, 'iCost', '192')


def c_draft_tech(r, d):
    draft(d, [('TECH_HZ_R11FIX_DRAFTED', 'Zephyrine Drafting')])
    set_tag(r, BLD, DRILL, 'PrereqTech', 'TECH_HZ_R11FIX_DRAFTED')


def c_unknown_tech(r, d):
    set_tag(r, BLD, DRILL, 'PrereqTech', 'TECH_HZ_R11FIX_NO_SUCH')


# tools-B Part 3: R11-LANG judges decision 6.4's ladder on the NEW grid. The case's own LADDER_64.tsv (HZ_R11_DIR) is
# decision 6.4's table with the fixture civic in place of Machine-Aided Translation (position 12, 50/50); the fixture
# civic's technology decides its position: TECH_GENETICS (new column 111: after Multilingualism, before Plain Language)
LADDER_ROWS = [('CIVIC_NONVERBAL', 0, 0), ('CIVIC_NATIVE_LANGUAGE', 6, 6), ('CIVIC_TRADE_LANGUAGE', 13, 13),
               ('CIVIC_INTERPRETERS', 19, 19), ('CIVIC_HZ_SACRED_LANGUAGE', 22, 23), ('CIVIC_HZ_VERNACULAR', 25, 26),
               ('CIVIC_HZ_STANDARD_TONGUE', 28, 29), ('CIVIC_HZ_LANGUAGE_ACADEMIES', 31, 32),
               ('CIVIC_HZ_AUXILIARY_LANGUAGE', 34, 35), ('CIVIC_CODIFIED', 38, 38), ('CIVIC_WORLD_LANGUAGE', 44, 44),
               ('CIVIC_HZ_MULTILINGUALISM', 47, 47), (CIVIC, 50, 50), ('CIVIC_HZ_PLAIN_LANGUAGE', 53, 53),
               ('CIVIC_HZ_INTERSPECIES_ACCORD', 56, 57), ('CIVIC_UNIVERSAL_TRANSLATOR', 61, 61), ('CIVIC_TELEPATHIC', 70, 70),
               ('CIVIC_HZ_HABITAT_CREOLES', 76, 80), ('CIVIC_XENOSEMIOTIC', 82, 90)]


def ladder_file(d, rows=LADDER_ROWS):
    wr(os.path.join(d, 'LADDER_64.tsv'), 'order\tcivic\tgold\tresearch\n' +
       ''.join('%d\t%s\t%d\t%d\n' % (i, c, g, rr) for i, (c, g, rr) in enumerate(rows)))
    os.makedirs(os.path.join(d, 'weave'), exist_ok=True)
    shutil.copy(os.path.join(R11, 'weave', 'grid_after.tsv'), os.path.join(d, 'weave', 'grid_after.tsv'))
    for f in ('TECH_PLAN_R11.tsv', 'TECH_DRAFT_R11.tsv'):         # the real plan: the staged rungs' columns
        if os.path.isfile(os.path.join(R11, f)) and not os.path.isfile(os.path.join(d, f)):
            shutil.copy(os.path.join(R11, f), os.path.join(d, f))


def c_lang_good(r, d):
    ladder_file(d)
    lang(r, 'TECH_GENETICS', 50, 50)


def c_lang_step(r, d):
    ladder_file(d)
    lang(r, 'TECH_GENETICS', 49, 50)            # +2 gold over Multilingualism's 47: under the +3 step


def c_lang_side(r, d):
    ladder_file(d)
    lang(r, 'TECH_FISSION', 50, 50)             # new column 100: before World Language - position 10 wants 44/44


def c_pack_category(r, d):
    # a civic in an INSTALLED pack category (round 7's Foreign Affairs): a live category, no new-category rules
    set_tag(r, CIV, CIVIC, 'CivicOptionType', 'CIVICOPTION_HZ_FOREIGN')


def c_lang_outside(r, d):
    lang(r, 'TECH_GENETICS', 50, 50)            # the real decision 6.4 table: the fixture civic is no rung of it


def c_name_clash(r, d):
    text_sub(r, 'TXT_KEY_BUILDING_HZ_R11FIX_DRILL_YARD', 'Zephyrine Drill Yard', 'Cuju Field')


def c_text_percent(r, d):
    text_sub(r, 'TXT_KEY_BUILDING_HZ_R11FIX_DRILL_YARD_PEDIA', ' ', ' about 50 % of ')


def c_text_dash(r, d):
    text_sub(r, 'TXT_KEY_BUILDING_HZ_R11FIX_DRILL_YARD_PEDIA', ' ', ' &#8212; ')


def c_text_markup(r, d):
    text_sub(r, 'TXT_KEY_BUILDING_HZ_R11FIX_DRILL_YARD_PEDIA', ' ', ' &lt;b&gt; ')


def c_text_words(r, d):
    p = os.path.join(r, TXT)
    s = rd(p)
    k = '<Tag>TXT_KEY_BUILDING_HZ_R11FIX_DRILL_YARD_PEDIA</Tag>'
    i = s.index(k)
    a = s.index('<English>', i) + len('<English>')
    z = s.index('</English>', a)
    wr(p, s[:a] + 'A short pedia text of eight words only.' + s[z:])


def c_dropped_batch(r, d):
    pass        # run on a copy named LA (dropped in the fixture registry)


def c_unregistered(r, d):
    pass        # run on a copy named ZQ (in no registry)


def c_file_prefix(r, d):
    os.rename(os.path.join(r, PRJ), os.path.join(r, PRJ.replace('_RW_', '_RP_')))


# ---- tools-B 2026-11-28: space caps, city names, fixed Types, cross-batch names, the three plan states
def c_space_commerce(r, d):
    sub(r, BLD, '<iCommerce>20</iCommerce>', '<iCommerce>50</iCommerce>', typ=ORB)


def c_space_named_world(r, d):
    sub(r, BLD, '<MapCategoryType>MAPCATEGORY_CISLUNAR</MapCategoryType>',
        '<MapCategoryType>MAPCATEGORY_LUNAR</MapCategoryType>', typ=ORB)
    sub(r, BLD, '\t\t\t\t<MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType>\n', '', typ=ORB)


def c_space_galactic(r, d):
    sub(r, BLD, '<MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType>',
        '<MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType>\n\t\t\t\t<MapCategoryType>MAPCATEGORY_GALACTIC'
        '</MapCategoryType>', typ=ORB)


def c_space_shape(r, d):
    set_tag(r, BLD, ORB, 'iHurryCostModifier', '100')


def c_space_pedia_long(r, d):
    p = os.path.join(r, TXT)
    s = rd(p)
    i = s.index('<Tag>TXT_KEY_BUILDING_HZ_R11FIX_ORBITAL_DRILL_PEDIA</Tag>')
    a = s.index('<English>', i) + len('<English>')
    z = s.index('</English>', a)
    wr(p, s[:a] + ' '.join(['A ranging laser times its pulse to the reflector and back.'] * 14) + s[z:])  # 154 words


def registry_row(d, row):
    p = os.path.join(d, 'BATCHES_R11.tsv')
    wr(p, rd(p).rstrip('\n') + '\n' + row + '\n')


def c_city_name(r, d):
    text_sub(r, 'TXT_KEY_BUILDING_HZ_R11FIX_DRILL_YARD', 'Zephyrine Drill Yard', 'Fasil Ghebbi')


def c_fixed_unstaged(r, d):
    registry_row(d, 'QX\tthread\tthe Zephyr\tchosen\tselftest thread that is never staged')
    sub(r, BLD, '<BuildingType>BUILDING_BALL_COURT</BuildingType>',
        '<BuildingType>BUILDING_HZ_CAPSTONE_ZEPHYR</BuildingType>', typ=WONDER)


def c_fixed_staged(r, d):
    # the owner of BUILDING_HZ_CAPSTONE_SWORD is RW, the fixture itself, which is staged and lacks it
    sub(r, BLD, '<BuildingType>BUILDING_BALL_COURT</BuildingType>',
        '<BuildingType>BUILDING_HZ_CAPSTONE_SWORD</BuildingType>', typ=WONDER)


def c_cross_batch(r, d):
    sub(r, BLD, '<BuildingType>BUILDING_BALL_COURT</BuildingType>',
        '<BuildingType>%s</BuildingType>' % CROSS_TYPE, typ=WONDER)


def c_plan_partial(r, d):
    plan(d, [('TECH_HZ_R11FIX_PLANNED', 'Zephyrine Planning', 40, 30)])
    draft(d, [('TECH_HZ_R11FIX_DRAFTED', 'Zephyrine Drafting')])
    set_tag(r, BLD, DRILL, 'PrereqTech', 'TECH_HZ_R11FIX_DRAFTED')


def c_plan_final(r, d):
    c_plan_partial(r, d)
    wr(os.path.join(d, 'TECH_PLAN_R11.final'), 'final\n')


def c_hq(r, d):
    # tools-B Part 3: a corporation headquarters a great person founds (FoundsCorporation, iCost -1), technology kept
    set_tag(r, BLD, DRILL, 'iCost', '-1')
    sub(r, BLD, '<Type>%s</Type>' % DRILL, '<Type>%s</Type>\n\t\t\t<FoundsCorporation>CORPORATION_1</FoundsCorporation>'
        % DRILL, typ=DRILL)


def c_cost_minus_one(r, d):
    # iCost -1 with a technology and NO FoundsCorporation: the base's cost-table error stays
    set_tag(r, BLD, DRILL, 'iCost', '-1')


def c_global(r, d):
    # R11-GLOBAL: a unit on a bGlobal (religion-founding) technology of column 25+ (TECH_BAHAI, live 62)
    set_tag(r, UNI, UNIT, 'PrereqTech', 'TECH_BAHAI')


def c_global_faith(r, d):
    # the same, gated by the religion that technology founds: R11-CUT's X6 logic exempts it
    set_tag(r, UNI, UNIT, 'PrereqTech', 'TECH_BAHAI')
    sub(r, UNI, '<Type>%s</Type>' % UNIT, '<Type>%s</Type>\n\t\t\t<PrereqReligion>RELIGION_BAHAI</PrereqReligion>' % UNIT,
        typ=UNIT)


def add_bonus(r, d):
    """batch WM's Cedar (a MAP resource: Rands, iTilesPer, iPlacementOrder, iConstAppearance, FeatureBooleans,
    FeatureTerrainBooleans) and its art define and texts, as R11FIX_CEDAR"""
    stem, new = 'CEDAR', 'R11FIX_CEDAR'
    wm = os.path.join(STAGING, 'WM', 'Modules', 'Horizons')
    for fn, tag, typ in (('Horizons_WM_CIV4BonusInfos.xml', 'BonusInfo', 'BONUS_HZ_' + stem),
                         ('Horizons_WM_CIV4ArtDefines_Bonus.xml', 'BonusArtInfo', 'ART_DEF_BONUS_HZ_' + stem)):
        s = nocomments(rd(os.path.join(wm, fn)))
        blk = blocks(s, tag, typ)[0].replace('HZ_' + stem, 'HZ_' + new).replace('hz_bonus_' + stem.lower(),
                                                                                'hz_bonus_' + new.lower())
        head, tail = wrapper(s, tag)
        wr(os.path.join(r, MH + fn.replace('_WM_', '_RW_')), head + blk + tail)
    s = nocomments(rd(os.path.join(STAGING, 'WM', TX.replace('/', os.sep), 'Horizons_WM_CIV4GameText.xml')))
    for m in re.finditer(r'<TEXT>.*?</TEXT>', s, re.S):
        if re.search(r'<Tag>TXT_KEY_BONUS_HZ_%s(_PEDIA)?</Tag>' % stem, m.group(0)):
            nt = m.group(0).replace('HZ_' + stem, 'HZ_' + new)
            if '_PEDIA</Tag>' not in nt:
                nt = re.sub(r'<English>.*?</English>', '<English>Zephyrine Cedar</English>', nt, flags=re.S)
            sub(r, TXT, '</Civ4GameText>', nt + '\n</Civ4GameText>')


def c_map_bonus(r, d):
    add_bonus(r, d)
    # a cell that is empty in both original font textures and claimed by nobody (row 14 column 15)
    set_font(r, -51)         # empty in both originals, claimed by nobody (WM holds -68 ... -55 since its review)


def set_font(r, idx):
    p = os.path.join(r, MH + 'Horizons_RW_CIV4ArtDefines_Bonus.xml')
    s2, k = re.subn(r'<FontButtonIndex>-?\d+</FontButtonIndex>', '<FontButtonIndex>%d</FontButtonIndex>' % idx, rd(p), count=1)
    if not k:
        raise AssertionError('no FontButtonIndex in the fixture bonus art define')
    wr(p, s2)


def c_font_cell_claimed(r, d):
    add_bonus(r, d)
    set_font(r, int(rd(os.path.join(STAGING, 'WM', 'glyphs_WM.tsv')).splitlines()[1].split('	')[1]))   # WM's first cell


def c_font_cell_taken(r, d):
    add_bonus(r, d)
    set_font(r, -75)         # row 14 column 0 holds a live glyph in the original textures (R11-FONT)


IMP = 'IMPROVEMENT_HZ_R11FIX_PASTURE'


def add_improvement(r, d):
    """tools-B Part 3: one primary improvement of batch WN (Summer Pasture: its improvement, build, art define and
    texts) copied into the fixture as R11FIX_PASTURE, on the fixture's live technology TECH_HZ_BALL_GAMES"""
    stem, new = 'SUMMER_PASTURE', 'R11FIX_PASTURE'
    wn = os.path.join(STAGING, 'WN', 'Modules', 'Horizons')
    for fn, tag, typ in (('Horizons_WN_CIV4ImprovementInfos.xml', 'ImprovementInfo', 'IMPROVEMENT_HZ_' + stem),
                         ('Horizons_WN_CIV4BuildInfos.xml', 'BuildInfo', 'BUILD_HZ_' + stem),
                         ('Horizons_WN_CIV4ArtDefines_Improvement.xml', 'ImprovementArtInfo',
                          'ART_DEF_IMPROVEMENT_HZ_' + stem)):
        s = nocomments(rd(os.path.join(wn, fn)))
        blk = blocks(s, tag, typ)[0].replace(stem, new).replace(stem.lower(), new.lower())
        blk = re.sub(r'<PrereqTech>TECH_[A-Z0-9_]+</PrereqTech>', '<PrereqTech>TECH_HZ_BALL_GAMES</PrereqTech>', blk)
        head, tail = wrapper(s, tag)
        wr(os.path.join(r, MH + fn.replace('_WN_', '_RW_')), head + blk + tail)
    s = nocomments(rd(os.path.join(STAGING, 'WN', TX.replace('/', os.sep), 'Horizons_WN_CIV4GameText.xml')))
    for m in re.finditer(r'<TEXT>.*?</TEXT>', s, re.S):
        if '_%s' % stem in m.group(0):
            nt = m.group(0).replace(stem, new)
            if re.search(r'<Tag>TXT_KEY_IMPROVEMENT_HZ_%s</Tag>' % new, nt):
                nt = re.sub(r'<English>.*?</English>', '<English>Zephyrine Pasture</English>', nt, flags=re.S)
            elif re.search(r'<Tag>TXT_KEY_BUILD_HZ_%s</Tag>' % new, nt):
                nt = re.sub(r'<English>.*?</English>', '<English>Lay out a Zephyrine Pasture</English>', nt, flags=re.S)
            sub(r, TXT, '</Civ4GameText>', nt + '\n</Civ4GameText>')


def c_imp_good(r, d):
    add_improvement(r, d)


def c_imp_not_copy(r, d):
    add_improvement(r, d)
    sub(r, MH + 'Horizons_RW_CIV4ArtDefines_Improvement.xml', '<fScale>1.0</fScale>', '<fScale>1.3</fScale>')


def c_imp_draft_tech(r, d):
    add_improvement(r, d)
    draft(d, [('TECH_HZ_R11FIX_DRAFTED', 'Zephyrine Drafting')])
    sub(r, MH + 'Horizons_RW_CIV4BuildInfos.xml', '<PrereqTech>TECH_HZ_BALL_GAMES</PrereqTech>',
        '<PrereqTech>TECH_HZ_R11FIX_DRAFTED</PrereqTech>')


def cross_type():
    """a non-fixed BuildingInfo Type of a staged round-11 batch other than RW (for the R11-F4 case)"""
    reg = rd(os.path.join(R11, 'BATCHES_R11.tsv'))
    codes = [l.split('\t')[0] for l in reg.splitlines()[1:] if l.strip() and '\tdropped' not in l]
    for c in codes:
        if c == B:
            continue
        p = os.path.join(STAGING, c, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % c)
        if os.path.exists(p):
            for t in re.findall(r'<Type>(BUILDING_HZ_\w+)</Type>', nocomments(rd(p))):
                if 'CAPSTONE' not in t:
                    return t, c
    return None, None


CROSS_TYPE, CROSS_BATCH = cross_type()


CASES = [
    # name, change, folder code, expected ERROR count, [(level, text)], names_r11 check (exit code) or None
    ('good', c_good, 'RW', 0, [], 0),
    ('cut building', c_cut_building, 'RW', 1, [('ERROR', 'R11-CUT <PrereqTech> TECH_FERMENTATION is at live column 24')], None),
    ('cut wonder', c_cut_wonder, 'RW', 1, [('ERROR', 'R11-CUT <PrereqTech> TECH_COPPER_WORKING is at live column 24')], None),
    ('cut unit', c_cut_unit, 'RW', 1, [('ERROR', 'R11-CUT <PrereqTech> TECH_CHARIOTRY is at live column 23')], None),
    ('cut civic', c_cut_civic, 'RW', 1, [('ERROR', 'R11-CUT <TechPrereq> TECH_NEGOTIATION is at live column 24')], None),
    ('cut promotion', c_cut_promotion, 'RW', 1, [('ERROR', 'R11-CUT <TechPrereq> TECH_STARGAZING is at live column 24')], None),
    ('cut project', c_cut_project, 'RW', 1, [('ERROR', 'R11-CUT <TechPrereq> TECH_ORCHARDS is at live column 23')], None),
    ('cut event and', c_cut_event, 'RW', 1, [('ERROR', 'R11-CUT the trigger opens with TECH_EXPLORATION (AND list)')], None),
    ('cut event or (AND later: fine)', c_cut_event_or, 'RW', 0, [], None),
    ('cut event none', c_cut_event_none, 'RW', 1, [('ERROR', 'R11-CUT no technology in <AndPreReqs> / <OrPreReqs>')], None),
    ('cut no tech', c_cut_no_tech, 'RW', 1, [('ERROR', 'R11-CUT no <PrereqTech>')], None),
    ('cut merge entry', c_cut_merge, 'RW', 1, [('ERROR', 'R11-CUT merge entry changes the live BuildingInfo BUILDING_BUFFALO_JUMP')], None),
    ('x1 new category default', c_x1_new_category, 'RW', 0, [('INFO', 'R11-CUT exemption X1 CIVIC_HZ_R11FIX_NO_ORDER')], None),
    ('x2 event-only building', c_x2_event_building, 'RW', 0, [('INFO', 'R11-CUT exemption X2 %s' % DRILL)], None),
    ('x3 dummy promotion', c_x3_dummy_promotion, 'RW', 0, [('INFO', 'R11-CUT exemption X3 %s' % PROMO),
                                                            ('WARN', 'R11-CUT X3 TechPrereq TECH_DUMMY')], None),
    ('x6 religion building', c_x6_religion_building, 'RW', 0, [('INFO', 'R11-CUT exemption X6 %s' % DRILL)], None),
    ('x4 upgrade edge', c_x4_upgrade_edge, 'RW', 0, [('INFO', 'R11-CUT exemption X4 UNIT_HZ_MEDJAY')], None),
    ('x5 links new Types', c_x5_link_new, 'RW', 0, [('INFO', 'R11-CUT exemption X5 BUILDING_BUFFALO_JUMP')], None),
    ('plan tech', c_plan_tech, 'RW', 0, [], None),
    ('plan tech before the cut-off', c_plan_tech_early, 'RW', 1, [('ERROR', 'R11-CUT <PrereqTech> TECH_HZ_R11FIX_PLANNED is at live column 22')], None),
    ('draft tech', c_draft_tech, 'RW', 0, [('WARN', 'R11-K1 TECH_HZ_R11FIX_DRAFTED is only in TECH_DRAFT_R11.tsv')], None),
    ('unknown tech', c_unknown_tech, 'RW', 1, [('ERROR', 'unknown tech TECH_HZ_R11FIX_NO_SUCH')], None),
    ('language ladder good', c_lang_good, 'RW', 0, [('NOT', 'R11-LANG gold/research')], None),
    ('language ladder step under +3', c_lang_step, 'RW', 1, [('ERROR', 'R11-LANG gold/research 49/50 at column 111: its position 12 on the ladder after the install wants 50/50')], None),
    ('language ladder wrong side', c_lang_side, 'RW', 1, [('ERROR', 'R11-LANG gold/research 50/50 at column 100: its position 10 on the ladder after the install wants 44/44')], None),
    ('civic in an installed pack category', c_pack_category, 'RW', 0, [('NOT', 'neither a live option nor a staged one')], None),
    ('language civic outside 6.4', c_lang_outside, 'RW', 1, [('ERROR', 'is no rung of decision 6.4')], None),
    ('name clash', c_name_clash, 'RW', 1, [('ERROR', 'Cuju Field')], 1),
    ('text percent', c_text_percent, 'RW', 1, [('ERROR', 'R11-TEXT a percent sign')], None),
    ('text long dash', c_text_dash, 'RW', 1, [('ERROR', 'R11-TEXT typographic character(s) &#8212;')], None),
    ('text escaped markup', c_text_markup, 'RW', 1, [('ERROR', 'R11-TEXT escaped markup &gt; &lt;')], None),
    ('text word window', c_text_words, 'RW', 0, [('WARN', 'R11-WORDS building pedia has 8 words')], None),
    ('dropped batch', c_dropped_batch, 'LA', 1, [('ERROR', 'R11-F1 batch LA is DROPPED')], None),
    ('unregistered batch', c_unregistered, 'ZQ', 1, [('ERROR', 'R11-F1 ZQ is not a batch of BATCHES_R11.tsv')], None),
    ('file prefix', c_file_prefix, 'RW', 1, [('ERROR', 'R11-F2 file name must start Horizons_RW_')], None),
    # tools-B 2026-11-28
    ('space good (in good: no space line)', c_good, 'RW', 0, [('NOT', 'R11-SPACE')], None),
    ('space flat commerce', c_space_commerce, 'RW', 1, [('ERROR', 'R11-SPACE R9-E1 flat commerce 55; cap 40 (Nanotech, REG)')], None),
    ('space named world', c_space_named_world, 'RW', 0, [('INFO', 'R11-SPACE %s lists the named world(s) LUNAR' % ORB),
                                                         ('NOT', 'R11-SPACE R9-M')], None),
    ('space galactic', c_space_galactic, 'RW', 1, [('ERROR', 'R11-SPACE MapCategoryTypes holds MAPCATEGORY_GALACTIC')], None),
    ('space shape', c_space_shape, 'RW', 1, [('ERROR', 'R11-SPACE R9-S1 <iHurryCostModifier> is 100')], None),
    ('space pedia 154 words (ordinary)', c_space_pedia_long, 'RW', 0, [('WARN', 'R11-WORDS building space pedia has 154 words')], None),
    ('city name', c_city_name, 'RW', 2, [('ERROR', 'R11-NAME display name "Fasil Ghebbi" is already taken by city-name')], 1),
    ('fixed Type, owner not staged', c_fixed_unstaged, 'RW', 0, [('WARN', 'R11-FIX BUILDING_HZ_CAPSTONE_ZEPHYR is a fixed Type of batch QX')], None),
    ('fixed Type, owner staged', c_fixed_staged, 'RW', 1, [('ERROR', 'unknown building BUILDING_HZ_CAPSTONE_SWORD')], None),
    ('cross-batch name', c_cross_batch, 'RW', 0, [('WARN', 'R11-F4 <BuildingType> names %s of round-11 batch %s' % (CROSS_TYPE, CROSS_BATCH))], None),
    ('plan partial: draft must known', c_plan_partial, 'RW', 0, [('WARN', 'R11-K1 TECH_HZ_R11FIX_DRAFTED')], None),
    ('plan final: draft-only unknown', c_plan_final, 'RW', 1, [('ERROR', 'unknown tech TECH_HZ_R11FIX_DRAFTED')], None),
    # tools-B Part 3
    ('headquarters iCost -1', c_hq, 'RW', 0, [('INFO', 'R11-CUT exemption HQ %s' % DRILL), ('NOT', 'iCost -1 breaks')], None),
    ('iCost -1 not a headquarters', c_cost_minus_one, 'RW', 1, [('ERROR', 'iCost -1 breaks the mod cost table')], None),
    ('improvement: primary copy of a live define', c_imp_good, 'RW', 0,
     [('INFO', 'ok    [%s]' % IMP), ('NOT', 'no row in CONTENT_R10.tsv'), ('INFO', 'part C: 45 ArtRefs checked, ERRORS 0')], None),
    ('improvement: art define not a copy', c_imp_not_copy, 'RW', 1, [('INFO', 'R11-ART art define ART_DEF_%s' % IMP)], None),
    ('map resource in a map batch (WM)', c_map_bonus, 'WM', 0, [('INFO', 'R11-MAP 6 placement-tag lines')], None),
    ('map resource in a thread batch', c_map_bonus, 'RW', 6, [('ERROR', 'is a map-placement tag; manufactured bonuses')], None),
    ('font cell claimed by another batch', c_font_cell_claimed, 'WM', 1, [('ERROR', 'R11-FONT FontButtonIndex')], None),
    ('font cell not empty', c_font_cell_taken, 'WM', 1, [('ERROR', 'R11-FONT FontButtonIndex -75: row 14 column 0 is NOT empty')], None),
    ('global technology', c_global, 'RW', 1, [('ERROR', 'R11-GLOBAL <PrereqTech> TECH_BAHAI is a bGlobal technology')], None),
    ('global technology, gated by its religion', c_global_faith, 'RW', 0, [('NOT', 'R11-GLOBAL')], None),
    ('improvement: round-11 draft technology', c_imp_draft_tech, 'RW', 0,
     [('NOT', 'is not defined live or staged'), ('WARN', 'R11-K1 TECH_HZ_R11FIX_DRAFTED')], None),
]


def recode(root, code):
    """rename the fixture batch RW to another code (files and the folder content)"""
    for base, dirs, fs in os.walk(root):
        for f in fs:
            if '_RW_' in f:
                os.rename(os.path.join(base, f), os.path.join(base, f.replace('_RW_', '_%s_' % code)))


def run_case(tmp, good, case):
    name, change, code, n_err, expect, names_rc = case
    cdir = os.path.join(tmp, re.sub(r'[^a-z0-9]+', '_', name.lower()))
    stage = os.path.join(cdir, 'case')      # NOT a staging root: the real HZ\staging is read for the other batches
    root = os.path.join(stage, code)
    r11 = os.path.join(cdir, 'r11')
    shutil.copytree(good, root)
    os.makedirs(r11)
    reg = rd(os.path.join(R11, 'BATCHES_R11.tsv'))
    reg = re.sub(r'^(LA\t[^\t]*\t[^\t]*\t)[^\t\n]*', r'\1dropped', reg, flags=re.M)
    wr(os.path.join(r11, 'BATCHES_R11.tsv'), reg)
    try:
        os.link(os.path.join(R11, 'names_existing_r11.tsv'), os.path.join(r11, 'names_existing_r11.tsv'))
    except OSError:
        shutil.copy(os.path.join(R11, 'names_existing_r11.tsv'), os.path.join(r11, 'names_existing_r11.tsv'))
    try:
        change(root, r11)
        if code != 'RW':
            recode(root, code)
    except Exception as e:      # a fixture that cannot be built is a failed case
        return name, False, 'fixture: %s' % e, ''
    # the real staging root stays (the base applies the staged core-patch scripts to know the story hooks); the
    # fixture folder lies outside it, so a real staged batch of the same code is never read for this case
    env = dict(os.environ, HZ_R11_DIR=r11, PYTHONIOENCODING='utf-8')
    env.pop('HZ_STAGING', None)
    t0 = time.time()
    p = subprocess.run([sys.executable, os.path.join(TOOLS, 'validate_r11.py'), root], cwd=TOOLS, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout.decode('utf-8', 'replace')
    m = re.search(r'ERRORS: (\d+)\s+WARNINGS: (\d+)\s*$', out.strip())
    ne = int(m.group(1)) if m else -1
    errs = [l.strip() for l in out.splitlines() if re.match(r'^\s*ERROR\b', l)]
    ok = ne == n_err
    why = []
    if not ok:
        why.append('ERRORS %d, expected %d' % (ne, n_err))
    for lvl, text in expect:
        if lvl == 'NOT':            # tools-B 2026-11-28: no line may hold the text
            if any(text in l for l in out.splitlines()):
                ok = False
                why.append('a line with "%s" (none expected)' % text)
            continue
        if lvl == 'INFO':
            hit = any(text in l for l in out.splitlines())
        else:
            hit = any(text in l and re.match(r'^\s*%s\b' % lvl, l) for l in out.splitlines())
        if not hit:
            ok = False
            why.append('no %s line with "%s"' % (lvl, text))
    if names_rc is not None:
        q = subprocess.run([sys.executable, os.path.join(TOOLS, 'names_r11.py'), '--exact', '--batch', code],
                           cwd=TOOLS, env=dict(env, HZ_STAGING=stage), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if q.returncode != names_rc:
            ok = False
            why.append('names_r11.py --batch %s exit %d, expected %d' % (code, q.returncode, names_rc))
    detail = '; '.join(why) if why else ('%d error(s) as expected' % ne)
    if errs and not ok:
        detail += ' | ' + ' | '.join(errs[:4])
    log = os.path.join(HERE, 'selftest_out')
    if not os.path.isdir(log):
        os.makedirs(log)
    io.open(os.path.join(log, os.path.basename(cdir) + '.txt'), 'w', encoding='utf-8').write(out)
    return name, ok, detail, '%.0f s' % (time.time() - t0)


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sel = None
    if '--case' in argv:
        sel = argv[argv.index('--case') + 1].lower()
    procs = int(argv[argv.index('--procs') + 1]) if '--procs' in argv else 4
    tmp = tempfile.mkdtemp(prefix='hz_r11_selftest_')
    t0 = time.time()
    try:
        good = os.path.join(tmp, '_good', B)
        build_good(good)
        cases = [c for c in CASES if sel is None or sel in c[0].lower()]
        res = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=procs) as ex:
            futs = [ex.submit(run_case, tmp, good, c) for c in cases]
            for f in futs:
                res.append(f.result())
        lines = []
        for name, ok, detail, dt in res:
            lines.append('%-4s %-34s %s  (%s)' % ('ok' if ok else 'FAIL', name, detail, dt))
        n_ok = sum(1 for r in res if r[1])
        lines.append('cases: %d as expected, %d not; %.0f s; fixtures in %s%s'
                     % (n_ok, len(res) - n_ok, time.time() - t0, tmp, '' if '--keep' in argv else ' (deleted)'))
        print('\n'.join(lines))
        if sel is None:
            io.open(os.path.join(HERE, 'SELFTEST_R11.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
        return 0 if n_ok == len(res) else 1
    finally:
        if '--keep' not in argv:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
