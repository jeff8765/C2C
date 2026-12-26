# -*- coding: utf-8 -*-
"""
C2C building / tech survey  (READ-ONLY on the mod; writes only next to this script).

Outputs (all in this folder):
  buildings_all.tsv, wonders.tsv, tech_coverage.tsv, gaps.txt, cost_stats.txt,
  all_building_names.txt, all_building_types.txt
extras:
  buildings_dead.tsv, unloaded_module_buildings.tsv, all_gametext_tags.txt,
  wonder_tag_usage.tsv, house_cost_rule.txt, summary.txt
"""
import io
import os
import re
import sys
from collections import Counter, defaultdict, OrderedDict

import c2c_model as M

OUT = M.OUT
m = M.build('listed')
B = m.buildings
T = m.techs
ERAS = m.eras
ERA_IDX = m.era_index


def short_era(e):
    return e.replace('C2C_ERA_', '') if e else ''


ERA_EN = dict((e, M.english(m, m.era_desc_key[e]) or short_era(e)) for e in ERAS)


def to_int(s, default=None):
    try:
        return int(s)
    except (TypeError, ValueError):
        return default


# ----------------------------------------------------------------------------- techs
class Tech(object):
    pass


TECH = OrderedDict()
for t, e in T.items():
    x = Tech()
    x.type = t
    x.name = M.english(m, e.get('Description')) or t
    x.era = e.get('Era')
    x.era_idx = ERA_IDX.get(x.era, -1)
    x.gx = to_int(e.get('iGridX'), 0)
    x.gy = to_int(e.get('iGridY'), 0)
    x.cost = to_int(e.get('iCost'))
    x.disabled = (e.get('bDisable') == '1')
    x.dummy = (t == 'TECH_DUMMY')
    x.enabled = (not x.disabled) and (not x.dummy)
    x.or_pre = e.list('OrPreReqs')
    x.and_pre = e.list('AndPreReqs')
    TECH[t] = x


def tech_ok(t):
    return t in TECH and TECH[t].enabled


# ----------------------------------------------------------------------------- buildings
def gom_ids(e, gomtype):
    """(and_list, or_list) of IDs of a GOM type inside <ConstructCondition>."""
    el = e.el('ConstructCondition')
    a, o = [], []
    if el is None:
        return a, o

    def walk(node, mode):
        n = M.ln(node)
        if n == 'Has':
            if M.kidtxt(node, 'GOMType') == gomtype:
                (a if mode == 'AND' else o).append(M.kidtxt(node, 'ID'))
        elif n == 'Or':
            for c in M.kids(node):
                walk(c, 'OR')
        else:
            for c in M.kids(node):
                walk(c, mode)
    for c in M.kids(el):
        walk(c, 'AND')
    return a, o


def subclass_of(t, special):
    sp = special or ''
    if sp == 'SPECIALBUILDING_C2C_CULTURE' or t.startswith('BUILDING_CULTURE_'):
        return 'CULTURE'
    if '_GROUP_' in sp:
        return 'GROUP'
    if sp == 'SPECIALBUILDING_CORPORATION_HQ':
        return 'CORP_HQ'
    if sp == 'SPECIALBUILDING_CORPORATION':
        return 'CORP'
    if sp.startswith('SPECIALBUILDING_PUNK_'):
        return 'PUNK'
    if sp == 'SPECIALBUILDING_GUILD':
        return 'GUILD'
    if sp == 'SPECIALBUILDING_ACHIEVEMENT':
        return 'ACHIEVEMENT'
    if sp.startswith('SPECIALBUILDING_FOLKLORE'):
        return 'FOLKLORE'
    if sp in ('SPECIALBUILDING_TEMPLE', 'SPECIALBUILDING_CATHEDRAL', 'SPECIALBUILDING_CATHEDRAL_II',
              'SPECIALBUILDING_MONASTERY', 'SPECIALBUILDING_MONASTERY_II', 'SPECIALBUILDING_PANTHEON'):
        return 'RELIGIOUS'
    if sp:
        return 'SPECIAL'
    return ''


class Bld(object):
    pass


# map categories inside the solar system vs beyond it (beyond-Sol ones are probably unreachable after the FTL removal)
SOL_CATS = set(['CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'TITANIC', 'SOLAR_SYSTEM'])
BEYOND_CATS = set(['INTERSTELLAR', 'PLASMA', 'MILKY_WAY', 'GALACTIC', 'UNIVERSAL', 'DISTANT', 'HYPERSPACE'])

BLD = OrderedDict()
for t, e in B.items():
    b = Bld()
    b.type = t
    b.e = e
    b.desc_key = e.get('Description')
    b.name = M.english(m, b.desc_key) or (b.desc_key or t)
    b.name_missing = M.english(m, b.desc_key) in (None, '')
    b.max_global = e.get('iMaxGlobalInstances')
    b.max_player = e.get('iMaxPlayerInstances')
    b.max_team = e.get('iMaxTeamInstances')
    if b.max_global == '1':
        b.cls = 'WW'
    elif b.max_player == '1':
        b.cls = 'NW'
    elif b.max_team == '1':
        b.cls = 'TEAM'
    else:
        b.cls = 'REG'
    b.special = e.get('SpecialBuildingType') or ''
    b.sub = subclass_of(t, b.special)
    pt = e.get('PrereqTech')
    b.prereq_tech = pt if pt and pt != 'NONE' else ''
    b.tech_types = [x for x in e.list('TechTypes') if x and x != 'NONE']
    b.cost_raw = e.get('iCost')
    b.cost = to_int(b.cost_raw)
    b.buildable = (b.cost is not None and b.cost > 0)
    if b.cost_raw is None:
        b.cost_flag = 'NOT_BUILDABLE(no iCost tag)'
    elif not b.buildable:
        b.cost_flag = 'NOT_BUILDABLE(iCost=%s)' % b.cost_raw
    else:
        b.cost_flag = ''
    b.has_mapcat_tag = e.el('MapCategoryTypes') is not None
    b.mapcats = [x.replace('MAPCATEGORY_', '') for x in e.list('MapCategoryTypes') if x]
    b.earth = (not b.mapcats) or ('EARTH' in b.mapcats)
    if not b.mapcats:
        b.scope = 'ANY(no MapCategoryTypes)'
    elif 'EARTH' in b.mapcats:
        b.scope = 'EARTH' if b.mapcats == ['EARTH'] else 'EARTH+SPACE'
    elif any(x in SOL_CATS for x in b.mapcats):
        b.scope = 'SOL_SPACE' if all(x in SOL_CATS for x in b.mapcats) else 'SOL+BEYOND'
    else:
        b.scope = 'BEYOND_SOL'
    b.prereq_religion = e.get('PrereqReligion') or ''
    b.religion_type = e.get('ReligionType') or ''
    b.state_religion = e.get('StateReligion') or ''
    b.holy_city = e.get('HolyCity') or ''
    b.need_state_rel = e.get('bNeedStateReligionInCity') or ''
    b.obsolete = e.get('ObsoleteTech') or ''
    b.auto = e.get('bAutoBuild') == '1'
    b.movie = e.get('MovieDefineTag') or ''
    b.art = e.get('ArtDefineTag') or ''
    b.src = M.rel(e.defined_in)
    b.patched = [M.rel(p) for p in e.patched_by]
    b.in_city = [x for x in e.list('PrereqInCityBuildings') if x]
    b.or_bld = [x for x in e.list('PrereqOrBuildings') if x]
    b.not_bld = [x for x in e.list('PrereqNotInCityBuildings') if x]
    b.amount = []
    el = e.el('PrereqAmountBuildings')
    if el is not None:
        for pb in M.kids(el, 'PrereqBuilding'):
            b.amount.append((M.kidtxt(pb, 'BuildingType'), to_int(M.kidtxt(pb, 'iNumBuildingNeeded'), 0)))
    b.gom_tech_and, b.gom_tech_or = gom_ids(e, 'GOM_TECH')
    b.gom_bld_and, b.gom_bld_or = gom_ids(e, 'GOM_BUILDING')

    # --- liveness
    reasons = []
    if b.prereq_tech:
        if b.prereq_tech not in TECH:
            reasons.append('PrereqTech unknown: %s' % b.prereq_tech)
        elif TECH[b.prereq_tech].dummy:
            reasons.append('PrereqTech is TECH_DUMMY')
        elif TECH[b.prereq_tech].disabled:
            reasons.append('PrereqTech disabled: %s' % b.prereq_tech)
    b.live_brief = not reasons          # exactly the brief's definition
    other = []
    for tt in b.tech_types:
        if not tech_ok(tt):
            other.append('TechTypes disabled: %s' % tt)
    for tt in b.gom_tech_and:
        if not tech_ok(tt):
            other.append('ConstructCondition AND tech disabled: %s' % tt)
    if b.gom_tech_or and not any(tech_ok(tt) for tt in b.gom_tech_or):
        other.append('ConstructCondition OR techs all disabled')
    if b.special and b.special in m.special:
        stp = m.special[b.special].get('TechPrereq')
        if stp and not tech_ok(stp):
            other.append('SpecialBuilding tech disabled: %s' % stp)
    for r in set(x for x in (b.prereq_religion, b.religion_type, b.state_religion, b.holy_city) if x):
        if r in m.religions:
            rtp = m.religions[r].get('TechPrereq')
            if rtp and not tech_ok(rtp):
                other.append('Religion tech disabled: %s' % rtp)
    b.other_dead = other
    b.live = b.live_brief and not other
    b.dead_reasons = reasons + other

    # --- PrereqTech placement
    if b.prereq_tech and b.prereq_tech in TECH:
        tx = TECH[b.prereq_tech]
        b.era = tx.era
        b.era_idx = tx.era_idx
        b.gx = tx.gx
        b.gy = tx.gy
        b.tech_name = tx.name
    else:
        b.era = ''
        b.era_idx = -1
        b.gx = None
        b.gy = None
        b.tech_name = ''

    # --- effective (most advanced) gate, like the mod's own HelperFunctions.checkBuildingTechRequirements
    cands = []
    if b.prereq_tech in TECH:
        cands.append(b.prereq_tech)
    cands += [x for x in b.tech_types if x in TECH]
    if b.special in m.special:
        stp = m.special[b.special].get('TechPrereq')
        if stp in TECH:
            cands.append(stp)
    rels = [x for x in (b.prereq_religion, b.religion_type, b.state_religion) if x in m.religions]
    for r in rels:
        rtp = m.religions[r].get('TechPrereq')
        if rtp in TECH:
            cands.append(rtp)
    cands += [x for x in b.gom_tech_and if x in TECH]
    ors = [x for x in b.gom_tech_or if x in TECH and TECH[x].enabled]
    if ors:
        cands.append(min(ors, key=lambda x: TECH[x].gx))
    if cands:
        best = max(cands, key=lambda x: (TECH[x].gx, TECH[x].era_idx))
        b.eff_tech = best
        b.eff_era = TECH[best].era
        b.eff_era_idx = TECH[best].era_idx
        b.eff_gx = TECH[best].gx
    else:
        b.eff_tech = ''
        b.eff_era = ''
        b.eff_era_idx = -1
        b.eff_gx = None
    BLD[t] = b

# --- "stranded": live by tech, but needs a building that can never exist (dead, or itself stranded)
unavailable = set(t for t, b in BLD.items() if not b.live)
changed = True
strand_reason = {}
while changed:
    changed = False
    for t, b in BLD.items():
        if t in unavailable:
            continue
        why = None
        for r in b.in_city + b.gom_bld_and:
            if r in unavailable or r not in BLD:
                why = 'needs in-city %s' % r
                break
        if not why:
            for r, n in b.amount:
                if n > 0 and (r in unavailable or r not in BLD):
                    why = 'needs %dx %s' % (n, r)
                    break
        if not why and b.or_bld and all((r in unavailable or r not in BLD) for r in b.or_bld):
            why = 'all PrereqOrBuildings unavailable'
        if not why and b.gom_bld_or and all((r in unavailable or r not in BLD) for r in b.gom_bld_or):
            why = 'all ConstructCondition OR buildings unavailable'
        if why:
            strand_reason[t] = why
            unavailable.add(t)
            changed = True
for t, b in BLD.items():
    b.stranded = strand_reason.get(t, '')

LIVE = [b for b in BLD.values() if b.live]
DEAD = [b for b in BLD.values() if not b.live]


# ----------------------------------------------------------------------------- writers
def w_tsv(name, header, rows):
    p = os.path.join(OUT, name)
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(u'\t'.join(header) + u'\n')
        for r in rows:
            f.write(u'\t'.join(u'' if v is None else (v if isinstance(v, str) else str(v)) for v in r) + u'\n')
    return p


def w_txt(name, lines):
    p = os.path.join(OUT, name)
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        for ln_ in lines:
            f.write(ln_ + u'\n')
    return p


BHEAD = ['Type', 'EnglishName', 'Class', 'SubClass', 'PrereqTech', 'TechEra', 'TechGridX', 'iCost', 'Buildable', 'CostFlag',
         'MapCategories', 'EarthBuildable', 'SourceFile', 'PrereqReligion', 'ReligionType', 'StateReligion', 'HolyCity',
         'bNeedStateReligionInCity', 'SpecialBuildingType',
         # extras
         'TechEnglish', 'TechGridY', 'TechTypes(extra AND techs)', 'EffTech', 'EffEra', 'EffGridX', 'ObsoleteTech', 'bAutoBuild',
         'iMaxGlobalInstances', 'iMaxPlayerInstances', 'MovieDefineTag', 'ArtDefineTag', 'PatchedBy', 'StrandedBy(needs dead building)',
         'DescriptionKey', 'MapScope']


def brow(b):
    return [b.type, b.name, b.cls, b.sub, b.prereq_tech, short_era(b.era), b.gx, b.cost_raw if b.cost_raw is not None else '',
            1 if b.buildable else 0, b.cost_flag, '|'.join(b.mapcats) if b.has_mapcat_tag else '(none)', 1 if b.earth else 0, b.src,
            b.prereq_religion, b.religion_type, b.state_religion, b.holy_city, b.need_state_rel, b.special,
            b.tech_name, b.gy, '|'.join(b.tech_types), b.eff_tech, short_era(b.eff_era), b.eff_gx, b.obsolete, 1 if b.auto else 0,
            b.max_global or '', b.max_player or '', b.movie, b.art, '|'.join(b.patched), b.stranded, b.desc_key, b.scope]


def bsort(b):
    return (b.era_idx, b.gx if b.gx is not None else -1, {'WW': 0, 'NW': 1, 'TEAM': 2, 'REG': 3}[b.cls], b.type)


def wsort(b):
    # wonders: era order then gridX of the PrereqTech; rows WITHOUT a PrereqTech are placed by their effective gate
    # (special-building / religion / TechTypes tech) so they do not all pile up in front
    if b.prereq_tech:
        return (b.era_idx, b.gx, {'WW': 0, 'NW': 1, 'TEAM': 2, 'REG': 3}[b.cls], b.type)
    return (b.eff_era_idx, b.eff_gx if b.eff_gx is not None else -1, {'WW': 0, 'NW': 1, 'TEAM': 2, 'REG': 3}[b.cls], b.type)


files = []
files.append(w_tsv('buildings_all.tsv', BHEAD, [brow(b) for b in sorted(LIVE, key=bsort)]))
files.append(w_tsv('wonders.tsv', BHEAD, [brow(b) for b in sorted([x for x in LIVE if x.cls != 'REG'], key=wsort)]))
files.append(w_tsv('buildings_dead.tsv', BHEAD + ['DeadReason'],
                   [brow(b) + ['; '.join(b.dead_reasons)] for b in sorted(DEAD, key=bsort)]))

# ----------------------------------------------------------------------------- tech coverage
by_tech = defaultdict(list)
for b in LIVE:
    if b.prereq_tech:
        by_tech[b.prereq_tech].append(b)
techtypes_refs = defaultdict(list)
for b in LIVE:
    for tt in b.tech_types:
        if tt != b.prereq_tech:
            techtypes_refs[tt].append(b)
    for tt in b.gom_tech_and + b.gom_tech_or:
        if tt != b.prereq_tech:
            techtypes_refs[tt].append(b)
special_gate = defaultdict(list)   # live buildings whose special-building tech is this tech (and it is their most advanced gate)
for b in LIVE:
    if b.special in m.special:
        stp = m.special[b.special].get('TechPrereq')
        if stp and stp != b.prereq_tech:
            special_gate[stp].append(b)
religion_of_tech = {}              # tech -> religion it founds
for rt, re_ in m.religions.items():
    tp = re_.get('TechPrereq')
    if tp:
        religion_of_tech[tp] = rt
religion_gate = defaultdict(list)  # tech -> live buildings that need the religion this tech founds
for b in LIVE:
    rs = set(x for x in (b.prereq_religion, b.religion_type, b.state_religion, b.holy_city) if x)
    for r in rs:
        if r in m.religions:
            tp = m.religions[r].get('TechPrereq')
            if tp and tp != b.prereq_tech:
                religion_gate[tp].append(b)


def is_great(b):
    """a 'real' wonder a player builds: buildable, not a culture wonder / corp HQ / achievement"""
    return b.buildable and b.sub not in ('CULTURE', 'CORP_HQ', 'ACHIEVEMENT')


THEAD = ['Type', 'EnglishName', 'Era', 'iGridX', 'iGridY', 'iCost',
         'n_live_buildings_total', 'n_earth_buildable_regular', 'n_WW', 'n_NW',
         # extras
         'n_earth_buildable_all(REG+WW+NW)', 'n_WW_earth_buildable', 'n_WW_earth_buildable_nonCulture', 'n_WW_culture', 'n_WW_group',
         'n_NW_earth_buildable', 'n_space_only_buildable', 'n_not_buildable', 'n_TechTypes_or_GOM_refs(other PrereqTech)',
         'n_gated_via_SpecialBuilding', 'FoundsReligion', 'n_gated_via_that_religion', 'n_indirect_earth_buildable',
         'TrulyEmpty(no direct or indirect Earth building)', 'WW_names(nonCulture)', 'NW_names']
tech_rows = []
TCOV = OrderedDict()
enabled_techs = sorted([x for x in TECH.values() if x.enabled], key=lambda x: (x.era_idx, x.gx, x.gy, x.type))
for x in enabled_techs:
    bs = by_tech.get(x.type, [])
    c = Tech()
    c.t = x
    c.n_total = len(bs)
    c.n_reg_earth = sum(1 for b in bs if b.cls == 'REG' and b.earth and b.buildable)
    c.n_ww = sum(1 for b in bs if b.cls == 'WW')
    c.n_nw = sum(1 for b in bs if b.cls == 'NW')
    c.n_earth_all = sum(1 for b in bs if b.earth and b.buildable)
    c.n_ww_earth = sum(1 for b in bs if b.cls == 'WW' and b.earth and b.buildable)
    c.n_ww_earth_nc = sum(1 for b in bs if b.cls == 'WW' and b.earth and is_great(b))
    c.n_ww_culture = sum(1 for b in bs if b.cls == 'WW' and b.sub == 'CULTURE')
    c.n_ww_group = sum(1 for b in bs if b.cls == 'WW' and b.sub == 'GROUP')
    c.n_nw_earth = sum(1 for b in bs if b.cls == 'NW' and b.earth and b.buildable)
    c.n_ww_any_great = sum(1 for b in bs if b.cls == 'WW' and is_great(b))
    c.n_nw_any_build = sum(1 for b in bs if b.cls == 'NW' and is_great(b))
    c.n_space = sum(1 for b in bs if (not b.earth) and b.buildable)
    c.n_nobuild = sum(1 for b in bs if not b.buildable)
    c.n_refs = len(techtypes_refs.get(x.type, []))
    c.n_special = len(special_gate.get(x.type, []))
    c.religion = religion_of_tech.get(x.type, '')
    c.n_religion = len(religion_gate.get(x.type, []))
    indirect = set()
    for lst in (techtypes_refs.get(x.type, []), special_gate.get(x.type, []), religion_gate.get(x.type, [])):
        for b in lst:
            if b.earth and b.buildable:
                indirect.add(b.type)
    c.n_indirect_earth = len(indirect)
    c.truly_empty = (c.n_earth_all == 0 and c.n_indirect_earth == 0)
    c.ww_names = [b.name for b in bs if b.cls == 'WW' and b.sub != 'CULTURE']
    c.nw_names = [b.name for b in bs if b.cls == 'NW']
    TCOV[x.type] = c
    tech_rows.append([x.type, x.name, short_era(x.era), x.gx, x.gy, x.cost,
                      c.n_total, c.n_reg_earth, c.n_ww, c.n_nw,
                      c.n_earth_all, c.n_ww_earth, c.n_ww_earth_nc, c.n_ww_culture, c.n_ww_group, c.n_nw_earth, c.n_space, c.n_nobuild,
                      c.n_refs, c.n_special, c.religion, c.n_religion, c.n_indirect_earth, 1 if c.truly_empty else 0,
                      '; '.join(c.ww_names), '; '.join(c.nw_names)])
files.append(w_tsv('tech_coverage.tsv', THEAD, tech_rows))

# ----------------------------------------------------------------------------- gaps.txt
G = []
G.append(u"C2C building gaps report  (generated by survey.py; read-only survey)")
G.append(u"Definitions")
G.append(u"  live building      = PrereqTech (if any) is an enabled tech and not TECH_DUMMY  [+ 3 buildings dropped because a <TechTypes> AND-tech is disabled]")
G.append(u"  buildable          = iCost > 0   (no iCost tag => not player-buildable: auto-built / granted / event)")
G.append(u"  earth-buildable    = no <MapCategoryTypes>, or list contains MAPCATEGORY_EARTH")
G.append(u"  WW / NW            = iMaxGlobalInstances==1 / iMaxPlayerInstances==1 (no building uses iMaxTeamInstances => no TEAM class)")
G.append(u"  A building is attributed to its <PrereqTech> only. Buildings that merely list a tech in <TechTypes>/ConstructCondition are shown as 'refs'.")
G.append(u"")

# (a)
G.append(u"=" * 110)
G.append(u"(a) ENABLED TECHS WITH ZERO EARTH-BUILDABLE, BUILDABLE BUILDINGS (regular + wonders), per era")
G.append(u"    = no live building with iCost>0, Earth map category and <PrereqTech> == this tech")
G.append(u"    columns: marker gridX,gridY  TECH_TYPE  \"English\"  | what it does have (if anything)")
G.append(u"    marker '!' = TRULY EMPTY: also nothing Earth-buildable reaches it indirectly (TechTypes / ConstructCondition tech,")
G.append(u"                 SpecialBuilding TechPrereq, or the religion this tech founds).  no marker = it does unlock buildings indirectly.")
G.append(u"=" * 110)
zero_by_era = OrderedDict((e, []) for e in ERAS)
for x in enabled_techs:
    c = TCOV[x.type]
    if c.n_earth_all == 0:
        zero_by_era[x.era].append(c)
n_zero_total = 0
n_truly_total = 0
for e in ERAS:
    n_en = sum(1 for x in enabled_techs if x.era == e)
    if n_en == 0:
        continue
    lst = zero_by_era[e]
    n_zero_total += len(lst)
    n_truly = sum(1 for c in lst if c.truly_empty)
    n_truly_total += n_truly
    G.append(u"")
    G.append(u"--- %s (%s): %d of %d enabled techs  (%d truly empty '!') ---" % (ERA_EN[e], short_era(e), len(lst), n_en, n_truly))
    for c in lst:
        x = c.t
        extra = []
        if c.religion:
            extra.append(u"founds %s: %d religion-gated buildings (%d Earth-buildable indirect total)" % (c.religion, c.n_religion, c.n_indirect_earth))
        if c.n_special:
            extra.append(u"%d gated via SpecialBuilding TechPrereq" % c.n_special)
        if c.n_refs:
            extra.append(u"%d refs via TechTypes/GOM" % c.n_refs)
        if c.n_space:
            extra.append(u"%d space-only buildable" % c.n_space)
        if c.n_nobuild:
            extra.append(u"%d not-buildable/auto" % c.n_nobuild)
        G.append(u" %s x=%-3d y=%-2d  %-44s \"%s\"%s" % (u'!' if c.truly_empty else u' ', x.gx, x.gy, x.type, x.name, (u"   | " + u", ".join(extra)) if extra else u""))
G.append(u"")
G.append(u"TOTAL zero-earth-building enabled techs: %d of %d   (truly empty: %d)" % (n_zero_total, len(enabled_techs), n_truly_total))

# (b)
G.append(u"")
G.append(u"=" * 110)
G.append(u"(b) ENABLED TECHS THAT UNLOCK NO WW AND NO NW, per era")
G.append(u"    (b1) strict: no live WW/NW of ANY kind on this PrereqTech (culture wonders, corp HQs, space wonders all count as wonders)")
G.append(u"    (b2) marked '*': additionally listed techs whose only WW/NW are culture wonders / corp HQ / not-buildable / space-only,")
G.append(u"         i.e. no buildable EARTH great-or-group WW and no buildable EARTH NW")
G.append(u"=" * 110)
nw_by_era = OrderedDict((e, {'b1': [], 'b2only': []}) for e in ERAS)
for x in enabled_techs:
    c = TCOV[x.type]
    bs = by_tech.get(x.type, [])
    real = sum(1 for b in bs if b.cls in ('WW', 'NW') and b.earth and is_great(b))
    if c.n_ww == 0 and c.n_nw == 0:
        nw_by_era[x.era]['b1'].append(c)
    elif real == 0:
        nw_by_era[x.era]['b2only'].append(c)
tot_b1 = tot_b2 = 0
for e in ERAS:
    n_en = sum(1 for x in enabled_techs if x.era == e)
    if n_en == 0:
        continue
    b1 = nw_by_era[e]['b1']
    b2 = nw_by_era[e]['b2only']
    tot_b1 += len(b1)
    tot_b2 += len(b2)
    G.append(u"")
    G.append(u"--- %s (%s): strict %d of %d enabled techs;  +%d with only culture/HQ/space/unbuildable wonders (*)  => %d without a real Earth wonder ---" % (
        ERA_EN[e], short_era(e), len(b1), n_en, len(b2), len(b1) + len(b2)))
    allc = sorted([(c, u' ') for c in b1] + [(c, u'*') for c in b2], key=lambda z: (z[0].t.gx, z[0].t.gy, z[0].t.type))
    for c, mark in allc:
        x = c.t
        G.append(u" %s x=%-3d y=%-2d  %-44s \"%s\"   [earth buildable: %d reg%s]" % (
            mark, x.gx, x.gy, x.type, x.name, c.n_reg_earth,
            (u"; WW=%d (culture %d) NW=%d" % (c.n_ww, c.n_ww_culture, c.n_nw)) if mark == u'*' else u""))
G.append(u"")
G.append(u"TOTAL (b1) strict no-WW-no-NW techs: %d of %d;  (b1)+(b2) no real Earth wonder: %d" % (tot_b1, len(enabled_techs), tot_b1 + tot_b2))

# (c)
G.append(u"")
G.append(u"=" * 110)
G.append(u"(c) PER-ERA TOTALS  (live buildings attributed to the era of their PrereqTech)")
G.append(u"=" * 110)
hdr = u"%-13s %5s | %5s %7s %7s %6s %6s | %5s %7s | %6s %8s %8s | %6s %7s" % (
    'Era', 'techs', 'WW', 'WWgreat', 'WWearth', 'WWcult', 'WWgrp', 'NW', 'NWearth', 'REG', 'REGearth', 'REGspace', 'zeroT', 'noWond')
G.append(hdr)
G.append(u"-" * len(hdr))
ERA_TOT = OrderedDict()


def era_stats(blds, n_techs, n_zero, n_now):
    d = OrderedDict()
    d['techs'] = n_techs
    d['WW'] = sum(1 for b in blds if b.cls == 'WW')
    d['WWgreat'] = sum(1 for b in blds if b.cls == 'WW' and is_great(b))                 # buildable, non-culture (incl. group), any map
    d['WWearth'] = sum(1 for b in blds if b.cls == 'WW' and is_great(b) and b.earth)     # ... and Earth
    d['WWcult'] = sum(1 for b in blds if b.cls == 'WW' and b.sub == 'CULTURE')
    d['WWgrp'] = sum(1 for b in blds if b.cls == 'WW' and b.sub == 'GROUP')
    d['NW'] = sum(1 for b in blds if b.cls == 'NW')
    d['NWearth'] = sum(1 for b in blds if b.cls == 'NW' and b.buildable and b.earth)
    d['REG'] = sum(1 for b in blds if b.cls == 'REG')
    d['REGearth'] = sum(1 for b in blds if b.cls == 'REG' and b.buildable and b.earth)
    d['REGspace'] = sum(1 for b in blds if b.cls == 'REG' and b.buildable and not b.earth)
    d['zeroT'] = n_zero
    d['noWond'] = n_now
    return d


def fmt_era(label, d):
    return u"%-13s %5s | %5d %7d %7d %6d %6d | %5d %7d | %6d %8d %8d | %6s %7s" % (
        label, d['techs'], d['WW'], d['WWgreat'], d['WWearth'], d['WWcult'], d['WWgrp'], d['NW'], d['NWearth'],
        d['REG'], d['REGearth'], d['REGspace'], d['zeroT'], d['noWond'])


no_tech = [b for b in LIVE if not b.prereq_tech]
d = era_stats(no_tech, '-', '-', '-')
ERA_TOT['(no PrereqTech)'] = d
G.append(fmt_era('(no tech)', d))
for e in ERAS:
    n_en = sum(1 for x in enabled_techs if x.era == e)
    blds = [b for b in LIVE if b.era == e]
    if n_en == 0 and not blds:
        continue
    d = era_stats(blds, n_en, len(zero_by_era[e]), len(nw_by_era[e]['b1']))
    d['noRealWond'] = len(nw_by_era[e]['b1']) + len(nw_by_era[e]['b2only'])
    ERA_TOT[e] = d
    G.append(fmt_era(ERA_EN[e], d))
d = era_stats(LIVE, len(enabled_techs), n_zero_total, tot_b1)
ERA_TOT['TOTAL'] = d
G.append(u"-" * len(hdr))
G.append(fmt_era('TOTAL', d))
G.append(u"")
G.append(u"legend: techs=enabled techs | WW=all live WW (iMaxGlobalInstances=1) | WWgreat=buildable WW excl. culture wonders & corp HQs (any map)")
G.append(u"        WWearth=WWgreat that are Earth-buildable | WWcult=culture wonders (SPECIALBUILDING_C2C_CULTURE) | WWgrp=group wonders (SPECIALBUILDING_GROUP_*)")
G.append(u"        NW=all live NW | NWearth=buildable Earth NW | REG=all live regular | REGearth=buildable Earth regular | REGspace=buildable non-Earth regular")
G.append(u"        zeroT=techs with zero Earth-buildable buildable buildings (list a) | noWond=techs with no WW and no NW at all (list b1)")
G.append(u"")
G.append(u"(c2) BUILDABLE EARTH WONDERS BY *EFFECTIVE* ERA  (most advanced of PrereqTech / TechTypes / special-building tech / religion tech;")
G.append(u"     this re-homes the wonders that have no PrereqTech of their own: group wonders, religion wonders, megafauna trainers)")
hdr2 = u"%-13s %5s | %8s %7s %9s | %5s | %14s" % ('Era', 'techs', 'WWgreat', 'WWgroup', 'WWculture', 'NW', 'WWgreat/tech')
G.append(hdr2)
G.append(u"-" * len(hdr2))
EFF_TOT = OrderedDict()
for e in [None] + ERAS:
    if e is None:
        blds = [b for b in LIVE if not b.eff_era]
        lab = '(no gate)'
        n_en = 0
    else:
        blds = [b for b in LIVE if b.eff_era == e]
        lab = ERA_EN[e]
        n_en = sum(1 for x in enabled_techs if x.era == e)
        if n_en == 0 and not blds:
            continue
    blds = [b for b in blds if b.earth and b.buildable]
    g = sum(1 for b in blds if b.cls == 'WW' and is_great(b) and b.sub != 'GROUP')
    gr = sum(1 for b in blds if b.cls == 'WW' and b.sub == 'GROUP')
    cu = sum(1 for b in blds if b.cls == 'WW' and b.sub == 'CULTURE')
    nw = sum(1 for b in blds if b.cls == 'NW')
    EFF_TOT[lab] = (n_en, g, gr, cu, nw)
    G.append(u"%-13s %5s | %8d %7d %9d | %5d | %14s" % (lab, n_en if n_en else '-', g, gr, cu, nw, (u"%.2f" % (float(g) / n_en)) if n_en else u"-"))
G.append(u"")
G.append(u"(c3) LIVE BUILDABLE NON-EARTH BUILDINGS BY MAP SCOPE (era of PrereqTech)")
G.append(u"     SOL_SPACE = only CISLUNAR/LUNAR/MARTIAN/VENUSIAN/JOVIAN/TITANIC/SOLAR_SYSTEM ; BEYOND_SOL = only INTERSTELLAR/PLASMA/MILKY_WAY/GALACTIC/UNIVERSAL/DISTANT/HYPERSPACE")
hdr3 = u"%-13s | %-22s | %-22s | %-22s" % ('Era', 'SOL_SPACE WW/NW/REG', 'SOL+BEYOND WW/NW/REG', 'BEYOND_SOL WW/NW/REG')
G.append(hdr3)
G.append(u"-" * len(hdr3))
SCOPE_TOT = OrderedDict()
for e in [None] + ERAS:
    if e is None:
        blds = [b for b in LIVE if not b.prereq_tech]
        lab = '(no tech)'
    else:
        blds = [b for b in LIVE if b.era == e]
        lab = ERA_EN[e]
    blds = [b for b in blds if b.buildable and not b.earth]
    if not blds:
        continue
    cells = []
    for sc in ('SOL_SPACE', 'SOL+BEYOND', 'BEYOND_SOL'):
        s = [b for b in blds if b.scope == sc]
        cells.append(u"%d / %d / %d" % (sum(1 for b in s if b.cls == 'WW'), sum(1 for b in s if b.cls == 'NW'), sum(1 for b in s if b.cls == 'REG')))
    SCOPE_TOT[lab] = cells
    G.append(u"%-13s | %-22s | %-22s | %-22s" % (lab, cells[0], cells[1], cells[2]))
files.append(w_txt('gaps.txt', G))


# ----------------------------------------------------------------------------- cost stats
def pct(vals, q):
    """linear-interpolated percentile (numpy default / Excel PERCENTILE.INC)."""
    s = sorted(vals)
    if not s:
        return None
    if len(s) == 1:
        return float(s[0])
    pos = (len(s) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def q3(vals):
    if not vals:
        return u"%4s %9s %9s %9s" % ('0', '-', '-', '-')
    return u"%4d %9.0f %9.0f %9.0f" % (len(vals), pct(vals, .25), pct(vals, .5), pct(vals, .75))


BASE = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 56, 62, 68, 74, 80, 86, 92, 98, 104, 111, 118, 125, 132, 139, 146, 153, 160, 168, 176, 184, 192, 200, 208, 216, 225, 234, 243, 252, 261, 270, 280, 290, 300, 310, 320, 332, 344, 356, 368, 380, 395, 410, 425, 440, 455, 475, 495, 515, 535, 555, 580, 605, 630, 655, 680, 710, 740, 770, 800, 830, 870, 910, 950, 990, 1030, 1080, 1130, 1180, 1230, 1280, 1345, 1410, 1475, 1540, 1605, 1685, 1765, 1845, 1925, 2005, 2105, 2205, 2305, 2405, 2505, 2625, 2745, 2865, 2985, 3105, 3245, 3385, 3525, 3665, 3805, 3975, 4145, 4315, 4485, 4655, 4855, 5055, 5255, 5455, 5655, 5905, 6155, 6405, 6655, 6905, 7205, 7505, 7805, 8105, 8405, 8755, 9105, 9455, 9805, 10155, 10555, 10955, 11355, 11755, 12155, 12655, 13155, 13655, 14155, 14655, 15255, 15855, 16455, 17055, 17655, 18355, 19055, 19755, 20455, 21155, 21955, 22755, 23555, 24355, 25155, 26055, 26955, 27855, 28755, 29655, 30655]

CS = []
CS.append(u"C2C cost statistics per era  (live, buildable [iCost>0] buildings; era = era of PrereqTech)")
CS.append(u"percentiles are linear-interpolated (numpy default / Excel PERCENTILE.INC); columns: n  p25  median  p75")
CS.append(u"")
groups = [
    ('WW great (Earth; excl. culture/group/HQ)', lambda b: b.cls == 'WW' and b.earth and is_great(b) and b.sub != 'GROUP'),
    ('WW group (Earth; SPECIALBUILDING_GROUP_*)', lambda b: b.cls == 'WW' and b.earth and b.buildable and b.sub == 'GROUP'),
    ('WW culture (Earth; C2C_CULTURE)', lambda b: b.cls == 'WW' and b.earth and b.buildable and b.sub == 'CULTURE'),
    ('WW ALL Earth-buildable (per brief)', lambda b: b.cls == 'WW' and b.earth and b.buildable),
    ('NW (Earth)', lambda b: b.cls == 'NW' and b.earth and b.buildable),
    ('REG (Earth)', lambda b: b.cls == 'REG' and b.earth and b.buildable),
    ('WW (space / non-Earth)', lambda b: b.cls == 'WW' and (not b.earth) and b.buildable),
    ('NW (space / non-Earth)', lambda b: b.cls == 'NW' and (not b.earth) and b.buildable),
    ('REG (space / non-Earth)', lambda b: b.cls == 'REG' and (not b.earth) and b.buildable),
]
COST_TAB = OrderedDict()
for label, pred in groups:
    CS.append(u"== %s ==" % label)
    CS.append(u"%-14s %4s %9s %9s %9s" % ('Era', 'n', 'p25', 'median', 'p75'))
    COST_TAB[label] = OrderedDict()
    rows = [('(no tech)', [b.cost for b in LIVE if not b.prereq_tech and pred(b)])]
    for e in ERAS:
        rows.append((ERA_EN[e], [b.cost for b in LIVE if b.era == e and pred(b)]))
    for lab, vals in rows:
        if not vals and lab in ('(no tech)', 'Cosmic', 'Transcendent', 'Future'):
            continue
        CS.append(u"%-14s %s" % (lab, q3(vals)))
        COST_TAB[label][lab] = (len(vals), pct(vals, .25), pct(vals, .5), pct(vals, .75)) if vals else (0, None, None, None)
    CS.append(u"")

CS.append(u"== Tech iCost per era (ENABLED techs) ==")
CS.append(u"%-14s %4s %9s %9s %9s %9s %9s   gridX range" % ('Era', 'n', 'min', 'p25', 'median', 'p75', 'max'))
TECH_COST = OrderedDict()
for e in ERAS:
    xs = [x for x in enabled_techs if x.era == e]
    vals = [x.cost for x in xs if x.cost is not None]
    if not vals:
        continue
    gxs = [x.gx for x in xs]
    CS.append(u"%-14s %4d %9d %9.0f %9.0f %9.0f %9d   %d-%d" % (ERA_EN[e], len(vals), min(vals), pct(vals, .25), pct(vals, .5), pct(vals, .75), max(vals), min(gxs), max(gxs)))
    TECH_COST[e] = (len(vals), min(vals), pct(vals, .25), pct(vals, .5), pct(vals, .75), max(vals), min(gxs), max(gxs))
CS.append(u"")

# house rule check
CS.append(u"== House cost rule (Assets/Python/Screens/Debug/TestCode.py, checkBuildingCosts) ==")
CS.append(u"   iCost = aBaseCostList[gridX of most advanced required tech]  x1 regular, x2 National, x4 Group, x6 World wonder (x8 Projects)")
CS.append(u"   check below uses gridX of the *effective* gate (max of PrereqTech / TechTypes / special-building tech / religion tech / GOM tech), Earth buildable only")
RULE = OrderedDict()
for label, pred, mult in [
    ('REG x1', lambda b: b.cls == 'REG' and b.earth and b.buildable and b.sub != 'CULTURE', 1),
    ('NW x2', lambda b: b.cls == 'NW' and b.earth and b.buildable, 2),
    ('WW group x4', lambda b: b.cls == 'WW' and b.earth and b.buildable and b.sub == 'GROUP', 4),
    ('WW great x6', lambda b: b.cls == 'WW' and b.earth and is_great(b) and b.sub != 'GROUP', 6),
    ('WW culture (x?)', lambda b: b.cls == 'WW' and b.earth and b.buildable and b.sub == 'CULTURE', None),
]:
    sel = [b for b in LIVE if pred(b) and b.eff_gx is not None and 0 <= b.eff_gx < len(BASE)]
    ratios = [float(b.cost) / BASE[b.eff_gx] for b in sel]
    if not sel:
        continue
    exact = sum(1 for b in sel if mult is not None and b.cost == mult * BASE[b.eff_gx])
    rc = Counter(round(r, 2) for r in ratios)
    CS.append(u"   %-16s n=%4d  exact match to rule: %s   ratio iCost/base: p25=%.2f median=%.2f p75=%.2f   most common ratios: %s" % (
        label, len(sel), (u"%d (%.0f%%)" % (exact, 100.0 * exact / len(sel))) if mult else u"n/a",
        pct(ratios, .25), pct(ratios, .5), pct(ratios, .75), u", ".join(u"%.2fx:%d" % (k, v) for k, v in rc.most_common(5))))
    RULE[label] = (len(sel), exact, pct(ratios, .5), rc.most_common(5))
CS.append(u"")
CS.append(u"   base cost by gridX (index = iGridX 0..160):")
for i in range(0, len(BASE), 10):
    CS.append(u"     x=%3d..%3d: %s" % (i, min(i + 9, len(BASE) - 1), u", ".join(str(v) for v in BASE[i:i + 10])))
files.append(w_txt('cost_stats.txt', CS))

HR = [u"House cost rule copied from Assets/Python/Screens/Debug/TestCode.py (checkBuildingCosts / checkTechCosts)",
      u"Building cost depends on the most advanced tech needed to unlock (its iGridX): x1 regular, x2 National, x4 Group, x6 World wonders, x8 Projects.",
      u"", u"gridX\tera(s) of enabled techs in that column\tbase(REG)\tNW(x2)\tGroup(x4)\tWW(x6)"]
col_era = defaultdict(set)
for x in enabled_techs:
    col_era[x.gx].add(ERA_EN[x.era])
for i, v in enumerate(BASE):
    HR.append(u"%d\t%s\t%d\t%d\t%d\t%d" % (i, u"/".join(sorted(col_era.get(i, []), key=lambda n: [ERA_EN[e] for e in ERAS].index(n))), v, 2 * v, 4 * v, 6 * v))
files.append(w_txt('house_cost_rule.txt', HR))

# ----------------------------------------------------------------------------- names / types
names = sorted(set(b.name for b in BLD.values() if b.name), key=lambda s: (s.lower(), s))
files.append(w_txt('all_building_names.txt', names))
files.append(w_txt('all_building_types.txt', sorted(BLD.keys())))
files.append(w_txt('all_gametext_tags.txt', sorted(m.text.keys())))

# unloaded (disabled-module) buildings: not part of the model, listed for collision awareness
unl_rows = []
unl_types = set()
for p in m.unloaded_building_files:
    root = M.parse_xml(p)
    for info in M.descend(root, 'BuildingInfo'):
        t = M.kidtxt(info, 'Type')
        if not t:
            continue
        dk = M.kidtxt(info, 'Description')
        nm = M.english(m, dk) or ''
        unl_rows.append([t, nm, dk or '', M.kidtxt(info, 'PrereqTech') or '', 'yes' if t in BLD else 'no', M.rel(p)])
        unl_types.add(t)
files.append(w_tsv('unloaded_module_buildings.tsv', ['Type', 'EnglishName', 'DescriptionKey', 'PrereqTech', 'AlsoLoadedType', 'File(disabled module)'], unl_rows))

# name collisions among loaded buildings
by_name = defaultdict(list)
for b in BLD.values():
    by_name[b.name.lower()].append(b.type)
shared = dict((k, v) for k, v in by_name.items() if len(v) > 1)

# ----------------------------------------------------------------------------- wonder tag usage / magnitudes
VEC = {
    'YieldChanges': ('iYield', ['food', 'prod', 'commerce']),
    'YieldModifiers': ('iYield', ['food', 'prod', 'commerce']),
    'GlobalYieldModifiers': ('iYield', ['food', 'prod', 'commerce']),
    'AreaYieldModifiers': ('iYield', ['food', 'prod', 'commerce']),
    'PowerYieldModifiers': ('iYield', ['food', 'prod', 'commerce']),
    'YieldPerPopChanges': ('iYield', ['food', 'prod', 'commerce']),
    'RiverPlotYieldChanges': ('iYield', ['food', 'prod', 'commerce']),
    'GlobalSeaPlotYieldChanges': ('iYield', ['food', 'prod', 'commerce']),
    'CommerceChanges': ('iCommerce', ['gold', 'research', 'culture', 'espionage']),
    'CommerceModifiers': ('iCommerce', ['gold', 'research', 'culture', 'espionage']),
    'GlobalCommerceModifiers': ('iCommerce', ['gold', 'research', 'culture', 'espionage']),
    'CommercePerPopChanges': ('iCommerce', ['gold', 'research', 'culture', 'espionage']),
    'SpecialistExtraCommerces': ('iCommerce', ['gold', 'research', 'culture', 'espionage']),
    'StateReligionCommerces': ('iCommerce', ['gold', 'research', 'culture', 'espionage']),
    'CommerceChangeDoubleTimes': ('iCommerce', ['gold', 'research', 'culture', 'espionage']),
}


def effect_items(b):
    """yield (key, int value or None) for every top-level tag of the entry (None = structural / non-numeric)."""
    for tag, el in b.e.tags.items():
        if tag == 'Type':
            continue
        if tag in VEC:
            child, labels = VEC[tag]
            vals = [to_int(M.txt(c), 0) for c in M.kids(el, child)]
            for i, v in enumerate(vals):
                if v and i < len(labels):
                    yield ('%s[%s]' % (tag, labels[i]), v)
            continue
        if tag == 'PropertyManipulators':
            for ps in M.kids(el, 'PropertySource'):
                pt = M.kidtxt(ps, 'PropertyType')
                amt = M.kid(ps, 'iAmountPerTurn')
                st = M.kidtxt(ps, 'PropertySourceType')
                if amt is not None and len(amt) == 0 and st == 'PROPERTYSOURCE_CONSTANT':
                    yield ('Property/turn[%s]' % (pt or '?').replace('PROPERTY_', ''), to_int(M.txt(amt)))
                else:
                    yield ('PropertySource(other)[%s]' % (pt or '?').replace('PROPERTY_', ''), None)
            continue
        if len(el) == 0:
            v = to_int(M.txt(el))
            if tag.startswith('i') and v is not None:
                yield (tag, v)
            else:
                yield (tag, None)
        else:
            yield (tag, None)


def usage_table(sel_by_col):
    keys = Counter()
    data = defaultdict(lambda: defaultdict(list))
    present = defaultdict(lambda: defaultdict(int))
    for col, blds in sel_by_col.items():
        for b in blds:
            seen = set()
            for k, v in effect_items(b):
                if k not in seen:
                    present[k][col] += 1
                    seen.add(k)
                    keys[k] += 1
                if v is not None:
                    data[k][col].append(v)
    return keys, data, present


great_earth = [b for b in LIVE if b.cls == 'WW' and b.earth and is_great(b) and b.sub != 'GROUP']
cols = OrderedDict()
cols['ALL'] = great_earth
for e in ERAS:
    sel = [b for b in great_earth if b.era == e]
    if sel:
        cols[ERA_EN[e]] = sel
keys, data, present = usage_table(cols)
UHEAD = ['tag'] + ['%s (n=%d): used%% | median' % (c, len(v)) for c, v in cols.items()]
urows = []
for k, n in keys.most_common():
    row = [k]
    for c, blds in cols.items():
        p = present[k].get(c, 0)
        if not p:
            row.append('')
            continue
        vals = data[k].get(c, [])
        med = pct(vals, .5) if vals else None
        row.append('%d%%%s' % (round(100.0 * p / len(blds)), (' | %g' % med) if med is not None else ''))
    urows.append(row)
files.append(w_tsv('wonder_tag_usage.tsv', UHEAD, urows))
nw_earth = [b for b in LIVE if b.cls == 'NW' and b.earth and b.buildable]
cols2 = OrderedDict()
cols2['ALL'] = nw_earth
for e in ERAS:
    sel = [b for b in nw_earth if b.era == e]
    if sel:
        cols2[ERA_EN[e]] = sel
keys2, data2, present2 = usage_table(cols2)
urows2 = []
for k, n in keys2.most_common():
    row = [k]
    for c, blds in cols2.items():
        p = present2[k].get(c, 0)
        if not p:
            row.append('')
            continue
        vals = data2[k].get(c, [])
        med = pct(vals, .5) if vals else None
        row.append('%d%%%s' % (round(100.0 * p / len(blds)), (' | %g' % med) if med is not None else ''))
    urows2.append(row)
files.append(w_tsv('national_wonder_tag_usage.tsv', ['tag'] + ['%s (n=%d): used%% | median' % (c, len(v)) for c, v in cols2.items()], urows2))

# ----------------------------------------------------------------------------- summary.txt (console + file)
S = []
S.append(u"=== MODEL ===")
S.append(u"enabled module leaf dirs (load order): %s" % u", ".join(M.rel(d).replace('Assets\\Modules\\', '') for d in m.leaves))
S.append(u"building files loaded: %d core + %d module" % (len(m.core_building_files), len(m.module_building_files)))
S.append(u"total loaded building Types: %d" % len(BLD))
S.append(u"  merge events: %d sparse patches, %d bForceOverwrite wipes" % (len(m.building_log['patch']), len(m.building_log['force_overwrite'])))
S.append(u"  class (all loaded): %s" % dict(Counter(b.cls for b in BLD.values())))
S.append(u"  live: %d   dead: %d  (dead by PrereqTech: %d, by other gate only: %d)" % (
    len(LIVE), len(DEAD), sum(1 for b in DEAD if not b.live_brief), sum(1 for b in DEAD if b.live_brief)))
S.append(u"  dead by other gate only: %s" % u"; ".join(u"%s [%s]" % (b.type, u", ".join(b.other_dead)) for b in DEAD if b.live_brief))
S.append(u"  live class: %s" % dict(Counter(b.cls for b in LIVE)))
S.append(u"  live WW subclass: %s" % dict(Counter(b.sub or 'plain' for b in LIVE if b.cls == 'WW')))
S.append(u"  live NW subclass: %s" % dict(Counter(b.sub or 'plain' for b in LIVE if b.cls == 'NW')))
S.append(u"  live buildable: %d ; live not buildable (no iCost): %d" % (sum(1 for b in LIVE if b.buildable), sum(1 for b in LIVE if not b.buildable)))
S.append(u"  live earth-buildable (map): %d ; of which buildable: %d" % (sum(1 for b in LIVE if b.earth), sum(1 for b in LIVE if b.earth and b.buildable)))
S.append(u"  live without PrereqTech: %d (WW %d, NW %d, REG %d)" % (len(no_tech), sum(1 for b in no_tech if b.cls == 'WW'), sum(1 for b in no_tech if b.cls == 'NW'), sum(1 for b in no_tech if b.cls == 'REG')))
S.append(u"  live but stranded (needs a dead building): %d" % sum(1 for b in LIVE if b.stranded))
S.append(u"  buildings lacking <MapCategoryTypes>: %s" % u", ".join(b.type for b in BLD.values() if not b.has_mapcat_tag))
S.append(u"  iMax values other than 1: global=%s player=%s team=%s" % (
    dict(Counter(b.max_global for b in BLD.values() if b.max_global not in (None, '1'))),
    dict(Counter(b.max_player for b in BLD.values() if b.max_player not in (None, '1'))),
    dict(Counter(b.max_team for b in BLD.values() if b.max_team not in (None,)))))
S.append(u"  English name missing: %d" % sum(1 for b in BLD.values() if b.name_missing))
S.append(u"  unique English names: %d ; names shared by >1 Type: %d (covering %d Types)" % (len(names), len(shared), sum(len(v) for v in shared.values())))
S.append(u"techs: %d total, %d enabled, %d disabled (incl. TECH_DUMMY)" % (len(TECH), len(enabled_techs), sum(1 for x in TECH.values() if not x.enabled)))
S.append(u"unloaded (disabled-module) building entries: %d in %d files; of those Types also loaded: %d" % (
    len(unl_rows), len(m.unloaded_building_files), sum(1 for r in unl_rows if r[4] == 'yes')))
S.append(u"gametext: %d tags from %d files; conflicting duplicates: %d" % (len(m.text), len(m.text_files), len(m.text_conflicts)))
S.append(u"lxml recover=True needed for: %s" % (m.parse_notes or 'none'))
S.append(u"")
S.append(u"=== PER-ERA TABLE ===")
S.append(hdr)
for k, d in ERA_TOT.items():
    S.append(fmt_era(ERA_EN.get(k, k) if k in ERA_EN else ('(no tech)' if k.startswith('(') else k), d))
S.append(u"")
S.append(u"no-real-Earth-wonder techs per era (b1+b2): " + u", ".join(u"%s=%d" % (ERA_EN[e], ERA_TOT[e]['noRealWond']) for e in ERAS if e in ERA_TOT))
S.append(u"zero-earth-building techs: %d total, of which truly empty (no indirect unlock either): %d" % (n_zero_total, n_truly_total))
S.append(u"  truly empty per era: " + u", ".join(u"%s=%d" % (ERA_EN[e], sum(1 for c in zero_by_era[e] if c.truly_empty)) for e in ERAS if zero_by_era[e]))
S.append(u"")
S.append(u"=== BUILDABLE EARTH WONDERS BY EFFECTIVE ERA ===")
S.append(hdr2)
for lab, (n_en, g, gr, cu, nw) in EFF_TOT.items():
    S.append(u"%-13s %5s | %8d %7d %9d | %5d | %14s" % (lab, n_en if n_en else '-', g, gr, cu, nw, (u"%.2f" % (float(g) / n_en)) if n_en else u"-"))
S.append(u"")
S.append(u"=== NON-EARTH BUILDABLE BY MAP SCOPE ===")
S.append(hdr3)
for lab, cells in SCOPE_TOT.items():
    S.append(u"%-13s | %-22s | %-22s | %-22s" % (lab, cells[0], cells[1], cells[2]))
S.append(u"live by scope (all classes, buildable or not): %s" % dict(Counter(b.scope for b in LIVE)))
S.append(u"stranded (live by tech but needs an unavailable building) by scope: %s" % dict(Counter(b.scope for b in LIVE if b.stranded)))
S.append(u"stranded Earth-buildable: %s" % u"; ".join(u"%s (%s, %s)" % (b.type, b.cls, b.stranded) for b in LIVE if b.stranded and b.earth))
S.append(u"")
# movie art defines
movie_defs = set()
mv_path = os.path.join(M.XML, 'Art', 'CIV4ArtDefines_Movie.xml')
mv_root = M.parse_xml(mv_path)
movie_paths = {}
for e_ in M.descend(mv_root, 'MovieArtInfo'):
    t_ = M.kidtxt(e_, 'Type')
    if t_:
        movie_defs.add(t_)
        movie_paths[t_] = M.kidtxt(e_, 'Path') or ''
used_movies = Counter(b.movie for b in LIVE if b.movie and b.movie != 'NONE')
undefined = [k for k in used_movies if k not in movie_defs]
S.append(u"movie art defines in XML/Art/CIV4ArtDefines_Movie.xml: %d ; distinct MovieDefineTags used by live buildings: %d ; used but not defined there: %d %s" % (
    len(movie_defs), len(used_movies), len(undefined), undefined[:15]))
shared_movies = [(k, v) for k, v in used_movies.items() if v > 1]
S.append(u"MovieDefineTags shared by >1 live building: %d (e.g. %s)" % (len(shared_movies), u", ".join(u"%s x%d" % kv for kv in sorted(shared_movies, key=lambda z: -z[1])[:8])))
ext = Counter(os.path.splitext(p)[1].lower() for p in movie_paths.values())
S.append(u"movie define path extensions: %s" % dict(ext))
S.append(u"")
S.append(u"=== MovieDefineTag (question D) ===")
for label, sel in [('live WW (all)', [b for b in LIVE if b.cls == 'WW']),
                   ('live WW buildable Earth great (non-culture/non-group)', great_earth),
                   ('live WW in GreatWonders_CIV4BuildingInfos.xml', [b for b in LIVE if b.cls == 'WW' and b.src.endswith('GreatWonders_CIV4BuildingInfos.xml')]),
                   ('live WW culture', [b for b in LIVE if b.cls == 'WW' and b.sub == 'CULTURE']),
                   ('live WW group', [b for b in LIVE if b.cls == 'WW' and b.sub == 'GROUP']),
                   ('live WW from P2K', [b for b in LIVE if b.cls == 'WW' and 'P2K_' in b.src]),
                   ('live WW from FutureBuildings', [b for b in LIVE if b.cls == 'WW' and 'FutureBuildings' in b.src]),
                   ('live NW (all)', [b for b in LIVE if b.cls == 'NW'])]:
    w = sum(1 for b in sel if b.movie and b.movie != 'NONE')
    S.append(u"  %-58s n=%4d  with MovieDefineTag=%4d  without=%4d" % (label, len(sel), w, len(sel) - w))
files.append(w_txt('summary.txt', S))

for s in S:
    print(s)
print("")
print("files written:")
for f in files:
    print("  ", f)
